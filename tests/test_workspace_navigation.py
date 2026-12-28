import unittest

from runtime.address_space import AddressError, InMemoryStorageAdapter, LogicalAddress, NotebookIndex, ShelfRegistry
from runtime.workspace_navigation import NavigationSession


class WorkbenchNotebookBookshelfTests(unittest.TestCase):
    def setUp(self):
        self.registry = ShelfRegistry()
        self.registry.add_shelf("UNI", "drmarchand", "UNI")
        self.registry.add_shelf("OS", "drmarchand", "Operating System")
        self.registry.add_book("UNI", "architecture", "Architecture")
        self.storage = InMemoryStorageAdapter()
        self.storage.put_revision(
            "architecture", "rev-1", "Overview\nTopology\nEvidence",
            {"topology": (2, 3)},
        )
        self.notebook = NotebookIndex("notebook-uni")
        self.address = LogicalAddress(
            "drmarchand", "UNI", "architecture", "rev-1", "topology"
        )
        self.notebook.add_reference("Topology", self.address)
        self.session = NavigationSession(
            self.registry, self.storage, "drmarchand", self.notebook
        )

    def test_requires_shelf_selection_before_navigation(self):
        with self.assertRaises(AddressError) as caught:
            self.session.open_reference("Topology")
        self.assertEqual(caught.exception.code, "SHELF_NOT_SELECTED")

    def test_workbench_selects_shelf_and_opens_notebook_reference(self):
        self.session.select_shelf("UNI")
        location = self.session.open_reference("Topology")
        self.assertEqual(location.book_id, "architecture")
        self.assertEqual(location.content, "Topology\nEvidence")
        self.assertEqual(self.session.current_location, location)

    def test_reference_cannot_escape_selected_shelf(self):
        self.session.select_shelf("OS")
        with self.assertRaises(AddressError) as caught:
            self.session.open_reference("Topology")
        self.assertEqual(caught.exception.code, "SHELF_CONTEXT_MISMATCH")

    def test_switching_shelf_closes_current_location(self):
        self.session.select_shelf("UNI")
        self.session.open_reference("Topology")
        self.session.select_shelf("OS")
        self.assertIsNone(self.session.current_location)

    def test_unknown_reference_does_not_fallback(self):
        self.session.select_shelf("UNI")
        with self.assertRaises(AddressError) as caught:
            self.session.open_reference("Missing")
        self.assertEqual(caught.exception.code, "REFERENCE_NOT_FOUND")

    def test_persistent_notebook_reference_provider(self):
        class PersistentNotebook(object):
            def get_notebook_reference(inner_self, notebook_id, name):
                self.assertEqual(notebook_id, "nb-persisted")
                return str(self.address)
        session = NavigationSession(
            self.registry, self.storage, "drmarchand",
            PersistentNotebook(), notebook_id="nb-persisted"
        )
        session.select_shelf("UNI")
        self.assertEqual(session.open_reference("Topology").content,
                         "Topology\nEvidence")

    def test_namespace_mismatch_rejected(self):
        with self.assertRaises(AddressError) as caught:
            self.session.select_shelf("foreign")
        self.assertEqual(caught.exception.code, "SHELF_NOT_FOUND")


if __name__ == "__main__":
    unittest.main()
