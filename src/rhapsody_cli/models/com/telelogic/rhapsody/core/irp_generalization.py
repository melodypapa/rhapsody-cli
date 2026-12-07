"""Wraps ``com.telelogic.rhapsody.core.IRPGeneralization``."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPGeneralization(IRPModelElement):
    """Wraps ``IRPGeneralization``: a generalization (inheritance) relationship."""

    # addNewAggr returns a generic IRPModelElement dispatch; cast so the
    # type-specific COM properties below are actually available.
    _PYWIN_INTERFACE = "IRPGeneralization"

    # IRPGeneralization member parity checklist (COM property-shaped):
    # [cast] _PYWIN_INTERFACE = "IRPGeneralization"  (original: generic/foreign dispatch)
    # [x] base_class        [x] impl (property)  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPClassifier]
    # [x] derived_class     [x] impl (property)  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPClassifier]
    # [x] extension_point   [x] impl (property)  [x] docstring  [x] unit test  [x] integration test
    # [x] is_virtual        [x] impl (property)  [x] docstring  [x] unit test  [x] integration test
    # [x] visibility        [x] impl (property)  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklists)
    # No deprecated IRPGeneralization methods.

    @property
    def base_class(self) -> IRPClassifier:
        """The base class (parent) of the generalization.

        Reference:
            com.telelogic.rhapsody.core.IRPGeneralization::getBaseClass()
        """
        return cast(IRPClassifier, self.wrap(self.get_com_property(self._com, "baseClass")))

    @base_class.setter
    def base_class(self, base_class: IRPClassifier) -> None:
        """Sets the base class (parent) of the generalization.

        Reference:
            com.telelogic.rhapsody.core.IRPGeneralization::setBaseClass(com.telelogic.rhapsody.core.IRPClassifier baseClass)
        """
        self.set_com_property(self._com, "baseClass", base_class._com)

    @property
    def derived_class(self) -> IRPClassifier:
        """The derived class (child) of the generalization.

        Reference:
            com.telelogic.rhapsody.core.IRPGeneralization::getDerivedClass()
        """
        return cast(IRPClassifier, self.wrap(self.get_com_property(self._com, "derivedClass")))

    @derived_class.setter
    def derived_class(self, derived_class: IRPClassifier) -> None:
        """Sets the derived class (child) of the generalization.

        Reference:
            com.telelogic.rhapsody.core.IRPGeneralization::setDerivedClass(com.telelogic.rhapsody.core.IRPClassifier derivedClass)
        """
        self.set_com_property(self._com, "derivedClass", derived_class._com)

    @property
    def extension_point(self) -> str:
        """The extension point name for this generalization.

        JavaDoc declares the extension point as a ``java.lang.String``, and the
        registered pywin32 ``extensionPoint`` property returns the same string
        (empty on a fresh generalization).

        Reference:
            com.telelogic.rhapsody.core.IRPGeneralization::getExtensionPoint()
        """
        return str(self.get_com_property(self._com, "extensionPoint"))

    @extension_point.setter
    def extension_point(self, extension_point: str) -> None:
        """Sets the extension point name for this generalization.

        Note: the exact catalog setter is retained, but Rhapsody 10.03 rejects
        string writes with COM error ``-2147221494`` (live blocker).

        Reference:
            com.telelogic.rhapsody.core.IRPGeneralization::setExtensionPoint(java.lang.String extensionPoint)
        """
        self.set_com_property(self._com, "extensionPoint", extension_point)

    @property
    def is_virtual(self) -> int:
        """``1`` if the generalization is virtual, ``0`` otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPGeneralization::getIsVirtual()
        """
        return int(self.get_com_property(self._com, "isVirtual"))

    @is_virtual.setter
    def is_virtual(self, is_virtual: int) -> None:
        """Set to ``1`` to mark the generalization as virtual, ``0`` otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPGeneralization::setIsVirtual(int isVirtual)
        """
        self.set_com_property(self._com, "isVirtual", is_virtual)

    @property
    def visibility(self) -> str:
        """The visibility of the generalization (e.g. ``"public"``).

        Reference:
            com.telelogic.rhapsody.core.IRPGeneralization::getVisibility()
        """
        return str(self.get_com_property(self._com, "visibility"))

    @visibility.setter
    def visibility(self, visibility: str) -> None:
        """Sets the visibility of the generalization.

        Reference:
            com.telelogic.rhapsody.core.IRPGeneralization::setVisibility(java.lang.String visibility)
        """
        self.set_com_property(self._com, "visibility", visibility)


IRPModelElement.register_wrapper("Generalization", IRPGeneralization)
