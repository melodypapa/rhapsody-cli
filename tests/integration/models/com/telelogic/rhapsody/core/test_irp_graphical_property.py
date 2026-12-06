"""Integration tests for IRPGraphicalProperty with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_graphical_property import IRPGraphicalProperty
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


@pytest.mark.integration
class TestIRPGraphicalPropertyIntegration:
    """Integration tests for IRPGraphicalProperty with real Rhapsody COM API."""

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def _property(self, pkg: IRPPackage) -> IRPGraphicalProperty:
        """Fetch a built-in graphical property from a real node.

        ``addProperty`` rejects every property type on this build, so a custom
        property cannot be created; the built-in properties on a fresh
        object-model node are authentic fixtures for the read-only members.
        """
        diagram = IRPDiagram(pkg.add_object_model_diagram(self._unique("GpDiagram"))._com)
        created_class = pkg.add_class(self._unique("GpClass"))
        node = diagram.add_new_node_for_element(created_class, 20, 20, 80, 50)
        prop = IRPGraphicalProperty(node.get_all_graphical_properties().get_item(1))
        assert isinstance(prop, IRPGraphicalProperty)
        return prop

    def test_key(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("GpKeyPkg"))
        try:
            prop = self._property(pkg)

            # 2026-11-30 live: item 1 on a fresh object-model node is the
            # built-in AttributesDisplay property.
            assert prop.key == "AttributesDisplay"
        finally:
            pkg.delete_from_project()

    def test_value(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("GpValuePkg"))
        try:
            prop = self._property(pkg)

            # 2026-11-30 live: the built-in AttributesDisplay property reads
            # 'Explicit' on a fresh object-model node.
            assert prop.key == "AttributesDisplay"
            assert prop.value == "Explicit"
        finally:
            pkg.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "2026-11-30 live blocker: the live IRPGraphicalProperty dispatch exposes no "
            "interfaceName attribute (COM AttributeError); addProperty also rejects every "
            "property type, so no custom property supplies this member. Exact catalog "
            "binding retained; issue #202."
        )
    )
    def test_interface_name(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("GpInterfacePkg"))
        try:
            prop = self._property(pkg)

            assert prop.interface_name == "IRPGraphicalProperty"
        finally:
            pkg.delete_from_project()
