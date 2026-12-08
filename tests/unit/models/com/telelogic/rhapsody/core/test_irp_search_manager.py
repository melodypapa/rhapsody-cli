"""Unit tests for IRPSearchManager."""

from unittest.mock import patch

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_search_manager import IRPSearchManager
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_search_query import IRPSearchQuery
from tests.unit.models.fakes import make_fake_collection, make_fake_element


class TestIRPSearchManager:
    def test_interface_name_binding(self) -> None:
        fake = make_fake_element("SearchManager", properties={"interfaceName": "IRPSearchManager"})
        assert IRPSearchManager(fake).interface_name == "IRPSearchManager"

    def test_create_search_query_binding(self) -> None:
        fake = make_fake_element("SearchManager")
        fake.CreateSearchQuery.return_value = make_fake_element("SearchQuery")
        result = IRPSearchManager(fake).create_search_query()
        assert isinstance(result, IRPSearchQuery)
        fake.CreateSearchQuery.assert_called_once_with()

    def test_search_binding(self) -> None:
        fake = make_fake_element("SearchManager")
        fake.Search.return_value = make_fake_collection([make_fake_element("X")])
        query = IRPSearchQuery(make_fake_element("SearchQuery"))
        result = IRPSearchManager(fake).search(query)
        assert isinstance(result, IRPCollection)
        fake.Search.assert_called_once_with(query._com)

    def test_search_and_show_results_binding(self) -> None:
        fake = make_fake_element("SearchManager")
        query = IRPSearchQuery(make_fake_element("SearchQuery"))
        IRPSearchManager(fake).search_and_show_results(query)
        fake.SearchAndShowResults.assert_called_once_with(query._com)

    def test_search_async_binding(self) -> None:
        fake = make_fake_element("SearchManager")
        query = IRPSearchQuery(make_fake_element("SearchQuery"))
        IRPSearchManager(fake).search_async(query)
        fake.SearchAsync.assert_called_once_with(query._com)

    def test_constructor_casts_generic_pywin_dispatch(self) -> None:
        raw = make_fake_element("SearchManager")
        typed = object()

        with patch.object(IRPModelElement, "cast_to_interface", return_value=typed) as cast_to_interface:
            manager = IRPSearchManager(raw)

        cast_to_interface.assert_called_once_with(raw, "IRPSearchManager")
        assert manager._com is typed
