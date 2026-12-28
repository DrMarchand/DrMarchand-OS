"""Provider-neutral logical address registry and resolver (reference implementation).

Python 3.6+ compatible. This module models logical identity and navigation;
it does not implement durable storage, authentication, or distributed sync.
"""
from __future__ import print_function

import hashlib
import re
from collections import namedtuple
from urllib.parse import quote, unquote, urlsplit

from runtime.workspace import WorkspaceError


class AddressError(WorkspaceError):
    def __init__(self, code, message):
        WorkspaceError.__init__(self, message)
        self.code = code


ShelfRecord = namedtuple("ShelfRecord", "shelf_id namespace name")
BookRecord = namedtuple("BookRecord", "book_id shelf_id title media_type")
AnchorRecord = namedtuple("AnchorRecord", "anchor_id start_line end_line")
RevisionRecord = namedtuple(
    "RevisionRecord", "book_id revision_id content anchors sha256"
)
ResolvedLocation = namedtuple(
    "ResolvedLocation",
    "shelf_id book_id revision_id anchor_id start_line end_line content sha256",
)


def _required_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("{0} must be a non-empty string".format(field))
    return value.strip()


def _safe_segment(value, field):
    value = _required_text(value, field)
    if "/" in value or value in (".", ".."):
        raise ValueError("{0} must be a single URI segment".format(field))
    return value


class LogicalAddress(object):
    """Canonical address for one stable content anchor in one pinned revision."""

    def __init__(self, namespace, shelf_id, book_id, revision_id, anchor_id):
        self.namespace = _safe_segment(namespace, "namespace")
        self.shelf_id = _safe_segment(shelf_id, "shelf_id")
        self.book_id = _safe_segment(book_id, "book_id")
        self.revision_id = _safe_segment(revision_id, "revision_id")
        self.anchor_id = _safe_segment(anchor_id, "anchor_id")

    def __str__(self):
        parts = (
            self.shelf_id, self.book_id, self.revision_id, "anchor",
            self.anchor_id,
        )
        return "bookshelf://{0}/{1}".format(
            quote(self.namespace, safe=""),
            "/".join(quote(part, safe="") for part in parts),
        )

    @classmethod
    def parse(cls, value):
        if not isinstance(value, str):
            raise AddressError("INVALID_ADDRESS", "address must be text")
        parsed = urlsplit(value)
        if parsed.scheme != "bookshelf" or not parsed.netloc or parsed.query or parsed.fragment:
            raise AddressError("INVALID_ADDRESS", "invalid bookshelf address")
        parts = [unquote(item) for item in parsed.path.split("/") if item]
        if len(parts) != 5 or parts[3] != "anchor":
            raise AddressError("INVALID_ADDRESS", "address path is not canonical")
        try:
            return cls(unquote(parsed.netloc), parts[0], parts[1], parts[2], parts[4])
        except ValueError as exc:
            raise AddressError("INVALID_ADDRESS", str(exc))


class InMemoryStorageAdapter(object):
    """Test/reference adapter keyed by stable Book and immutable revision IDs."""

    def __init__(self):
        self._revisions = {}

    def put_revision(self, book_id, revision_id, content, anchors):
        key = (book_id, revision_id)
        if key in self._revisions:
            raise AddressError("REVISION_EXISTS", "revision is immutable")
        if not isinstance(content, str):
            raise TypeError("revision content must be text")
        normalized = {}
        for anchor_id, span in anchors.items():
            if not isinstance(span, (tuple, list)) or len(span) != 2:
                raise ValueError("anchor span must contain start and end lines")
            start, end = span
            if (not isinstance(start, int) or isinstance(start, bool) or
                    not isinstance(end, int) or isinstance(end, bool) or
                    start < 1 or end < start):
                raise ValueError("anchor line span is invalid")
            lines = content.splitlines()
            if end > len(lines):
                raise ValueError("anchor line span exceeds content")
            normalized[_safe_segment(anchor_id, "anchor_id")] = AnchorRecord(
                anchor_id, start, end
            )
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        record = RevisionRecord(book_id, revision_id, content, normalized, digest)
        self._revisions[key] = record
        return record

    def get_revision(self, book_id, revision_id):
        try:
            return self._revisions[(book_id, revision_id)]
        except KeyError:
            raise AddressError("REVISION_NOT_FOUND", "revision not found")


