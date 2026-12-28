import unittest

from runtime.address_space import AddressError, InMemoryStorageAdapter, LogicalAddress, ShelfRegistry
from runtime.workspace_navigation import NavigationSession
from runtime.workspace_topology import TypedNotebookIndex, WorkspaceTopology


class AtlasResolverStub(object):
    def __init__(self):
        self.calls = []

    def __call__(self, uri):
        self.calls.append(uri)
        return {"domain": "atlas", "uri": uri, "resolved": True}


class WorkspaceTopologyTests(unittest.TestCase):
    def setUp(self):
        self.registry = ShelfRegistry()
        self.registry.add_shelf("CONTENT", "drmarchand", "Content")
        self.registry.add_book("CONTENT", "composition-1", "Architecture", "composition")
        self.registry.add_book("CONTENT", "journal-1", "Lab Journal", "journal")
        self.storage = InMemoryStorageAdapter()
        self.storage.put_revision(
            "composition-1", "rev-1", "Purpose\nArchitecture",
            {"body": (1, 2)},
        )
        self.storage.put_revision(
            "journal-1", "rev-1", "Entry one\nEntry two",
            {"entry-1": (1, 1), "entry-2": (2, 2)},
        )
        self.navigation = NavigationSession(
            self.registry, self.storage, "drmarchand",
            notebook=object()
        )
        self.navigation.select_shelf("CONTENT")
        self.notebook = TypedNotebookIndex("notebook-main")
        self.notebook.add_bookshelf_route(
            "OS Architecture", "composition",
            LogicalAddress("drmarchand", "CONTENT", "composition-1",
                           "rev-1", "body")
        )
        self.notebook.add_bookshelf_route(
            "Lab Entries", "journal",
            LogicalAddress("drmarchand", "CONTENT", "journal-1",
                           "rev-1", "entry-2")
        )
        self.notebook.add_atlas_route(
            "System Map", "atlas://drmarchand/identities/uni"
        )
        self.atlas = AtlasResolverStub()
        self.topology = WorkspaceTopology(
            self.navigation, self.notebook, self.atlas
        )

    def test_composition_route_resolves_composition_book(self):
        result = self.topology.open_composition("OS Architecture")
        self.assertEqual(result.content, "Purpose\nArchitecture")

    def test_journal_route_resolves_journal_book(self):
        result = self.topology.open_journal("Lab Entries")
        self.assertEqual(result.content, "Entry two")

    def test_composition_cannot_open_journal_route(self):
        with self.assertRaises(AddressError) as caught:
            self.topology.open_composition("Lab Entries")
        self.assertEqual(caught.exception.code, "ROUTE_TYPE_MISMATCH")

    def test_atlas_route_uses_external_atlas_resolver(self):
        result = self.topology.open_atlas("System Map")
        self.assertEqual(result["domain"], "atlas")
        self.assertEqual(self.atlas.calls,
                         ["atlas://drmarchand/identities/uni"])

    def test_atlas_is_not_silently_resolved_as_bookshelf(self):
        topology = WorkspaceTopology(self.navigation, self.notebook)
        with self.assertRaises(AddressError) as caught:
            topology.open_atlas("System Map")
        self.assertEqual(caught.exception.code, "ATLAS_ADAPTER_UNAVAILABLE")

    def test_bookshelf_route_rejects_atlas_uri(self):
        with self.assertRaises(AddressError) as caught:
            self.notebook.add_bookshelf_route(
                "Wrong", "composition", "atlas://drmarchand/identities/uni"
            )
        self.assertEqual(caught.exception.code, "INVALID_ADDRESS")

    def test_atlas_route_rejects_bookshelf_uri(self):
        with self.assertRaises(AddressError) as caught:
            self.notebook.add_atlas_route(
                "Wrong", "bookshelf://drmarchand/CONTENT/book/rev-1/anchor/a"
            )
        self.assertEqual(caught.exception.code, "INVALID_ATLAS_ADDRESS")


if __name__ == "__main__":
    unittest.main()
