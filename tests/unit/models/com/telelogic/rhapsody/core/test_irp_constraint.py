"""Tests for the IRPConstraint wrapper in the canonical ``com.telelogic.rhapsody.core`` package."""

from types import ModuleType
from unittest.mock import Mock, patch

import pytest

import rhapsody_cli.models.core as core_module
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_annotation import IRPAnnotation
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_constraint import IRPConstraint
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from tests.unit.models.fakes import make_fake_collection, make_fake_element


def test_is_registered_for_meta_class_constraint() -> None:
    fake = make_fake_element("Constraint", properties={"name": "C1"})
    wrapped = IRPModelElement.wrap(fake)
    assert isinstance(wrapped, IRPConstraint)
    assert isinstance(wrapped, IRPAnnotation)
    assert wrapped.name == "C1"


def test_constraints_by_me_returns_collection() -> None:
    target = make_fake_element("Class", properties={"name": "Constrained"})
    fake = make_fake_element("Constraint", properties={"constraintsByMe": make_fake_collection([target])})
    result = IRPConstraint(fake).constraints_by_me
    assert isinstance(result, IRPCollection)
    assert len(result) == 1


def test_constraints_by_me_casts_generic_pywin_dispatch_to_constraint_interface(monkeypatch: pytest.MonkeyPatch) -> None:
    class RawDispatch:
        pass

    class ConstraintDispatch:
        def __init__(self) -> None:
            self.constraintsByMe = make_fake_collection([])

    raw = RawDispatch()
    typed = ConstraintDispatch()
    cast_to = Mock(return_value=typed)
    client_module = ModuleType("win32com.client")
    client_module.__dict__.update({"CastTo": cast_to, "DispatchBaseClass": RawDispatch})
    parent_module = ModuleType("win32com")
    parent_module.__dict__["client"] = client_module
    monkeypatch.setattr(core_module, "_win32com_client", client_module)

    constraint = IRPConstraint(raw)
    cast_to.assert_called_once_with(raw, "IRPConstraint")

    result = constraint.constraints_by_me

    assert isinstance(result, IRPCollection)
    assert result._com is typed.constraintsByMe


def test_constraints_by_me_keeps_com_object_when_pywin32_is_unavailable() -> None:
    raw = make_fake_element("Constraint", properties={"constraintsByMe": make_fake_collection([])})
    with patch.object(core_module, "_win32com_client", None):
        result = IRPConstraint(raw).constraints_by_me
    assert isinstance(result, IRPCollection)
    assert result._com is raw.constraintsByMe
