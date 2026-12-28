import os
import tempfile
import unittest

from runtime.address_space import AddressError, AddressResolver, LogicalAddress
from runtime.storage_sqlite import SQLiteBookshelfAdapter


class SQLiteBookshelfTests(unittest.TestCase):
    def setUp(self):
        handle, self.path = tempfile.mkstemp(prefix="bookshelf-", suffix=".db")
        os.close(handle)
        os.unlink(self.path)
        self.store = SQLiteBookshelfAdapter(self.path)
        self.store.add_shelf("UNI", "drmarchand", "UNI")
        self.store.add_shelf("OS", "drmarchand", "Operating System")
        self.store.add_book("UNI", "shared-book-id", "Architecture")
        self.store.add_book("OS", "shared-book-id", "Architecture")
        self.store.put_revision(
            "UNI", "shared-book-id", "rev-1",
            "Title\nTopology\nRelationships",
            {"topology": (2, 3)},
        )
        self.store.put_revision(
            "OS", "shared-book-id", "rev-1",
            "Runtime\nExecution\nLifecycle",
            {"runtime": (1, 2)},
        )

    def tearDown(self):
        self.store.close()
        if os.path.exists(self.path):
            os.unlink(self.path)
        for suffix in ("-wal", "-shm"):
            candidate = self.path + suffix
            if os.path.exists(candidate):
                os.unlink(candidate)

    def test_shelves_and_books_survive_reopen(self):
        self.store.close()
        self.store = SQLiteBookshelfAdapter(self.path)
        self.assertEqual([x.shelf_id for x in self.store.list_shelves()],
                         ["OS", "UNI"])
        self.assertEqual(self.store.get_book("UNI", "shared-book-id").title,
                         "Architecture")

    def test_same_book_and_revision_ids_are_shelf_scoped(self):
        uni = self.store.get_revision_for_shelf("UNI", "shared-book-id", "rev-1")
        os_revision = self.store.get_revision_for_shelf("OS", "shared-book-id", "rev-1")
        self.assertNotEqual(uni.content, os_revision.content)

    def test_resolver_uses_shelf_scoped_revision(self):
        resolver = AddressResolver(self.store, self.store, "drmarchand")
        address = LogicalAddress("drmarchand", "OS", "shared-book-id",
                                 "rev-1", "runtime")
        result = resolver.resolve(address, active_shelf_id="OS")
        self.assertEqual(result.content, "Runtime\nExecution")

    def test_notebook_reference_persists(self):
        address = str(LogicalAddress("drmarchand", "UNI", "shared-book-id",
                                     "rev-1", "topology"))
        self.store.add_notebook_reference("nb-1", "Topology", address)
        self.store.close()
        self.store = SQLiteBookshelfAdapter(self.path)
        self.assertEqual(
            self.store.get_notebook_reference("nb-1", "Topology"), address
        )

    def test_revision_is_immutable(self):
        with self.assertRaises(AddressError) as caught:
            self.store.put_revision(
                "UNI", "shared-book-id", "rev-1", "overwrite",
                {"topology": (1, 1)},
            )
        self.assertEqual(caught.exception.code, "REVISION_EXISTS")

    def test_duplicate_notebook_reference_is_rejected(self):
        address = str(LogicalAddress("drmarchand", "UNI", "shared-book-id",
                                     "rev-1", "topology"))
        self.store.add_notebook_reference("nb-1", "Topology", address)
        with self.assertRaises(AddressError) as caught:
            self.store.add_notebook_reference("nb-1", "Topology", address)
        self.assertEqual(caught.exception.code, "REFERENCE_EXISTS")

    def test_notebook_rejects_invalid_logical_address(self):
        with self.assertRaises(AddressError) as caught:
            self.store.add_notebook_reference("nb-1", "Bad", "not-a-bookshelf-uri")
        self.assertEqual(caught.exception.code, "INVALID_ADDRESS")

    def test_unknown_shelf_does_not_accept_book(self):
        with self.assertRaises(AddressError) as caught:
            self.store.add_book("missing", "book", "Title")
        self.assertEqual(caught.exception.code, "SHELF_NOT_FOUND")

    def test_integrity_hash_checked_on_read(self):
        self.store._connection.execute(
            "UPDATE revisions SET content = ? WHERE shelf_id = ? AND book_id = ?",
            ("tampered", "UNI", "shared-book-id"),
        )
        with self.assertRaises(AddressError) as caught:
            self.store.get_revision_for_shelf("UNI", "shared-book-id", "rev-1")
        self.assertEqual(caught.exception.code, "INTEGRITY_FAILURE")


if __name__ == "__main__":
    unittest.main()
