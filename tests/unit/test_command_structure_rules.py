"""Structural rules for CLI command packages (AGENTS.md "Command package rules").

Rule 1 — one command, one package: every command group's actions live in one
``actions/<domain>/`` package and never import another command's package.
Command-neutral shared infrastructure lives only in ``actions/abstract_action.py``
(COM-touching base classes), ``actions/support.py`` (grandfathered pure
helpers) and ``exchange/`` (document contracts).

Rule 2 — base.py defines the common methods: when two or more actions of one
command share behavior, that behavior lives in the package's ``base.py`` as
``Abstract<Domain>Action`` (exemplar: ``actions/attribute/base.py``).
"""

from __future__ import annotations

import re
from pathlib import Path

from rhapsody_cli.actions.codegen.base import AbstractCodegenAction
from rhapsody_cli.actions.codegen.build import CodegenBuildAction
from rhapsody_cli.actions.codegen.clean import CodegenCleanAction
from rhapsody_cli.actions.codegen.generate import CodegenGenerateAction
from rhapsody_cli.actions.transfer.export import ExportAction
from rhapsody_cli.actions.transfer.importer import ImportAction

ACTIONS_ROOT = Path(__file__).resolve().parents[2] / "src" / "rhapsody_cli" / "actions"

#: Command-neutral shared modules every package may import.
SANCTIONED_SHARED = {"abstract_action", "support"}

#: Packages pinned by rule 2 as owning shared behavior in base.py.
PACKAGES_WITH_BASE = {"attribute", "classifier", "operation", "package", "port", "codegen"}


def _action_packages() -> list[str]:
    """Return the action package names (directories under actions/)."""
    return sorted(entry.name for entry in ACTIONS_ROOT.iterdir() if entry.is_dir() and not entry.name.startswith("__"))


def _imported_action_packages(path: Path) -> set[str]:
    """Return the action packages a module imports from."""
    text = path.read_text(encoding="utf-8")
    return set(re.findall(r"from rhapsody_cli\.actions\.([a-z_]+)", text))


def test_no_action_package_imports_another_command_package() -> None:
    """Rule 1: imports across command packages are violations."""
    violations: list[str] = []
    for package in _action_packages():
        for module in (ACTIONS_ROOT / package).glob("*.py"):
            if module.name == "__init__.py":
                continue
            for target in _imported_action_packages(module):
                if package == target or target in SANCTIONED_SHARED:
                    continue
                violations.append(f"{package}/{module.name} imports actions.{target}")
    assert violations == []


def test_packages_with_shared_behavior_define_base() -> None:
    """Rule 2: packages pinned as sharing behavior carry base.py."""
    missing = [package for package in PACKAGES_WITH_BASE if not (ACTIONS_ROOT / package / "base.py").is_file()]
    assert missing == []


def test_codegen_actions_inherit_their_base() -> None:
    """Rule 2: codegen actions carry no private copies of the shared _report."""
    for action in (CodegenBuildAction, CodegenCleanAction, CodegenGenerateAction):
        assert issubclass(action, AbstractCodegenAction)
        assert "_report" not in action.__dict__, f"{action.__name__} must use AbstractCodegenAction._report"


def test_transfer_commands_do_not_depend_on_the_class_command_package() -> None:
    """Rule 1: the export/import root commands stand on shared infrastructure only."""
    for action in (ExportAction, ImportAction):
        bases = [base.__name__ for base in action.__mro__]
        assert "AbstractPackageAction" not in bases, f"{action.__name__} must not inherit from actions/package"
