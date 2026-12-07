"""IRPSearchManager wrapper (canonical Java-interface module)."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_search_query import IRPSearchQuery


def _cast_search_manager_dispatch(com_obj: object) -> object:
    """Cast a generic pywin dispatch to the concrete search-manager interface."""
    try:
        from win32com.client import CastTo, DispatchBaseClass
    except ImportError:
        return com_obj
    if isinstance(com_obj, DispatchBaseClass):
        return CastTo(com_obj, "IRPSearchManager")
    return com_obj


class IRPSearchManager(IRPModelElement):
    """Wraps ``IRPSearchManager``: used to carry out a search in a Rhapsody model."""

    def __init__(self, com_obj: object) -> None:
        super().__init__(_cast_search_manager_dispatch(com_obj))

    # IRPSearchManager method parity checklist:
    # [x] create_search_query            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] search                       [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] search_and_show_results         [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] search_async                  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_interface_name             [x] impl (inherited from rp_model_element)
    # No deprecated IRPSearchManager methods.

    @property
    def interface_name(self) -> str:
        """Returns the interface name of this search manager.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchManager::getInterfaceName()
        """
        return str(self.get_com_property(self._com, "interfaceName"))

    def create_search_query(self) -> IRPSearchQuery:
        """Creates a search query object.

        Returns:
            IRPSearchQuery: The search query object that was created.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchManager::createSearchQuery()
        """
        return IRPSearchQuery(self.call_com(lambda: self._com.CreateSearchQuery()))

    def search(self, p_search_query: IRPSearchQuery) -> IRPCollection:
        """Searches the model using the specified search query.

        Args:
            p_search_query: The search query to use to search the model.

        Returns:
            IRPCollection: Collection of the model elements returned by the search.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchManager::search(com.telelogic.rhapsody.core.IRPSearchQuery pSearchQuery)
        """
        return IRPCollection(self.call_com(lambda: self._com.Search(p_search_query._com)))

    def search_and_show_results(self, p_search_query: IRPSearchQuery) -> None:
        """Searches the model using the specified search query, and shows the
        results in the Search tab of the Output window.

        Args:
            p_search_query: The search query to use to search the model.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchManager::searchAndShowResults(com.telelogic.rhapsody.core.IRPSearchQuery pSearchQuery)
        """
        self.call_com(lambda: self._com.SearchAndShowResults(p_search_query._com))

    def search_async(self, p_search_query: IRPSearchQuery) -> None:
        """Searches the model asynchronously, allowing you to continue working
        in Rhapsody.

        Args:
            p_search_query: The search query to use to search the model.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchManager::searchAsync(com.telelogic.rhapsody.core.IRPSearchQuery pSearchQuery)
        """
        self.call_com(lambda: self._com.SearchAsync(p_search_query._com))
