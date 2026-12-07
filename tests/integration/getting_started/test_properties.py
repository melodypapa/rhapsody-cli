"""Integration: demo properties reproduces PDF section 9 live."""

import pytest

from rhapsody_cli.actions.demo.properties import PropertiesDemo
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_properties_example(demo_app: RhapsodyApplication) -> None:
    summary = PropertiesDemo(demo_app, keep=False).run()
    if "property_key" not in summary["results"]:
        pytest.skip("; ".join(summary["skipped"]))
    assert summary["results"]["initial_value"] == "True"
    assert summary["results"]["after_set"] == "False"
    assert summary["results"]["explicit_after_override"] == "False"
