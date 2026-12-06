"""Integration: demo codegen reproduces PDF sections 17-18 live."""

import pytest

from rhapsody_cli.actions.demo.codegen import run
from rhapsody_cli.application import RhapsodyApplication


@pytest.mark.integration
def test_codegen_example(demo_app: RhapsodyApplication) -> None:
    summary = run(demo_app, keep=False)
    assert summary["skipped"] == []
    assert int(summary["results"]["generated_file_count"]) >= 1
