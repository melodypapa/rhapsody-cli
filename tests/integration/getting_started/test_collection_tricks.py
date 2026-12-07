"""Integration: demo collection-tricks reproduces the PDF CollectionHandler live."""

import pytest

from rhapsody_cli.actions.demo.collection_tricks import CollectionTricksDemo
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_collection_tricks_example(demo_app: RhapsodyApplication) -> None:
    summary = CollectionTricksDemo(demo_app, keep=False).run()
    assert summary["skipped"] == []
    assert summary["results"]["initial_count"] == "5"
    assert summary["results"]["after_empty_count"] == "0"
    assert summary["results"]["after_add_count"] == "2"
    assert summary["results"]["item_1"] == "Car"
    assert summary["results"]["item_2"] == "Jeep"
    assert summary["results"]["after_extend_count"] == "5"
    assert int(summary["results"]["diagram_elements"]) >= 5
