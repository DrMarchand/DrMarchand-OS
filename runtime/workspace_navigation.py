"""Workbench -> Notebook -> Bookshelf navigation integration.

The session binds a selected Shelf, resolves a named Notebook reference, and
opens the exact revision-pinned content location. It does not write content,
change revisions, or silently switch Shelves.
"""
from __future__ import print_function

from runtime.address_space import AddressError, AddressResolver, LogicalAddress


class NavigationSession(object):
    """A bounded navigation context over a Notebook and addressable Bookshelf."""

    def __init__(self, registry, storage, namespace, notebook, notebook_id=None):
        if notebook is None:
            raise ValueError("Notebook reference provider is required")
        self.registry = registry
        self.storage = storage
        self.namespace = namespace
        self.notebook = notebook
        self.notebook_id = notebook_id
        self.resolver = AddressResolver(registry, storage, namespace)
        self.active_shelf_id = None
        self.current_location = None

    def select_shelf(self, shelf_id):
        shelf = self.registry.get_shelf(shelf_id)
        if shelf.namespace != self.namespace:
            raise AddressError("NAMESPACE_MISMATCH",
                               "selected Shelf belongs to another namespace")
        self.active_shelf_id = shelf_id
        self.current_location = None
        return shelf

    def _get_reference(self, reference_name):
        if hasattr(self.notebook, "get_reference"):
            return self.notebook.get_reference(reference_name)
        if hasattr(self.notebook, "get_notebook_reference"):
            if not self.notebook_id:
                raise AddressError("NOTEBOOK_ID_REQUIRED",
                                   "persistent Notebook lookup requires notebook_id")
            return self.notebook.get_notebook_reference(
                self.notebook_id, reference_name
            )
        raise TypeError("Notebook provider does not implement reference lookup")

    def open_reference(self, reference_name):
        if self.active_shelf_id is None:
            raise AddressError("SHELF_NOT_SELECTED",
                               "select a Shelf before opening a Notebook reference")
        address = self._get_reference(reference_name)
        return self.open_address(address)

    def open_address(self, address):
        if self.active_shelf_id is None:
            raise AddressError("SHELF_NOT_SELECTED",
                               "select a Shelf before opening an address")
        parsed = LogicalAddress.parse(str(address))
        if parsed.namespace != self.namespace:
            raise AddressError("NAMESPACE_MISMATCH", "address namespace mismatch")
        if parsed.shelf_id != self.active_shelf_id:
            raise AddressError("SHELF_CONTEXT_MISMATCH",
                               "Notebook reference points outside active Shelf")
        location = self.resolver.resolve(
            parsed, active_shelf_id=self.active_shelf_id
        )
        self.current_location = location
        return location

    def close_location(self):
        previous = self.current_location
        self.current_location = None
        return previous
