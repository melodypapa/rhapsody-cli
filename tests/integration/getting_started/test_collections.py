"""Integration: demo collections reproduces PDF section 7 live."""

import pytest

from rhapsody_cli.actions.demo.collections import CollectionsDemo
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_collections_example(demo_app: RhapsodyApplication) -> None:
    summary = CollectionsDemo(demo_app, keep=False).run()
    assert summary["skipped"] == []
    assert summary["results"]["has_package_meta_class"] == "True"
    assert int(summary["results"]["meta_class_count"]) >= 1
