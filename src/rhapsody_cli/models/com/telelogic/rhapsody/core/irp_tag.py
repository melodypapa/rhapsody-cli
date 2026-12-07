"""Wrapper for ``com.telelogic.rhapsody.core.IRPTag``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_profile import IRPProfile
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_variable import IRPVariable

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection


class IRPTag(IRPVariable):
    """Wraps ``IRPTag``: a tag defined locally or inherited from a profile."""

    # addNewAggr("Tag", ...) returns an IRPModelElement-typed dispatch; cast it
    # to the real interface before reading the tag's COM properties.
    _PYWIN_INTERFACE = "IRPTag"

    # IRPTag member parity checklist:
    # [cast] _PYWIN_INTERFACE = "IRPTag"  (original: generic/foreign dispatch)
    # [x] base                  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPTag]
    # [x] from_profile          [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPProfile]
    # [x] multiplicity          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_tag_context_value [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] tag_meta_class        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] value                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_variable / irp_unit / irp_model_element members (covered by their own checklists)
    # No deprecated IRPTag members.

    @property
    def base(self) -> IRPTag:
        """Returns the base tag on which this local copy of the tag is based.

        Relevant for tags that belong to stereotypes or profiles, not for tags
        added locally to a specific model element.

        Returns:
            The base ``IRPTag``.

        Reference:
            com.telelogic.rhapsody.core.IRPTag::getBase()
        """
        return cast(IRPTag, self.wrap(self.get_com_property(self._com, "base")))

    @property
    def from_profile(self) -> IRPProfile:
        """Returns the profile in which this tag was defined, for profile-defined tags.

        Returns:
            The originating ``IRPProfile``.

        Reference:
            com.telelogic.rhapsody.core.IRPTag::getFromProfile()
        """
        return cast(IRPProfile, self.wrap(self.get_com_property(self._com, "fromProfile")))

    @property
    def multiplicity(self) -> str:
        """Returns the multiplicity specified for the tag.

        Returns:
            The multiplicity string (e.g. ``"1"`` or ``"0..*"``).

        Reference:
            com.telelogic.rhapsody.core.IRPTag::getMultiplicity()
        """
        return str(self.get_com_property(self._com, "multiplicity"))

    @multiplicity.setter
    def multiplicity(self, multiplicity: str) -> None:
        """Specifies the multiplicity for the tag.

        Args:
            multiplicity: ``"1"``, ``"14"``, ``"0,1"``, ``"*"`` or ``"1..*"``.

        Reference:
            com.telelogic.rhapsody.core.IRPTag::setMultiplicity(java.lang.String multiplicity)
        """
        self.set_com_property(self._com, "multiplicity", multiplicity)

    def set_tag_context_value(self, elements: IRPCollection, multiplicities: IRPCollection) -> None:  # type: ignore[override]
        """Sets the tag value to a specific instance of another model element.

        This is the two-collection ``IRPTag`` form; ``IRPModelElement`` declares
        a separate three-argument form that takes the tag as its first argument.

        Args:
            elements: Model elements forming the full path to the target element.
            multiplicities: Indices for each element in ``elements``, as strings.

        Reference:
            com.telelogic.rhapsody.core.IRPTag::setTagContextValue(IRPCollection elements, IRPCollection multiplicities)
        """
        self.call_com(lambda: self._com.setTagContextValue(elements._com, multiplicities._com))

    @property
    def tag_meta_class(self) -> str:
        """Returns the meta class to which this tag is applicable (profile tags only).

        Returns:
            The meta class name.

        Reference:
            com.telelogic.rhapsody.core.IRPTag::getTagMetaClass()
        """
        return str(self.get_com_property(self._com, "tagMetaClass"))

    @tag_meta_class.setter
    def tag_meta_class(self, tag_meta_class: str) -> None:
        """Specifies the meta class to which the tag should be applicable.

        Args:
            tag_meta_class: The meta class name, e.g. ``"Class"``.

        Reference:
            com.telelogic.rhapsody.core.IRPTag::setTagMetaClass(java.lang.String tagMetaClass)
        """
        self.set_com_property(self._com, "tagMetaClass", tag_meta_class)

    @property
    def value(self) -> str:
        """Returns the value of the tag.

        Returns:
            The tag value as a string.

        Reference:
            com.telelogic.rhapsody.core.IRPTag::getValue()
        """
        return str(self.get_com_property(self._com, "value"))

    @value.setter
    def value(self, value: str) -> None:
        """Sets the value of the tag.

        Args:
            value: The value to set.

        Reference:
            com.telelogic.rhapsody.core.IRPTag::setValue(java.lang.String value)
        """
        self.set_com_property(self._com, "value", value)


IRPModelElement.register_wrapper("Tag", IRPTag)
