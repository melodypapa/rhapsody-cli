"""Integration: demo model-elements reproduces PDF sections 3-6 live."""

import pytest

from rhapsody_cli.actions.demo.model_elements import ModelElementsDemo
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_model_elements_example(demo_app: RhapsodyApplication) -> None:
    summary = ModelElementsDemo(demo_app, keep=False).run()
    assert summary["skipped"] == []
    assert summary["results"]["package_name"] == "GreeterPackage"
    assert summary["results"]["found_meta_class"] == "Package"
    assert summary["results"]["recursive_found"] == "True"
    assert summary["results"]["writer_class"] == "TextWriter"
    assert summary["results"]["add_new_aggr_meta_class"] == "Class"
