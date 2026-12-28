# DrMarchand’s OS™ - Repository Architecture

Status: current public engineering record  
Repository: `DrMarchand/DrMarchand-OS`  
Legal and operating company: Design Orchard LLC

## Purpose

This repository documents the public engineering model for **DrMarchand’s OS™**: presentation, navigation, routing, lifecycle state, bridge definitions, and release-safe architecture.

It is **not** the Engine core and it is **not** the runtime authority for active display-name policy.

## Authority layers

```text
Design Orchard LLC
  -> authorized human decision
  -> Laboratory operating context
  -> Engine execution / evidence
  -> server identity + runtime state
  -> DrMarchand’s OS™ presentation
  -> Library custody where applicable
```

- **Design Orchard LLC** holds legal and organizational authority for authorized company work.
- **⚙︎ Nɛuro-Forge Engine** executes and orchestrates within delegated permission.
- **DrMarchand’s OS™** presents, navigates, and routes state; it does not perform Engine execution merely because it displays the result.
- **📚 DrMarchand’s ⚛︎ Library** preserves eligible records and evidence.
- **🪑 Workbench** is the active preparation/workspace surface and may use authorized capabilities from **🧰 Toolbox**.
- **📚 Bookshelf** organizes and preserves Notebook, Composition, and Journal artifacts; it is distinct from the active Workbench.
- **📒 Notebook** organizes **📓 Composition(s)** and **📔 Journal** records while preserving their distinct identities.

## Identity authority

Active display names are resolved by the private server identity registry. GitHub receives release-safe engineering documentation and, where produced, a safe identity mirror. GitHub is not allowed to redefine the active private registry merely because a string appears in a README, historical commit, or schema.

```text
private server identity registry
        -> safe mirror / documentation
        -> GitHub
```

Credentials, private risk notes, private device names, and unpublished production markers are intentionally excluded from the public mirror.

## OS naming

- **Current system identity:** `DrMarchand’s OS™`
- **Infinity OS:** the infinity boundary.
- **Infinite OS:** the infinite component; it is not the boundary.
- Neither term is a superseded alias or a replacement name for DrMarchand’s OS™.
- `∞` is symbolic notation whose exact boundary/bridge meaning must be identified by context.
- Real machine identifiers may retain legacy spellings when compatibility requires them.

## Version and development scope

**Yoruba** is the first named version of DrMarchand’s OS™. **Titans** currently serve as OS version lines and controlled foundations for testing core and base code; a named version does not establish executable behavior or a release. **Design Orchard OS** is a distinct organizational OS development goal, not a synonym for DrMarchand’s OS™.

Detailed private engineering records govern testing, code-level limitations, and evidence. Public documentation summarizes only purpose, verified behavior, relevant limitations, and approved release information. Neither source code nor a document can grant execution authority.

## Repository Registry

The `registry/` tree is versioned engineering memory for concepts, decisions, and terminology. It may document intended or observed relationships, but it does not grant legal authority or prove current runtime state by itself.

```text
registry/
  CORE_ARCHITECTURE.md
  decisions.md
  glossary.md
  concepts/  (including Workbench, Toolbox, Bookshelf, Notebook, Composition, Journal)
```

The decision ledger is append-oriented: later decisions supersede earlier ones explicitly instead of pretending the earlier record never existed.

## Bridge boundary

External platforms remain external. A Bridge defines the crossing between systems; it does not transfer ownership or make an external platform part of the Engine.

`∞` may be used as the architectural expression for an infinite bridge inside DrMarchand’s OS™. Named Bridge machine identifiers remain coordinates, not brand aliases.

## Evidence rule

Repository files prove their own checked-in content. Runtime, deployment, authentication, custody, and promotion claims require the corresponding direct evidence and authorized-human gate.
