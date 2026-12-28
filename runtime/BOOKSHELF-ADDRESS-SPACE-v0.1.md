# Dynamic Bookshelf Address Space — Architecture Draft

**Document ID:** DMO-BOOKSHELF-ADDRESS-SPACE  
**Version:** 0.1.0  
**Status:** ARCHITECTURE DRAFT — IMPLEMENTATION CONTRACT NOT FROZEN  
**Date:** 2026-12-28  
**Owner acceptance:** PENDING

## 1. Purpose

Define the Bookshelf as a dynamically extensible, logically addressable information space. It is not merely a folder tree and does not require all content to reside in one physical storage system.

The model is analogous to a map:
- the Bookshelf defines the address space;
- Shelves define selectable information domains or collections;
- Books are addressable information objects;
- Sections and content anchors identify locations inside a Book;
- a Notebook maintains navigational references to those locations;
- the Workbench selects an active Shelf and uses the Notebook to navigate, retrieve, create, and revise information.

## 2. Core principle

**A place for every book; a resolvable place for every line or content unit.**

The address space is logically extensible. It does not preallocate infinite physical storage. Physical capacity, quotas, availability, and provider limits remain properties of storage backends and operational policy.

The logical address must remain independent of the physical location where bytes happen to be stored.

## 3. Component responsibilities

### 3.1 Bookshelf

The Bookshelf is the logical address-space and storage-facade boundary.

Responsibilities:
- expose registered Shelves;
- resolve Book identities within a Shelf;
- delegate reads and writes to configured storage adapters;
- preserve logical identity when a Book moves between physical providers;
- expose storage availability and capacity as provider metadata, not as address identity.

The Bookshelf is not itself a requirement for one giant physical volume.

### 3.2 Shelf

A Shelf is a named, independently selectable information domain or collection.

A Shelf has:
- immutable shelf_id;
- human-readable name;
- namespace or domain;
- storage policy;
- one or more configured storage locations/adapters;
- access policy reference;
- lifecycle state.

The Workbench has an explicitly selected active_shelf_id. A request without an explicit Shelf may use the current Workbench selection, but the resolved Shelf must be recorded in the operation context. A stale or missing selection must fail closed rather than silently reading another Shelf.

### 3.3 Book

A Book is a versioned, addressable information object stored under one Shelf.

A Book has:
- immutable book_id;
- shelf_id;
- content type and media type;
- title and metadata;
- current revision identifier;
- revision history or immutable revision references;
- stable content anchors where the format supports them;
- storage-object reference(s).

A Book identity must not be derived solely from its title, filename, path, or current physical provider.

### 3.4 Notebook

A Notebook is a navigational index and reference collection. It does not need to contain the Books it points to.

It records:
- Notebook identity;
- named references and aliases;
- target Shelf and Book identities;
- target revision policy (pinned revision or latest-approved);
- section/content anchors;
- human-readable coordinate hints;
- provenance and last-resolution status.

A Notebook reference is a locator, not ownership of the target content. Missing or moved targets must produce explicit unresolved/stale states; never silently substitute a similarly named Book.

A Notebook may itself be stored as a Book on a Shelf and opened on the Workbench.

### 3.5 Workbench

The Workbench:
- selects the active Shelf;
- opens Notebooks and Books;
- resolves Notebook references;
- navigates to sections and anchors;
- creates and revises Books through authorized operations;
- records which Shelf and revision were active for each operation.

Workbench opening a Book does not imply a write, save, publish, or deployment.

### 3.6 Toolbox

The Toolbox provides capabilities used by the Workbench, including search, indexing, import/export, validation, and storage-adapter operations. Each capability requires its own authorization and input validation. Tool availability is not authorization.

## 4. Logical address model

Proposed canonical URI shape:

bookshelf://{namespace}/{shelf_id}/{book_id}/{revision_id}/{locator}

Example:

bookshelf://drmarchand/UNI-v0/book-architecture/rev-0007/section/topology/anchor/7f3a...

Address components:
- namespace: logical owner/domain namespace;
- shelf_id: stable Shelf identity;
- book_id: stable Book identity;
- revision_id: explicit revision or a separately governed revision selector;
- locator: format-aware path to section, block, paragraph, line, cell, timestamp, or other content unit.

A human-readable coordinate such as Section 03, Line 014 is a display/navigation hint. It is not sufficient as the sole durable identity.

## 5. Stable content anchors and line coordinates

Line numbers are revision-relative because edits can insert, remove, or reflow lines.

