"""Wraps ``com.telelogic.rhapsody.core.IRPAnnotation``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit import IRPUnit


class IRPAnnotation(IRPUnit):
    """Base interface for free-text annotation elements.

    Requirements and notes are annotations that can be anchored to other model
    elements.
    """

    # IRPAnnotation method parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPAnnotation"  (original: generic/foreign dispatch)
    # [x] add_anchor                         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] anchored_by_me                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] body                               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] specification                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] specification_rtf                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_specification_rtf               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] remove_anchor                      [x] impl  [x] docstring  [x] unit test  [x] integration test

    # addNewAggr returns an IRPModelElement-typed dispatch; the base constructor
    # casts it to this interface so annotation-owned members are available.
    _PYWIN_INTERFACE = "IRPAnnotation"

    def add_anchor(self, target: IRPModelElement) -> None:
        """Adds an anchor from the annotation to the specified model element.

        Args:
            target: The model element to anchor this annotation to.

        Reference:
            com.telelogic.rhapsody.core.IRPAnnotation::addAnchor(
            com.telelogic.rhapsody.core.IRPModelElement target)
        """
        self.call_com(lambda: self._com.addAnchor(target._com))

    @property
    def anchored_by_me(self) -> IRPCollection:
        """Returns the model elements that are anchored to the annotation.

        Returns:
            A collection of the anchored model elements.

        Reference:
            com.telelogic.rhapsody.core.IRPAnnotation::getAnchoredByMe()
        """
        return IRPCollection(self.get_com_property(self._com, "anchoredByMe"))

    @property
    def body(self) -> str:
        """Returns the text of the specification for the annotation.

        Returns:
            The annotation's body text.

        Reference:
            com.telelogic.rhapsody.core.IRPAnnotation::getBody()
        """
        return str(self.get_com_property(self._com, "body"))

    @body.setter
    def body(self, body: str) -> None:
        """Sets the text of the specification for the annotation.

        Args:
            body: The body text to set for the annotation.

        Reference:
            com.telelogic.rhapsody.core.IRPAnnotation::setBody(java.lang.String body)
        """
        self.set_com_property(self._com, "body", body)

    @property
    def specification(self) -> str:
        """Returns the specification text for the annotation.

        Returns:
            The annotation's specification text.

        Reference:
            com.telelogic.rhapsody.core.IRPAnnotation::getSpecification()
        """
        return str(self.get_com_property(self._com, "specification"))

    @specification.setter
    def specification(self, specification: str) -> None:
        """Sets the specification text for the annotation.

        Args:
            specification: The specification text to set for the annotation.

        Reference:
            com.telelogic.rhapsody.core.IRPAnnotation::setSpecification(
            java.lang.String specification)
        """
        self.set_com_property(self._com, "specification", specification)

    @property
    def specification_rtf(self) -> str:
        """Returns the specification of the annotation in RTF format.

        Returns:
            The RTF-formatted specification string.

        Reference:
            com.telelogic.rhapsody.core.IRPAnnotation::getSpecificationRTF()
        """
        return str(self.get_com_property(self._com, "specificationRTF"))

    @specification_rtf.setter
    def specification_rtf(self, specification_rtf: str) -> None:
        """Sets the RTF string to use for the specification of the annotation.

        Args:
            specification_rtf: The RTF-formatted specification string.

        Reference:
            com.telelogic.rhapsody.core.IRPAnnotation::setSpecificationRTF(
            java.lang.String specificationRTF)
        """
        self.set_com_property(self._com, "specificationRTF", specification_rtf)

    def is_specification_rtf(self) -> bool:
        """Checks whether the specification is in RTF format.

        Returns:
            ``True`` if the specification is RTF-formatted, ``False`` otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPAnnotation::isSpecificationRTF()
        """
        return bool(self.call_com(lambda: self._com.isSpecificationRTF()))

    def remove_anchor(self, target: IRPModelElement) -> None:
        """Removes the anchor to the specified model element.

        Args:
            target: The model element to remove the anchor from.

        Reference:
            com.telelogic.rhapsody.core.IRPAnnotation::removeAnchor(
            com.telelogic.rhapsody.core.IRPModelElement target)
        """
        self.call_com(lambda: self._com.removeAnchor(target._com))


IRPModelElement.register_wrapper("Annotation", IRPAnnotation)
