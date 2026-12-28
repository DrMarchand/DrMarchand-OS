"""Minimal, dependency-free workspace reference runtime.

Python 3.6+ compatible. This module models workspace boundaries only; it
provides in-memory storage and does not claim durable persistence, identity,
authentication, or production authorization.
"""
from __future__ import print_function

import copy
import time
import uuid


class WorkspaceError(Exception):
    pass


class AuthorizationError(WorkspaceError):
    pass


class Artifact(object):
    kind = "artifact"

    def __init__(self, title, artifact_id=None, metadata=None):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title must be a non-empty string")
        self.id = artifact_id or str(uuid.uuid4())
        self.title = title.strip()
        self.metadata = copy.deepcopy(metadata or {})
        self.created_at = time.time()


class Composition(Artifact):
    kind = "composition"

    def __init__(self, title, body="", artifact_id=None, metadata=None):
        Artifact.__init__(self, title, artifact_id, metadata)
        self._revisions = []
        self.revise(body, actor="system")

    def revise(self, body, actor):
        if not isinstance(body, str):
            raise TypeError("composition body must be text")
        if not isinstance(actor, str) or not actor.strip():
            raise ValueError("revision actor is required")
        revision = {
            "revision": len(self._revisions) + 1,
            "body": body,
            "actor": actor.strip(),
            "timestamp": time.time(),
        }
        self._revisions.append(revision)
        return copy.deepcopy(revision)

    @property
    def revisions(self):
        return copy.deepcopy(self._revisions)

    @property
    def body(self):
        return self._revisions[-1]["body"]


class Journal(Artifact):
    kind = "journal"

    def __init__(self, title, artifact_id=None, metadata=None):
        Artifact.__init__(self, title, artifact_id, metadata)
        self._entries = []

    def append(self, text, actor, observed_at=None, provenance=None):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("journal entry text is required")
        if not isinstance(actor, str) or not actor.strip():
            raise ValueError("journal entry actor is required")
        entry = {
            "entry_id": str(uuid.uuid4()),
            "sequence": len(self._entries) + 1,
            "text": text,
            "actor": actor.strip(),
            "timestamp": observed_at if observed_at is not None else time.time(),
            "provenance": copy.deepcopy(provenance or {}),
        }
        self._entries.append(entry)
        return copy.deepcopy(entry)

    @property
    def entries(self):
        return copy.deepcopy(self._entries)


class Notebook(Artifact):
    kind = "notebook"

    def __init__(self, title, artifact_id=None, metadata=None):
        Artifact.__init__(self, title, artifact_id, metadata)
        self._artifact_ids = []

    def organize(self, artifact):
        if not isinstance(artifact, (Composition, Journal)):
            raise TypeError("Notebook organizes Composition or Journal artifacts")
        if artifact.id not in self._artifact_ids:
            self._artifact_ids.append(artifact.id)
        return artifact.id

    @property
    def artifact_ids(self):
        return tuple(self._artifact_ids)


class Bookshelf(object):
    """In-memory reference store; replace with a governed storage adapter."""

    def __init__(self):
        self._artifacts = {}

    def save(self, artifact):
        if not isinstance(artifact, Artifact):
            raise TypeError("Bookshelf accepts Artifact instances")
        self._artifacts[artifact.id] = artifact
        return artifact.id

    def retrieve(self, artifact_id):
        try:
            return self._artifacts[artifact_id]
        except KeyError:
            raise WorkspaceError("artifact not found: {0}".format(artifact_id))

    def contains(self, artifact_id):
        return artifact_id in self._artifacts

    def list_artifacts(self, kind=None):
        values = list(self._artifacts.values())
        if kind is not None:
            values = [item for item in values if item.kind == kind]
        return tuple(sorted(values, key=lambda item: item.created_at))


class Toolbox(object):
    """Capability registry. Every invocation requires a positive policy check."""

    def __init__(self):
        self._capabilities = {}

    def register(self, name, handler, authorize):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("capability name is required")
        if not callable(handler) or not callable(authorize):
            raise TypeError("handler and authorize must be callable")
        if name in self._capabilities:
            raise WorkspaceError("capability already registered: {0}".format(name))
        self._capabilities[name] = (handler, authorize)

    def available(self):
        return tuple(sorted(self._capabilities.keys()))

    def invoke(self, name, context, arguments):
        if name not in self._capabilities:
            raise WorkspaceError("unknown capability: {0}".format(name))
        handler, authorize = self._capabilities[name]
        if not authorize(context, copy.deepcopy(arguments)):
            raise AuthorizationError("capability denied: {0}".format(name))
        return handler(context, copy.deepcopy(arguments))


class Workbench(object):
    """Active workspace; opening does not create or imply persistence."""

    def __init__(self, bookshelf, toolbox=None):
        if not isinstance(bookshelf, Bookshelf):
            raise TypeError("Workbench requires a Bookshelf")
        self.bookshelf = bookshelf
        self.toolbox = toolbox or Toolbox()
        self._open_artifact_id = None

    def open(self, artifact_id):
        artifact = self.bookshelf.retrieve(artifact_id)
        self._open_artifact_id = artifact.id
        return artifact

    @property
    def active_artifact_id(self):
        return self._open_artifact_id

    def invoke_tool(self, name, context, arguments=None):
        return self.toolbox.invoke(name, context, arguments or {})