Therefore:
- every resolvable content unit should receive a stable anchor where the format permits;
- a line coordinate must identify the Book revision to which its line number applies;
- a Notebook should retain both stable anchor and human-readable location hint;
- after revision, the resolver may calculate a new line hint for the same anchor;
- if the anchor no longer exists or maps ambiguously, return an explicit unresolved result;
- never silently redirect an anchor to nearby content.

For plain text, an initial implementation may use stable block IDs and line offsets within a pinned revision. More advanced formats may use paragraph IDs, AST paths, cell IDs, page/region anchors, or media timestamps.

## 6. Resolution flow

1. Workbench selects an active Shelf.
2. User selects a Notebook reference or enters a logical address.
3. Resolver validates namespace, Shelf, Book, revision policy, and locator.
4. Notebook resolves its reference to a stable Book identity and target anchor.
5. Bookshelf selects the configured storage adapter for that Book.
6. Adapter retrieves the exact revision/object.
7. Resolver validates content integrity and locates the anchor.
8. Workbench presents the resolved content and reports the resolved Shelf, Book, revision, and location.

Any missing, unauthorized, stale, ambiguous, unavailable, or integrity-failing step returns a typed error. No fallback to a different Shelf or similarly named Book is allowed without an explicit user-authorized resolution action.

## 7. Storage independence

The logical address must not encode provider-specific paths such as local filesystem paths, cloud object keys, or GitHub URLs.

A storage adapter maps stable Book/revision identities to physical objects. Adapters may later target:
- local disk;
- server storage;
- cloud object/document storage;
- Git repositories;
- removable or offline media.

Replication and migration may change physical locations without changing the logical Book identity. Each replica must be verified against recorded integrity metadata before it is treated as usable.

## 8. Revision and integrity model

- Revisions are explicit and immutable once committed.
- A latest selector, if supported, must resolve to a specific revision and record that resolution.
- Notebook references may pin a revision or follow a governed latest-approved policy.
- Content integrity metadata must be checked after retrieval.
- Moving or replicating a Book must not silently create a new logical identity.
- Changes to Notebook references must themselves be versioned and auditable.

## 9. Required typed outcomes

At minimum:
- RESOLVED
- SHELF_NOT_FOUND
- BOOK_NOT_FOUND
- REVISION_NOT_FOUND
- ANCHOR_NOT_FOUND
- ANCHOR_AMBIGUOUS
- REFERENCE_STALE
- STORAGE_UNAVAILABLE
- ACCESS_DENIED
- INTEGRITY_FAILURE
- INVALID_ADDRESS

The exact error schema and retry semantics remain to be defined in the implementation contract.

## 10. Initial implementation sequence

1. Define immutable Shelf, Book, Revision, and Locator data models.
2. Add a Shelf registry and explicit active-Shelf selection to Workbench.
3. Add a Notebook reference index with pinned Book/revision/anchor targets.
4. Add a deterministic resolver with typed outcomes and no silent fallback.
5. Add a provider-neutral storage adapter interface.
6. Implement an initial local durable adapter only after serialization and atomic-write contracts are approved.
7. Add stable block anchors and revision-relative line hints for plain text.
8. Add integrity verification and stale-reference tests.
9. Add alternate storage adapters only after the local contract is qualified.

## 11. Non-goals and safeguards

This draft does not claim:
- infinite physical storage;
- automatic synchronization across all providers;
- distributed transactions or multi-writer consistency;
- production authorization or identity;
- tamper-proof history;
- universal stable line anchors across arbitrary formats.

Do not implement cloud synchronization, destructive moves, automatic conflict resolution, or production writes as part of the initial address-space slice.

## 12. Acceptance criteria

The first conforming reference implementation must demonstrate:
- two or more Shelves with distinct identities;
- duplicate Book titles across Shelves without collision;
- explicit active-Shelf selection;
- Notebook references resolving to the intended Shelf and Book;
- pinned revision retrieval;
- stable anchor resolution with a revision-relative line hint;
- explicit stale/missing/ambiguous errors;
- provider-independent logical addresses;
- tests proving no cross-Shelf fallback;
- tests proving that a moved physical object does not change logical identity.

## 13. Change log

- 2026-12-28 — v0.1.0 — Initial dynamic Bookshelf address-space architecture draft.

## 14. Review

- Technical review: PENDING.
- Owner acceptance: PENDING.
- Implementation contract freeze: NOT APPROVED.