class ShelfRegistry(object):
    def __init__(self):
        self._shelves = {}
        self._books = {}

    def add_shelf(self, shelf_id, namespace, name):
        shelf_id = _safe_segment(shelf_id, "shelf_id")
        namespace = _safe_segment(namespace, "namespace")
        name = _required_text(name, "name")
        if shelf_id in self._shelves:
            raise AddressError("SHELF_EXISTS", "shelf already exists")
        record = ShelfRecord(shelf_id, namespace, name)
        self._shelves[shelf_id] = record
        return record

    def get_shelf(self, shelf_id):
        try:
            return self._shelves[shelf_id]
        except KeyError:
            raise AddressError("SHELF_NOT_FOUND", "shelf not found")

    def add_book(self, shelf_id, book_id, title, media_type="text/plain"):
        self.get_shelf(shelf_id)
        book_id = _safe_segment(book_id, "book_id")
        title = _required_text(title, "title")
        key = (shelf_id, book_id)
        if key in self._books:
            raise AddressError("BOOK_EXISTS", "book already exists on shelf")
        record = BookRecord(book_id, shelf_id, title, media_type)
        self._books[key] = record
        return record

    def get_book(self, shelf_id, book_id):
        try:
            return self._books[(shelf_id, book_id)]
        except KeyError:
            raise AddressError("BOOK_NOT_FOUND", "book not found on requested shelf")


class NotebookIndex(object):
    """Named navigation references; target addresses are pinned and explicit."""

    def __init__(self, notebook_id):
        self.notebook_id = _safe_segment(notebook_id, "notebook_id")
        self._references = {}

    def add_reference(self, name, address):
        name = _required_text(name, "reference name")
        parsed = LogicalAddress.parse(str(address))
        if name in self._references:
            raise AddressError("REFERENCE_EXISTS", "reference name already exists")
        self._references[name] = str(parsed)
        return str(parsed)

    def get_reference(self, name):
        try:
            return self._references[name]
        except KeyError:
            raise AddressError("REFERENCE_NOT_FOUND", "Notebook reference not found")

    def references(self):
        return dict(self._references)


class AddressResolver(object):
    def __init__(self, registry, storage, namespace):
        self.registry = registry
        self.storage = storage
        self.namespace = _safe_segment(namespace, "namespace")

    def resolve(self, address, active_shelf_id=None):
        parsed = LogicalAddress.parse(str(address))
        if parsed.namespace != self.namespace:
            raise AddressError("INVALID_ADDRESS", "namespace mismatch")
        shelf = self.registry.get_shelf(parsed.shelf_id)
        if shelf.namespace != parsed.namespace:
            raise AddressError("INVALID_ADDRESS", "Shelf namespace mismatch")
        if active_shelf_id is not None and active_shelf_id != parsed.shelf_id:
            raise AddressError("SHELF_CONTEXT_MISMATCH", "address is outside active Shelf")
        self.registry.get_book(parsed.shelf_id, parsed.book_id)
        if hasattr(self.storage, "get_revision_for_shelf"):
            revision = self.storage.get_revision_for_shelf(
                parsed.shelf_id, parsed.book_id, parsed.revision_id
            )
        else:
            revision = self.storage.get_revision(parsed.book_id, parsed.revision_id)
        if revision.book_id != parsed.book_id:
            raise AddressError("INTEGRITY_FAILURE", "revision Book identity mismatch")
        anchor = revision.anchors.get(parsed.anchor_id)
        if anchor is None:
            raise AddressError("ANCHOR_NOT_FOUND", "content anchor not found")
        digest = hashlib.sha256(revision.content.encode("utf-8")).hexdigest()
        if digest != revision.sha256:
            raise AddressError("INTEGRITY_FAILURE", "content integrity check failed")
        lines = revision.content.splitlines()
        excerpt = "\n".join(lines[anchor.start_line - 1:anchor.end_line])
        return ResolvedLocation(
            parsed.shelf_id, parsed.book_id, parsed.revision_id,
            parsed.anchor_id, anchor.start_line, anchor.end_line,
            excerpt, digest,
        )
