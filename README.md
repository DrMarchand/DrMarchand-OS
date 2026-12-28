# DrMarchand’s OS™

> The presentation, navigation, routing, and lifecycle-state layer surrounding the Design Orchard / DrMarchand system.

**Repository coordinate:** `DrMarchand/DrMarchand-OS` · **Public documentation surface** · **Execution remains separate**

## Identity rule

The published system name is **DrMarchand’s OS™**.

| Expression | Meaning |
| --- | --- |
| `DrMarchand’s OS™` | Current system identity |
| `Infinity OS` | Infinity boundary; a distinct architectural term, not a name for the OS |
| `Infinite OS` | Infinite component; separate from the boundary and the overall OS |
| `∞` | Symbolic notation used in boundary and bridge discussions; its meaning depends on the defined context |
| `Yoruba` | First named DrMarchand’s OS™ version, not a certified release |
| `Titans` | Named OS version lines also used as controlled foundations for testing core and base code |
| local production markers | Private; they do not belong on GitHub public surfaces |
| `DrMarchand-OS` | Stable repository / machine coordinate |

Machine identifiers and historical evidence may retain compatibility spellings where changing them would break a real path, API, database, or reference. They must be labeled as coordinates, not promoted as current names.

## Company attribution and brand display

This repository consumes the company-wide [Attribution and Brand Display Standard](https://github.com/DrMarchand/DesignOrchard.LLC/blob/main/ATTRIBUTION-AND-BRAND-DISPLAY-STANDARD.md). The legal entity is Design Orchard LLC. Computing, software, research and development work route to the DrMarchand’s Laboratory DBA; graphic design and creative-production work route to KEJ Studio; company-wide work without a designated branch routes to Design Orchard LLC.

Attribution routing and public mark display are metadata/presentation rules, not automatic copyright assignments, licenses, or ownership findings. Work-specific rights records remain controlling.

## Purpose

- presents system state without claiming execution;
- routes users and interfaces toward the correct operating surface;
- exposes lifecycle, release, and relationship context;
- keeps public presentation separate from private implementation;
- consumes validated identity and relationship information from authoritative sources.

## Version and core-test boundaries

Yoruba is the first named OS version. Titans are currently version lines and controlled test foundations for evaluating core revisions and base code. Their broader roles remain under development; documentation alone does not demonstrate a running test environment, complete software release, or authorization to deploy. See [Yoruba](docs/versions/YORUBA.md) and [Titans](docs/versions/TITANS.md).

**Design Orchard OS** is a separate organizational OS development goal. The two OS identities should not be merged or described as deployed integrations without verification. Detailed development records belong in private engineering sources; this public repository carries reviewed, purposeful summaries.

## Architecture

```mermaid
flowchart LR
    H[Authorized human] --> OS[DrMarchand’s OS™]
    OS --> VIEW[Presentation / navigation / routing]
    ENG[⚙︎ Nɛuro-Forge Engine] --> STATE[Executed state / receipts]
    STATE --> OS
    LIB[Library records] --> OS
```

**⚙︎ Nɛuro-Forge Engine is not the OS.** The Engine executes and orchestrates within delegated permission; the OS presents and routes the resulting state.

## Registry map

- [`registry/CORE_ARCHITECTURE.md`](registry/CORE_ARCHITECTURE.md) - repository architecture and boundaries.
- [`registry/decisions.md`](registry/decisions.md) - append-only architectural decisions and supersession records.
- [`registry/glossary.md`](registry/glossary.md) - compact terminology map.
- [`registry/concepts/`](registry/concepts/) - long-form concept records.
- [Master completion ledger](governance/MASTER-COMPLETION-LEDGER-v0.1.md) - evidence-weighted completion baseline, acceptance criteria, and release gates.
- [`schemas/mysql/neuro_forge_engine/2026_07_05_atlas_runtime_seed.sql`](schemas/mysql/neuro_forge_engine/2026_07_05_atlas_runtime_seed.sql) - historical Atlas runtime seed; presence does not prove deployment.
- [`protocols/`](protocols/) - protocol documents where present.

The Registry is a versioned engineering record. It does not grant legal authority or prove deployed runtime state by itself.

## Validation

Current validation is documentation- and schema-oriented. No single repository command is documented as a universal OS runtime because this repository does not prove one supported executable path. Validate identity, links, schema intent, and boundary claims against the exact artifact being changed.

## Public boundary

Do not publish credentials, private storage topology, private device identity, unpublished production markers, or internal host details here. Bridge implementations and execution credentials live outside the public OS repository.

## Authority and rights

**Legal and operating company:** Design Orchard LLC  
**Operating environment:** 🔬 DrMarchand’s Lab⚛︎ratory

See [`RIGHTS.md`](RIGHTS.md) and [`LICENSE.md`](LICENSE.md) for repository-specific rights and license terms. Final promotion remains an authorized-human decision supported by evidence.

## Executable reference slice

A limited Python workspace reference runtime exists under `runtime/`. It models Bookshelf storage (in memory), Notebook organization, Composition revisions, Journal append operations, Workbench opening, and authorization-gated Toolbox invocation. It is not a complete OS runtime or production storage/identity system.

Run its regression suite from the repository root:

```sh
python -m unittest discover -s tests -v
```

GitHub Actions runs this suite for relevant pushes and pull requests. A passing suite validates only the tested reference behavior; it does not establish production readiness, durable persistence, authentication, deployment, or authority. See [runtime limitations](runtime/README.md).
