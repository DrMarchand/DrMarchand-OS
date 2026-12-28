# Workspace reference runtime

This directory contains the first executable reference slice for the OS workspace
model.

## Implemented boundaries

- `Bookshelf` stores registered artifacts (in memory in this reference build).
- `address_space.py` provides a reference Shelf registry, logical Book addresses, Notebook location index, revision-pinned anchor resolver, and in-memory revision adapter.
- `Notebook` organizes Composition and Journal identifiers.
- `Composition` records explicit, numbered revisions.
- `Journal` exposes append-only entry operations and defensive-copy reads.
- `Workbench` opens artifacts already present on the Bookshelf.
- `Toolbox` registers named capabilities and checks an authorization callback
  before each invocation.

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

- Bookshelf storage is process-local memory; it is not durable or append-only.
- Authorization callbacks are policy hooks, not authentication or identity proof.
- No remote tool execution, network transport, sync, autosave, encryption, or
  multi-user concurrency is implemented.
- Journal append-only behavior is enforced through this object's public API;
  it is not a tamper-proof audit log.
- Artifact identity and timestamps are generated locally and are not signed.
- Workbench opening does not imply editing, saving, publishing, or deployment.

A production storage adapter, identity provider, permission policy, concurrency
model, audit receipts, and recovery contract must be designed and tested
independently before operational activation.
