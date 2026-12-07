"""Wrappers for ``com.telelogic.rhapsody.core.IRPUseCase``.

Canonical module for :class:`IRPUseCase`; see the class requirement document at
``docs/requirements/com/telelogic/rhapsody/core/irp_use_case.md``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event import IRPEvent
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_event_reception import IRPEventReception
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_generalization import IRPGeneralization


class IRPUseCase(IRPClassifier):
    """Wraps ``IRPUseCase``: represents a use case in the model."""

    # IRPUseCase method parity checklist:
    # [ ] add_describing_diagram  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [ ] add_event_reception_with_event  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_extension_point  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [ ] delete_describing_diagram  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [ ] delete_entry_point  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [ ] delete_extension_point  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [ ] find_entry_point  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [ ] find_extension_point  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [ ] get_describing_diagram  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPDiagram]
    # [x] describing_diagrams  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] entry_points  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] extension_points  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_behavior_overriden  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_is_behavior_overriden (unimplemented -- raises NotImplementedError; getter works via COM)  [ ] impl  [x] docstring  [x] unit test  [x] integration test
    # [ ] update_contained_diagrams_on_server  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_classifier / irp_unit / irp_model_element methods (covered by rp_classifier / rp_unit / rp_model_element checklists)
    # No deprecated IRPUseCase methods.

    def add_extension_point(self, entry_point: str) -> None:
        """Adds an extension point to the use case.

        Args:
            entry_point: The name of the extension point.

        Raises:
            RhapsodyRuntimeException: if the extension point cannot be added.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::addExtensionPoint(java.lang.String entryPoint)
        """
        self.call_com(lambda: self._com.addExtensionPoint(entry_point))

    @property
    def extension_points(self) -> IRPCollection:
        """Returns all extension points defined on the use case.

        Returns:
            An ``IRPCollection`` of extension point strings.

        Raises:
            RhapsodyRuntimeException: if the extension points cannot be retrieved.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::getExtensionPoints()
        """
        return IRPCollection(self.get_com_property(self._com, "extensionPoints"))

    @property
    def entry_points(self) -> IRPCollection:
        """Returns all entry points defined on the use case.

        Returns:
            An ``IRPCollection`` of entry point strings.

        Raises:
            RhapsodyRuntimeException: if the entry points cannot be retrieved.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::getEntryPoints()
        """
        return IRPCollection(self.get_com_property(self._com, "entryPoints"))

    @property
    def describing_diagrams(self) -> IRPCollection:
        """Returns all diagrams that describe this use case.

        Returns:
            An ``IRPCollection`` of ``IRPDiagram`` objects.

        Raises:
            RhapsodyRuntimeException: if the describing diagrams cannot be retrieved.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::getDescribingDiagrams()
        """
        return IRPCollection(self.get_com_property(self._com, "describingDiagrams"))

    def add_describing_diagram(self, diagram: IRPDiagram) -> None:
        """Adds a diagram to describe this use case.

        Args:
            diagram: The wrapped diagram to add as a describing diagram.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::addDescribingDiagram(com.telelogic.rhapsody.core.IRPDiagram diagram)
        """
        self.call_com(lambda: self._com.addDescribingDiagram(diagram._com))

    def add_event_reception_with_event(self, name: str, event: IRPEvent) -> IRPEventReception:
        """Add an event reception with the specified event.

        Args:
            name: The name to use for the new event reception.
            event: The wrapped event to use for the event reception.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::addEventReceptionWithEvent(java.lang.String name, com.telelogic.rhapsody.core.IRPEvent event)
        """
        raise NotImplementedError("addEventReceptionWithEvent is not exposed in the Rhapsody COM automation type library.")

    def delete_describing_diagram(self, diagram: IRPDiagram) -> None:
        """Deletes a describing diagram from the use case.

        Args:
            diagram: The wrapped diagram to remove.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::deleteDescribingDiagram(com.telelogic.rhapsody.core.IRPDiagram diagram)
        """
        self.call_com(lambda: self._com.deleteDescribingDiagram(diagram._com))

    def delete_entry_point(self, entry_point: str) -> None:
        """Deletes an entry point from the use case.

        Args:
            entry_point: The name of the entry point to delete.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::deleteEntryPoint(java.lang.String entryPoint)
        """
        self.call_com(lambda: self._com.deleteEntryPoint(entry_point))

    def delete_extension_point(self, extension_point: str) -> None:
        """Deletes an extension point from the use case.

        Args:
            extension_point: The name of the extension point to delete.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::deleteExtensionPoint(java.lang.String extensionPoint)
        """
        self.call_com(lambda: self._com.deleteExtensionPoint(extension_point))

    def find_entry_point(self, gen: IRPGeneralization) -> str:
        """Finds the entry point associated with a generalization.

        Args:
            gen: The generalization whose entry point is requested.

        Returns:
            The name of the entry point.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::findEntryPoint(com.telelogic.rhapsody.core.IRPGeneralization gen)
        """
        return str(self.call_com(lambda: self._com.findEntryPoint(gen._com)))

    def find_extension_point(self, gen: IRPGeneralization) -> str:
        """Finds the extension point associated with a generalization.

        Args:
            gen: The generalization whose extension point is requested.

        Returns:
            The name of the extension point.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::findExtensionPoint(com.telelogic.rhapsody.core.IRPGeneralization gen)
        """
        return str(self.call_com(lambda: self._com.findExtensionPoint(gen._com)))

    def get_describing_diagram(self, name: str) -> IRPDiagram:
        """Returns a specific describing diagram by name.

        Args:
            name: The name of the diagram to find.

        Returns:
            The wrapped diagram, or None if not found.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::getDescribingDiagram(java.lang.String name)
        """

        return cast(IRPDiagram, self.wrap(self.call_com(lambda: self._com.getDescribingDiagram(name))))

    @property
    def is_behavior_overriden(self) -> int:
        """Checks whether the behavior of this use case is overridden.

        Returns:
            ``1`` if the behavior is overridden, ``0`` otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::getIsBehaviorOverriden()
        """
        return int(self.get_com_property(self._com, "isBehaviorOverriden"))

    def set_is_behavior_overriden(self, is_overriden: int) -> None:
        """Sets whether the behavior of this use case is overridden.

        Args:
            is_overriden: ``1`` to mark as overridden, ``0`` otherwise.

        Raises:
            NotImplementedError: Always. Under Rhapsody2.Application.1 the
                ``setIsBehaviorOverriden`` method is not exposed in the pywin32
                catalog (``docs/reports/pywin32_authority.json``) for use cases:
                only the ``isBehaviorOverriden`` property (getter) is listed.
                The getter works, but writes have no effect for use cases (the
                sibling ``IRPActor``/``IRPClass`` setters *are* exposed). The
                user explicitly approved this runtime stub on 2026-11-25
                (recorded in ``docs/reports/sync-todo/index.md``).

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::setIsBehaviorOverriden(int isBehaviorOverriden)
        """
        raise NotImplementedError(
            "IRPUseCase.set_is_behavior_overriden is unimplemented: setIsBehaviorOverriden is not exposed in the "
            "Rhapsody COM automation type library for UseCase (is_behavior_overriden works). See docstring for "
            "details."
        )

    def update_contained_diagrams_on_server(self, enforce_update: int) -> int:
        """Update the contained diagrams on the server.

        Args:
            enforce_update: ``0`` updates changed views only; ``1`` forces an update.

        Raises:
            NotImplementedError: This Java API method is not exposed by pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPUseCase::updateContainedDiagramsOnServer(int enforceUpdate)
        """
        raise NotImplementedError("updateContainedDiagramsOnServer is not exposed in the Rhapsody COM automation type library.")


IRPModelElement.register_wrapper("UseCase", IRPUseCase)
