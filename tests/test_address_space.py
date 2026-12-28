import unittest

from runtime.address_space import (
    AddressError, AddressResolver, InMemoryStorageAdapter, LogicalAddress,
    NotebookIndex, ShelfRegistry,
)


class BookshelfAddressSpaceTests(unittest.TestCase):
    def setUp(self):
        self.registry = ShelfRegistry()
        self.registry.add_shelf("UNI-v0", "drmarchand", "UNI")
        self.registry.add_shelf("OS", "drmarchand", "Operating System")
        self.storage = InMemoryStorageAdapter()
        self.storage.put_revision(
            "book-architecture", "rev-0001",
            "Introduction\nTopology\nRelationships\nConclusion",
            {"topology-anchor": (2, 3)},
        )
        self.registry.add_book("UNI-v0", "book-architecture", "Architecture")
        self.resolver = AddressResolver(self.registry, self.storage, "drmarchand")

    def address(self, shelf="UNI-v0", book="book-architecture",
                revision="rev-0001", anchor="topology-anchor"):
        return LogicalAddress(
            "drmarchand", shelf, book, revision, anchor
        )

    def test_round_trip_canonical_address(self):
        address = self.address()
        self.assertEqual(str(LogicalAddress.parse(str(address))), str(address))

    def test_resolves_anchor_and_revision_relative_line_hint(self):
        result = self.resolver.resolve(self.address())
        self.assertEqual((result.start_line, result.end_line), (2, 3))
        self.assertEqual(result.content, "Topology\nRelationships")

    def test_notebook_indexes_location_without_containing_book(self):
        notebook = NotebookIndex("notebook-1")
        notebook.add_reference("Topology", self.address())
        self.assertEqual(notebook.get_reference("Topology"), str(self.address()))

    def test_duplicate_titles_across_shelves_do_not_collide(self):
        self.registry.add_book("OS", "book-runtime", "Architecture")
        self.assertNotEqual(
            self.registry.get_book("UNI-v0", "book-architecture"),
            self.registry.get_book("OS", "book-runtime"),
        )

    def test_active_shelf_mismatch_fails_closed(self):
        with self.assertRaises(AddressError) as caught:
            self.resolver.resolve(self.address(), active_shelf_id="OS")
        self.assertEqual(caught.exception.code, "SHELF_CONTEXT_MISMATCH")

    def test_missing_anchor_is_explicit(self):
        with self.assertRaises(AddressError) as caught:
            self.resolver.resolve(self.address(anchor="missing"))
        self.assertEqual(caught.exception.code, "ANCHOR_NOT_FOUND")

    def test_missing_book_does_not_fall_back_to_other_shelf(self):
        address = self.address(shelf="OS")
        with self.assertRaises(AddressError) as caught:
            self.resolver.resolve(address)
        self.assertEqual(caught.exception.code, "BOOK_NOT_FOUND")

    def test_revision_is_immutable(self):
        with self.assertRaises(AddressError) as caught:
            self.storage.put_revision(
                "book-architecture", "rev-0001", "changed",
                {"topology-anchor": (1, 1)},
            )
        self.assertEqual(caught.exception.code, "REVISION_EXISTS")

    def test_invalid_line_span_is_rejected(self):
        with self.assertRaises(ValueError):
            self.storage.put_revision(
                "other-book", "rev-1", "one line",
                {"bad": (1, 2)},
            )


if __name__ == "__main__":
    unittest.main()
