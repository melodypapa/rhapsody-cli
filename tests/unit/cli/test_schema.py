"""Task 4: offline introspection — `help` command catalog and `schema` lookups.

Ground truth per AGENTS.md: existence from the packaged authority catalog
(a copy of docs/reports/pywin32_authority.json shipped as package data),
never runtime COM probing. `documented_unavailable` members surface as
``kind: "unavailable"`` so agents never discover a stub by calling it.
"""

from pathlib import Path

import pytest

from rhapsody_cli.cli.schema import AuthorityCatalog, CommandCatalog
from rhapsody_cli.exceptions import CliExecutionError


def test_lookup_member_method() -> None:
    result = AuthorityCatalog.lookup_member("IRPApplication", "checkModel")
    assert result == {"interface": "IRPApplication", "member": "checkModel", "kind": "method", "source": "pywin32_authority.json"}


def test_lookup_member_property() -> None:
    result = AuthorityCatalog.lookup_member("IRPStatechart", "graphicalElements")
    assert result["kind"] == "property"


def test_lookup_member_unavailable_stub() -> None:
    result = AuthorityCatalog.lookup_member("IRPActor", "addEventReceptionWithEvent")
    assert result["kind"] == "unavailable"


def test_lookup_member_unknown_interface() -> None:
    with pytest.raises(CliExecutionError) as exc_info:
        AuthorityCatalog.lookup_member("IRPNotAThing", "whatever")
    assert exc_info.value.exit_code == 2
    assert exc_info.value.category == "validation"


def test_lookup_member_unknown_member() -> None:
    with pytest.raises(CliExecutionError) as exc_info:
        AuthorityCatalog.lookup_member("IRPApplication", "bogusMember")
    assert exc_info.value.exit_code == 2
    assert exc_info.value.category == "validation"


def test_catalog_loads_from_package_data(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """The loader resolves via importlib.resources — independent of cwd and docs/."""
    monkeypatch.chdir(tmp_path)  # a cwd-relative docs/ path would now fail
    document = AuthorityCatalog.load()
    assert "IRPApplication" in document["catalog"]
    assert "checkModel" in document["catalog"]["IRPApplication"]


def test_build_command_catalog_sorted_and_complete() -> None:
    from rhapsody_cli.cli.cli import build_registry, build_root_parser

    registry = build_registry()
    build_root_parser(registry)  # proves the catalog can be built from the real parser
    catalog = CommandCatalog.build(registry)
    names = [entry["name"] for entry in catalog]
    assert names == sorted(names)
    entry = next(item for item in catalog if item["name"] == "package")
    assert entry["help"] == "Manage packages"
    assert entry["arguments"] == ["create", "delete", "list", "update", "view"]
    connect_entry = next(item for item in catalog if item["name"] == "connect")
    assert "--timeout" in connect_entry["arguments"]
