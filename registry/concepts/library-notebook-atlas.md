# Library, Notebook, and Atlas Relationship

Status: proposed additive architecture record  
System: DrMarchand’s OS™  
Scope: conceptual model; not evidence of completed implementation

## Purpose

This record defines the relationship among the Library collection, its organizational shelves, the resources held on those shelves, Atlas mapping, and Notebook navigation.

## Roles

- **📚 DrMarchand’s ⚛︎ Library** is the collection and preservation environment. It holds eligible resources and records.
- **Bookshelves** are organizational structures within the Library. They group and arrange resources.
- **Books** are the resources themselves: documents, references, knowledge objects, and other preserved material.
- **🗺️ DrMarchand’s ⚛︎ Atlas** is the mapping layer. It maps entities, locations, shelves, resources, and relationships across the Library and other environments. Atlas is not limited to the Library.
- **📒 DrMarchand’s ⚛︎ Notebook** holds and presents the map for human navigation. It provides an access and navigation surface; it is not the collection it describes.

## Relationship

```text
Library      = collection and custody
Bookshelves  = organization within the collection
Books        = resources held in the collection
Atlas        = map of entities, locations, and relationships
Notebook     = map presentation and navigation surface
```

The Notebook presents Atlas mappings. Atlas maps the Library and may map other environments. The Library retains custody of its resources.

## Invariants

1. A map does not own, replace, or become the resources it maps.
2. A resource may move between shelves while retaining its identity and provenance.
3. A shelf may be reorganized without rewriting the books it contains.
4. Atlas may update its representation without altering the underlying collection.
5. Notebook navigation does not grant authority to modify, execute, publish, or transfer a mapped resource.
6. Atlas and Notebook may describe environments beyond the Library; the Library remains one mapped environment among others.
7. Mapping, indexing, recall, and navigation are distinct from custody, permission, and execution.

## Boundary

This record is a conceptual relationship model. It does not assert that every component, data structure, route, or runtime behavior has been implemented or verified. Implementation claims require separate evidence and authorization.

## Related records

- `registry/concepts/atlas.md`
- `registry/glossary.md`
- `registry/decisions.md`
