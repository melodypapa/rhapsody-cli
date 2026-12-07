"""IRPInstanceSpecification wrapper (com.telelogic.rhapsody.core)."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance_slot import IRPInstanceSlot


class IRPInstanceSpecification(IRPModelElement):
    """Wraps ``IRPInstanceSpecification``: an instance of a classifier.

    JavaDoc ``getClassifier`` / ``setClassifier`` and ``getInstanceSlots`` are
    exposed by pywin32 as the read/write ``classifier`` and read-only
    ``instanceSlots`` properties. ``addInstanceSlot`` and
    ``isRootInstanceSpecification`` are absent from the registered pywin32
    catalog and raise ``NotImplementedError`` before any COM dispatch.
    """

    # IRPInstanceSpecification method parity checklist:
    # [x] add_instance_slot                  [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] classifier                         [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPClassifier]
    # [x] instance_slots                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_root_instance_specification     [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] populate_slots                     [x] impl  [x] docstring  [x] unit test  [x] integration test

    def add_instance_slot(self, name: str, slot_property: IRPModelElement) -> IRPInstanceSlot:
        """Adds a new instance slot for the specified property of the classifier.

        Args:
            name: The name to use for the new instance slot.
            slot_property: The property of the classifier to create a slot for.

        Returns:
            The instance slot that was created.

        Raises:
            NotImplementedError: ``addInstanceSlot`` is absent from the pywin32
                catalog, so the Java signature is kept without a COM dispatch.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceSpecification::addInstanceSlot(java.lang.String name, com.telelogic.rhapsody.core.IRPModelElement slotProperty)
        """
        raise NotImplementedError("addInstanceSlot is not exposed by the registered pywin32 interface.")

    @property
    def classifier(self) -> IRPClassifier:
        """Returns the classifier of this instance specification.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceSpecification::getClassifier()
        """
        return cast(IRPClassifier, self.wrap(self.get_com_property(self._com, "classifier")))

    @classifier.setter
    def classifier(self, classifier: IRPClassifier) -> None:
        """Sets the classifier of this instance specification.

        Args:
            classifier: The classifier to set.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceSpecification::setClassifier(com.telelogic.rhapsody.core.IRPClassifier classifier)
        """
        self.set_com_property(self._com, "classifier", classifier._com)

    @property
    def instance_slots(self) -> IRPCollection:
        """Returns the instance slots of this instance specification.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceSpecification::getInstanceSlots()
        """
        return IRPCollection(self.get_com_property(self._com, "instanceSlots"))

    def is_root_instance_specification(self) -> int:
        """Checks whether this is a root instance specification.

        Returns:
            1 if this is a root instance specification, 0 otherwise.

        Raises:
            NotImplementedError: ``isRootInstanceSpecification`` is absent from
                the pywin32 catalog, so the Java signature is kept without a COM
                dispatch.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceSpecification::isRootInstanceSpecification()
        """
        raise NotImplementedError("isRootInstanceSpecification is not exposed by the registered pywin32 interface.")

    def populate_slots(self) -> None:
        """Populates the slots of this instance specification.

        Reference:
            com.telelogic.rhapsody.core.IRPInstanceSpecification::populateSlots()
        """
        self.call_com(lambda: self._com.populateSlots())


IRPModelElement.register_wrapper("InstanceSpecification", IRPInstanceSpecification)
