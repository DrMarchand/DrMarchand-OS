"""SQLite-backed Bookshelf adapter.

Python 3.6+ standard-library implementation. Logical identities are scoped by
Shelf; revisions are immutable; writes use SQLite transactions. This adapter
is a local durable provider, not a distributed synchronization service.
"""
from __future__ import print_function

import hashlib
import json
import os
import sqlite3

from runtime.address_space import (
    AddressError, AnchorRecord, BookRecord, LogicalAddress, RevisionRecord,
    ShelfRecord, _required_text, _safe_segment,
)


class SQLiteBookshelfAdapter(object):
    """Catalog + immutable revision store implementing the address resolver API."""

    SCHEMA_VERSION = 1

    def __init__(self, path):
        if not isinstance(path, str) or not path:
            raise ValueError("database path is required")
        if path != ":memory:":
            parent = os.path.dirname(os.path.abspath(path))
            if not os.path.isdir(parent):
                raise ValueError("database parent directory does not exist")
        self.path = path
        self._connection = sqlite3.connect(path)
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._connection.execute("PRAGMA journal_mode = WAL")
        self._initialize()

    def _initialize(self):
        with self._connection:
            self._connection.execute(
                "CREATE TABLE IF NOT EXISTS metadata "
                "(key TEXT PRIMARY KEY, value TEXT NOT NULL)"
            )
            row = self._connection.execute(
                "SELECT value FROM metadata WHERE key = 'schema_version'"
            ).fetchone()
            if row is not None and int(row[0]) != self.SCHEMA_VERSION:
                raise AddressError("SCHEMA_VERSION_UNSUPPORTED",
                                   "unsupported Bookshelf schema version")
            self._connection.execute(
                "INSERT OR IGNORE INTO metadata(key, value) VALUES (?, ?)",
                ("schema_version", str(self.SCHEMA_VERSION)),
            )
            self._connection.execute(
                "CREATE TABLE IF NOT EXISTS shelves ("
                "shelf_id TEXT PRIMARY KEY, namespace TEXT NOT NULL, "
                "name TEXT NOT NULL)"
            )
            self._connection.execute(
                "CREATE TABLE IF NOT EXISTS books ("
                "shelf_id TEXT NOT NULL, book_id TEXT NOT NULL, "
                "title TEXT NOT NULL, media_type TEXT NOT NULL, "
                "PRIMARY KEY(shelf_id, book_id), "
                "FOREIGN KEY(shelf_id) REFERENCES shelves(shelf_id))"
            )
            self._connection.execute(
                "CREATE TABLE IF NOT EXISTS revisions ("
                "shelf_id TEXT NOT NULL, book_id TEXT NOT NULL, "
                "revision_id TEXT NOT NULL, content TEXT NOT NULL, "
                "sha256 TEXT NOT NULL, "
                "PRIMARY KEY(shelf_id, book_id, revision_id), "
                "FOREIGN KEY(shelf_id, book_id) "
                "REFERENCES books(shelf_id, book_id))"
            )
            self._connection.execute(
                "CREATE TABLE IF NOT EXISTS anchors ("
                "shelf_id TEXT NOT NULL, book_id TEXT NOT NULL, "
                "revision_id TEXT NOT NULL, anchor_id TEXT NOT NULL, "
                "start_line INTEGER NOT NULL CHECK(start_line > 0), "
                "end_line INTEGER NOT NULL CHECK(end_line >= start_line), "
                "PRIMARY KEY(shelf_id, book_id, revision_id, anchor_id), "
                "FOREIGN KEY(shelf_id, book_id, revision_id) "
                "REFERENCES revisions(shelf_id, book_id, revision_id))"
            )
            self._connection.execute(
                "CREATE TABLE IF NOT EXISTS notebook_references ("
                "notebook_id TEXT NOT NULL, reference_name TEXT NOT NULL, "
                "address TEXT NOT NULL, "
                "PRIMARY KEY(notebook_id, reference_name))"
            )

    def close(self):
        self._connection.close()

    def add_shelf(self, shelf_id, namespace, name):
        shelf_id = _safe_segment(shelf_id, "shelf_id")
        namespace = _safe_segment(namespace, "namespace")
        name = _required_text(name, "name")
        try:
            with self._connection:
                self._connection.execute(
                    "INSERT INTO shelves(shelf_id, namespace, name) "
                    "VALUES (?, ?, ?)", (shelf_id, namespace, name)
                )
        except sqlite3.IntegrityError:
            raise AddressError("SHELF_EXISTS", "shelf already exists")
        return ShelfRecord(shelf_id, namespace, name)

    def get_shelf(self, shelf_id):
        row = self._connection.execute(
            "SELECT shelf_id, namespace, name FROM shelves WHERE shelf_id = ?",
            (shelf_id,),
        ).fetchone()
        if row is None:
            raise AddressError("SHELF_NOT_FOUND", "shelf not found")
        return ShelfRecord(*row)

    def add_book(self, shelf_id, book_id, title, media_type="text/plain"):
        book_id = _safe_segment(book_id, "book_id")
        title = _required_text(title, "title")
        media_type = _required_text(media_type, "media_type")
        self.get_shelf(shelf_id)
        try:
            with self._connection:
                self._connection.execute(
                    "INSERT INTO books(shelf_id, book_id, title, media_type) "
                    "VALUES (?, ?, ?, ?)",
                    (shelf_id, book_id, title, media_type),
                )
        except sqlite3.IntegrityError:
            raise AddressError("BOOK_EXISTS", "book already exists on shelf")
        return BookRecord(book_id, shelf_id, title, media_type)

    def get_book(self, shelf_id, book_id):
        row = self._connection.execute(
            "SELECT book_id, shelf_id, title, media_type FROM books "
            "WHERE shelf_id = ? AND book_id = ?", (shelf_id, book_id)
        ).fetchone()
        if row is None:
            raise AddressError("BOOK_NOT_FOUND", "book not found on requested shelf")
        return BookRecord(*row)

    def put_revision(self, shelf_id, book_id, revision_id, content, anchors):
        self.get_book(shelf_id, book_id)
        if not isinstance(content, str):
            raise TypeError("revision content must be text")
        lines = content.splitlines()
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        normalized = []
        for anchor_id, span in anchors.items():
            if not isinstance(anchor_id, str) or not anchor_id.strip():
                raise ValueError("anchor_id must be non-empty text")
            if "/" in anchor_id or anchor_id in (".", ".."):
                raise ValueError("anchor_id must be a single segment")
            if not isinstance(span, (tuple, list)) or len(span) != 2:
                raise ValueError("anchor span must contain start and end lines")
            start, end = span
            if (not isinstance(start, int) or isinstance(start, bool) or
                    not isinstance(end, int) or isinstance(end, bool) or
                    start < 1 or end < start or end > len(lines)):
                raise ValueError("anchor line span is invalid")
            normalized.append((shelf_id, book_id, revision_id,
                               anchor_id, start, end))
        try:
            with self._connection:
                self._connection.execute(
                    "INSERT INTO revisions(shelf_id, book_id, revision_id, "
                    "content, sha256) VALUES (?, ?, ?, ?, ?)",
                    (shelf_id, book_id, revision_id, content, digest),
                )
                self._connection.executemany(
                    "INSERT INTO anchors(shelf_id, book_id, revision_id, "
                    "anchor_id, start_line, end_line) VALUES (?, ?, ?, ?, ?, ?)",
                    normalized,
                )
        except sqlite3.IntegrityError:
            raise AddressError("REVISION_EXISTS",
                               "revision exists or its parent identity is invalid")
        return self.get_revision_for_shelf(shelf_id, book_id, revision_id)

    def get_revision_for_shelf(self, shelf_id, book_id, revision_id):
        row = self._connection.execute(
            "SELECT content, sha256 FROM revisions WHERE shelf_id = ? "
            "AND book_id = ? AND revision_id = ?",
            (shelf_id, book_id, revision_id),
        ).fetchone()
        if row is None:
            raise AddressError("REVISION_NOT_FOUND", "revision not found")
        content, expected_digest = row
        actual_digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        if actual_digest != expected_digest:
            raise AddressError("INTEGRITY_FAILURE", "stored revision hash mismatch")
        anchor_rows = self._connection.execute(
            "SELECT anchor_id, start_line, end_line FROM anchors "
            "WHERE shelf_id = ? AND book_id = ? AND revision_id = ?",
            (shelf_id, book_id, revision_id),
        ).fetchall()
        anchor_map = dict(
            (item[0], AnchorRecord(item[0], item[1], item[2]))
            for item in anchor_rows
        )
        return RevisionRecord(book_id, revision_id, content, anchor_map,
                              expected_digest)

    def get_revision(self, book_id, revision_id):
        rows = self._connection.execute(
            "SELECT shelf_id FROM revisions WHERE book_id = ? AND revision_id = ?",
            (book_id, revision_id),
        ).fetchall()
        if len(rows) != 1:
            if not rows:
                raise AddressError("REVISION_NOT_FOUND", "revision not found")
            raise AddressError("SHELF_REQUIRED",
                               "revision identity is ambiguous without shelf_id")
        return self.get_revision_for_shelf(rows[0][0], book_id, revision_id)

    def add_notebook_reference(self, notebook_id, reference_name, address):
        notebook_id = _safe_segment(notebook_id, "notebook_id")
        reference_name = _required_text(reference_name, "reference_name")
        parsed = LogicalAddress.parse(address)
        address = str(parsed)
        try:
            with self._connection:
                self._connection.execute(
                    "INSERT INTO notebook_references"
                    "(notebook_id, reference_name, address) VALUES (?, ?, ?)",
                    (notebook_id, reference_name, address),
                )
        except sqlite3.IntegrityError:
            raise AddressError("REFERENCE_EXISTS",
                               "Notebook reference already exists")

    def get_notebook_reference(self, notebook_id, reference_name):
        row = self._connection.execute(
            "SELECT address FROM notebook_references "
            "WHERE notebook_id = ? AND reference_name = ?",
            (notebook_id, reference_name),
        ).fetchone()
        if row is None:
            raise AddressError("REFERENCE_NOT_FOUND",
                               "Notebook reference not found")
        return row[0]

    def list_shelves(self):
        rows = self._connection.execute(
            "SELECT shelf_id, namespace, name FROM shelves ORDER BY shelf_id"
        ).fetchall()
        return tuple(ShelfRecord(*row) for row in rows)

    def list_books(self, shelf_id):
        rows = self._connection.execute(
            "SELECT book_id, shelf_id, title, media_type FROM books "
            "WHERE shelf_id = ? ORDER BY book_id", (shelf_id,)
        ).fetchall()
        return tuple(BookRecord(*row) for row in rows)

    def list_revisions(self, shelf_id, book_id):
        rows = self._connection.execute(
            "SELECT revision_id FROM revisions WHERE shelf_id = ? "
            "AND book_id = ? ORDER BY revision_id", (shelf_id, book_id)
        ).fetchall()
        return tuple(row[0] for row in rows)
