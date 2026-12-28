"""Typed Workbench routes for Composition, Journal, and Atlas.

Composition and Journal are Bookshelf-backed Book media types. Atlas remains a
separate relationship/identity/state-reference domain and is reached through an
explicit Atlas resolver adapter; it is not copied into Bookshelf.
"""
from __future__ import print_function

from collections import namedtuple

from runtime.address_space import AddressError, LogicalAddress


RouteRecord = namedtuple("RouteRecord", "name route_type target")


class TypedNotebookIndex(object):
    """Notebook index that preserves target-domain identity in each reference."""

    ROUTE_TYPES = ("composition", "journal", "atlas")

    def __init__(self, notebook_id):
        if not isinstance(notebook_id, str) or not notebook_id.strip():
            raise ValueError("notebook_id is required")
        self.notebook_id = notebook_id.strip()
        self._routes = {}

    def add_bookshelf_route(self, name, route_type, address):
        if route_type not in ("composition", "journal"):
            raise AddressError("ROUTE_TYPE_INVALID",
                               "Bookshelf routes must be Composition or Journal")
        parsed = LogicalAddress.parse(str(address))
        return self._add(name, route_type, str(parsed))

    def add_atlas_route(self, name, atlas_uri):
        if not isinstance(atlas_uri, str) or not atlas_uri.startswith("atlas://"):
            raise AddressError("INVALID_ATLAS_ADDRESS",
                               "Atlas route requires an atlas:// URI")
        return self._add(name, "atlas", atlas_uri)

    def _add(self, name, route_type, target):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("route name is required")
        name = name.strip()
        if name in self._routes:
            raise AddressError("REFERENCE_EXISTS", "Notebook route already exists")
        record = RouteRecord(name, route_type, target)
        self._routes[name] = record
        return record

    def get_route(self, name):
        try:
            return self._routes[name]
        except KeyError:
            raise AddressError("REFERENCE_NOT_FOUND",
                               "Notebook route not found")

    def routes(self):
        return tuple(self._routes[key] for key in sorted(self._routes))


class WorkspaceTopology(object):
    """Dispatches Workbench navigation without collapsing domain boundaries."""

    def __init__(self, navigation_session, notebook, atlas_resolver=None):
        self.navigation = navigation_session
        self.notebook = notebook
        self.atlas_resolver = atlas_resolver

    def open_composition(self, route_name):
        return self._open_bookshelf_type(route_name, "composition")

    def open_journal(self, route_name):
        return self._open_bookshelf_type(route_name, "journal")

    def _open_bookshelf_type(self, route_name, expected_type):
        route = self.notebook.get_route(route_name)
        if route.route_type != expected_type:
            raise AddressError("ROUTE_TYPE_MISMATCH",
                               "Notebook route is not {0}".format(expected_type))
        address = LogicalAddress.parse(route.target)
        book = self.navigation.registry.get_book(address.shelf_id, address.book_id)
        if book.media_type != expected_type:
            raise AddressError("BOOK_TYPE_MISMATCH",
                               "Bookshelf Book media type does not match route")
        return self.navigation.open_address(route.target)

    def open_atlas(self, route_name):
        route = self.notebook.get_route(route_name)
        if route.route_type != "atlas":
            raise AddressError("ROUTE_TYPE_MISMATCH",
                               "Notebook route is not Atlas")
        if self.atlas_resolver is None:
            raise AddressError("ATLAS_ADAPTER_UNAVAILABLE",
                               "Atlas resolver adapter is not configured")
        result = self.atlas_resolver(route.target)
        return result
