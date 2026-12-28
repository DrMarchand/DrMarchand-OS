# Workspace reference runtime

This directory contains the first executable reference slice for the OS workspace
model.

## Implemented boundaries

- `Bookshelf` stores registered artifacts (in memory in this reference build).
- `address_space.py` provides logical Book addresses, Notebook location references, revision-pinned anchor resolution, and the in-memory test adapter.
- `storage_sqlite.py` provides a local durable SQLite adapter for Shelf/Book catalogs, immutable revisions, anchor coordinates, and Notebook references. Revision lookup is Shelf-scoped.
- `workspace_navigation.py` connects Workbench navigation to a selected Shelf, Notebook reference lookup, and exact address resolution. It fails closed on missing Shelf context or cross-Shelf references.
- `workspace_topology.py` defines typed Notebook routes for Composition, Journal, and Atlas. Composition and Journal resolve to typed Bookshelf Books; Atlas delegates to an explicit Atlas resolver adapter and is never treated as a Book.
- `Notebook` organizes Composition and Journal identifiers.
- `Composition` records explicit, numbered revisions.
- `Journal` exposes append-only entry operations and defensive-copy reads.
- `Workbench` opens artifacts already present on the Bookshelf.
- `Toolbox` registers named capabilities and checks an authorization callback
  before each invocation.

## Workbench–Notebook–Bookshelf flow

`NavigationSession` is the reference integration boundary:

1. Workbench context selects one explicit Shelf.
2. Notebook supplies a named, revision-pinned logical address.
3. The address resolver verifies namespace, Shelf, Book, revision, anchor, and content hash.
4. Workbench receives the resolved content location; switching Shelves closes the prior location.

The session supports the in-memory `NotebookIndex` and the SQLite adapter's persistent Notebook-reference lookup. It does not edit content or imply save/publish authority.

## Workbench domain routes

The typed topology exposes four paths:

- `Workbench → Notebook → Bookshelf → Composition`: resolves a Book whose media type is `composition`.
- `Workbench → Notebook → Bookshelf → Journal`: resolves a Book whose media type is `journal`; journal entries remain chronological records rather than Composition revisions.
- `Workbench → Notebook → Atlas`: delegates an `atlas://` reference to an explicit Atlas adapter. Atlas remains a separate identity/relationship/state-reference domain, not a Bookshelf copy.

`TypedNotebookIndex` preserves route type and target URI. `WorkspaceTopology` rejects route-type mismatches, invalid URI domains, and missing Atlas adapters. The Atlas adapter is an integration seam only; no live Atlas implementation or cross-component contract is claimed.

## Architecture

- [Dynamic Bookshelf address-space draft](BOOKSHELF-ADDRESS-SPACE-v0.1.md) defines logical Shelf/Book coordinates, Notebook resolution, stable content anchors, and storage-provider independence. It is a draft; implementation contract freeze is pending.

## Run tests

From the repository root:

```sh
python -m unittest discover -s tests -v
```

GitHub Actions runs the same test suite for relevant pushes and pull requests, including address-space boundary tests.

## Deliberate limitations

This is a reference runtime, not a production OS release.

- The original `Bookshelf` class remains process-local memory. `SQLiteBookshelfAdapter` is a separate local durable reference provider; it is not a distributed or multi-writer store.
- Authorization callbacks are policy hooks, not authentication or identity proof.
- No remote tool execution, network transport, distributed sync, autosave, encryption, or
  multi-user concurrency is implemented.
- Journal append-only behavior is enforced through this object's public API;
  it is not a tamper-proof audit log.
- Artifact identity and timestamps are generated locally and are not signed.
- Workbench opening does not imply editing, saving, publishing, or deployment.

A production storage adapter, identity provider, permission policy, concurrency
model, audit receipts, and recovery contract must be designed and tested
independently before operational activation.
