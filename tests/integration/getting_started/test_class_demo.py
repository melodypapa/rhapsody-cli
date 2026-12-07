"""Integration: demo class-demo reproduces the PDF ClassDemo live."""

import pytest

from rhapsody_cli.actions.demo.class_demo import ClassDemo
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_class_demo_example(demo_app: RhapsodyApplication) -> None:
    summary = ClassDemo(demo_app, keep=False).run()
    assert summary["skipped"] == []
    assert summary["results"]["stills_base_count_initial"] == "1"
    assert summary["results"]["stills_base_count_after_delete"] == "0"
    assert summary["results"]["video_base_count_after_delete_superclass"] == "0"
    assert summary["results"]["find_derived"] == "StillsCamera"
    assert summary["results"]["find_base"] == "Camera"
    assert summary["results"]["attribute_count"] == "4"
    assert summary["results"]["attribute_count_after_delete"] == "3"
    assert summary["results"]["stills_own_attributes"] == "1"
    assert summary["results"]["stills_attributes_including_bases"] == "4"
    assert "checkBatteryStrength:triggered" in summary["results"]["operation_kinds"]
    assert "setResolution" in summary["results"]["final_operations"]
