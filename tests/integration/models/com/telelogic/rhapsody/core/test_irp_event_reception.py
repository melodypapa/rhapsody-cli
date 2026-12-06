"""Integration tests for IRPEventReception with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event import IRPEvent
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event_reception import IRPEventReception
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


@pytest.mark.integration
class TestIRPEventReceptionIntegration:
    """Integration tests for IRPEventReception with real Rhapsody COM API."""

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    @staticmethod
    def _reception(pkg: IRPPackage) -> IRPEventReception:
        classifier = pkg.add_class(TestIRPEventReceptionIntegration._unique("ReceptionClass"))
        reception = classifier.add_event_reception(TestIRPEventReceptionIntegration._unique("Reception"))
        assert isinstance(reception, IRPEventReception)
        return reception

    def test_get_event(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("ReceptionGetPkg"))
        try:
            reception = self._reception(pkg)
            event = IRPEvent(pkg.add_event(self._unique("ReceptionEvent"))._com)
            reception.set_event(event)

            result = reception.get_event()

            assert result is not None
            assert result.base_event is None
            assert result.super_event is None
        finally:
            pkg.delete_from_project()

    def test_get_event_returns_the_reception_event(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("ReceptionUnsetPkg"))
        try:
            classifier = pkg.add_class(self._unique("ReceptionClass"))
            reception_name = self._unique("Reception")
            reception = classifier.add_event_reception(reception_name)

            # Live contract (2026-11-30): a reception always carries an event,
            # auto-created and named after the reception itself.
            event = reception.get_event()

            assert event is not None
            assert event.name == reception.name
        finally:
            pkg.delete_from_project()

    def test_set_event(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("ReceptionSetPkg"))
        try:
            reception = self._reception(pkg)
            event = IRPEvent(pkg.add_event(self._unique("ReceptionSetEvent"))._com)

            reception.set_event(event)
            result = reception.get_event()

            assert result is not None
            assert result.base_event is None
        finally:
            pkg.delete_from_project()
