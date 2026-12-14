"""Integration tests for the generic exchange path (SWR_XCH_014).

Windows + Rhapsody only. These tests answer what the unit fakes cannot:

- which ``getMetaClass()`` strings Rhapsody really reports (the exporter writes
  them as ``type`` and the importer feeds them back to ``addNewAggr``),
- that an element type with no curated handler round-trips and re-imports
  without duplicates, and
- that a Package/Class sibling-name collision is rejected before the importer
  asks the live server to create either element.
"""

import argparse
import uuid
from pathlib import Path
from typing import Dict, Iterator, List, cast
from unittest.mock import patch

import pytest

from rhapsody_cli.actions.transfer.importer import ImportAction
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.exceptions import CliExecutionError
from rhapsody_cli.exchange.exporter import RhapsodyExporter
from rhapsody_cli.exchange.importer import RhapsodyImporter
from rhapsody_cli.exchange.schema import ExchangeSchema
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_tag import IRPTag


def _walk(specs: List[Dict[str, object]]) -> Iterator[Dict[str, object]]:
    """Yield every element document at any depth."""
    for spec in specs:
        yield spec
        yield from _walk(cast(List[Dict[str, object]], spec.get(ExchangeSchema.CHILDREN_KEY, [])))


@pytest.mark.integration
class TestGenericExchange:
    """Element types without a curated handler round-trip through the live API."""

    @staticmethod
    def _unique(prefix: str) -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def test_unlisted_metaclass_round_trips_and_reimports_idempotently(self, rhapsody_app: RhapsodyApplication, test_project: IRPProject) -> None:
        source = test_project.add_package(self._unique("XchSrcPkg"))
        target = test_project.add_package(self._unique("XchDstPkg"))
        try:
            name = self._unique("Note")
            comment = source.add_new_aggr("Comment", name)
            comment.description = "Generic exchange note"

            exporter = RhapsodyExporter(app=rhapsody_app)
            data = exporter.export(source)
            specs = cast(List[Dict[str, object]], data["rhapsody-model"])
            exported = next(spec for spec in specs if spec[ExchangeSchema.TYPE_KEY] == comment.meta_class and spec["name"] == name)
            assert exported["description"] == "Generic exchange note"
            assert exporter.exchange_stats is not None
            assert exporter.exchange_stats["skipped"] == []

            importer = RhapsodyImporter(app=rhapsody_app)
            stats = importer.import_template(data, target)
            assert stats["skipped"] == 0
            assert stats["warnings"] == []
            assert target.find_nested_element(name, comment.meta_class) is not None

            again = importer.import_template(data, target)
            assert again["created"] == 0
            assert again["found"] == len(specs)
        finally:
            source.delete_from_project()
            target.delete_from_project()

    def test_sibling_package_class_collision_is_rejected_before_creation(self, rhapsody_app: RhapsodyApplication, test_project: IRPProject, tmp_path: Path) -> None:
        """A same-named Package and Class sibling is rejected with source lines
        before import_template runs, leaving the live target package untouched.
        """
        target = test_project.add_package(self._unique("XchCollisionTarget"))
        document = tmp_path / "collision.yaml"
        document.write_text(
            """version: 3
rhapsody-model:
  - name: HAL
    type: Package
    children:
      - name: HAL
        type: Class
      - name: HAL
        type: Package
""",
            encoding="utf-8",
        )
        args = argparse.Namespace(
            path=target.name,
            file=[str(document)],
            file_format=None,
            mode="apply",
            format="json",
            dry_run=False,
            no_save=True,
            strict=False,
            yes=True,
        )
        action = ImportAction()
        try:
            with patch.object(action, "_connect_app", return_value=rhapsody_app), patch.object(action, "resolve_and_validate_meta_class", return_value=target):
                with pytest.raises(CliExecutionError, match=r"collision\.yaml:8: name 'HAL' \(Package\) conflicts with sibling 'HAL' \(Class\) at .*collision\.yaml:6"):
                    action.execute(args)

            assert target.find_nested_element("HAL", "Package") is None
            assert target.find_nested_element("HAL", "Class") is None
        finally:
            target.delete_from_project()

    def test_live_relation_takes_the_curated_exporter(self, rhapsody_app: RhapsodyApplication, test_project: IRPProject) -> None:
        """An association is stored under its own metaclass (for example AssociationEnd).

        Whatever that string is, it must normalize onto the relation handler so
        ``from``/``to`` are exported instead of a hollow generic shell.
        """
        pkg = test_project.add_package(self._unique("XchRelPkg"))
        try:
            source_class = pkg.add_class(self._unique("RelSource"))
            target_class = pkg.add_class(self._unique("RelTarget"))
            source_class.add_relation_to(target_class, self._unique("role"), "Association", "1", self._unique("role"), "Association", "1", "")

            data = RhapsodyExporter(app=rhapsody_app).export(pkg)
            specs = list(_walk(cast(List[Dict[str, object]], data["rhapsody-model"])))
            relation_specs = [spec for spec in specs if ExchangeSchema.normalize_type(cast(str, spec[ExchangeSchema.TYPE_KEY])) == "Relation"]

            assert relation_specs, [spec[ExchangeSchema.TYPE_KEY] for spec in specs]
            assert all("from" in spec and "to" in spec for spec in relation_specs)
        finally:
            pkg.delete_from_project()

    def test_local_tag_value_is_exported(self, rhapsody_app: RhapsodyApplication, test_project: IRPProject) -> None:
        """IRPTag exposes ``value`` (there is no ``getValue``): the tag's value reaches the document."""
        pkg = test_project.add_package(self._unique("XchTagPkg"))
        try:
            owner = pkg.add_class(self._unique("TagOwner"))
            tag_name = self._unique("Tag")
            tag = IRPTag(owner.add_new_aggr("Tag", tag_name)._com)
            tag.value = "active"

            data = RhapsodyExporter(app=rhapsody_app).export(pkg)
            specs = cast(List[Dict[str, object]], data["rhapsody-model"])
            owner_spec = next(spec for spec in specs if spec["name"] == owner.name)

            assert owner_spec["tags"] == {tag_name: "active"}
        finally:
            pkg.delete_from_project()
