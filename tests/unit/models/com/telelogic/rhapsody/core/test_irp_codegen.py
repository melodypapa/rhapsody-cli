"""Focused unit test for the IRPCodegen wrapper stub."""

import rhapsody_cli.models.com.telelogic.rhapsody.core.irp_codegen as irp_codegen


def test_stub_module_imports_without_side_effects() -> None:
    """The generated stub is currently empty; importing it must not touch COM."""
    assert irp_codegen.__doc__ is not None
