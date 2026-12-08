"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPLink``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit import IRPUnit

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port import IRPPort
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_relation import IRPRelation
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sysml_port import IRPSysMLPort


class IRPLink(IRPUnit):
    """Wraps ``IRPLink``: represents links in Rhapsody models.

    The pywin32 catalog exposes the JavaDoc ``get*`` accessors as COM
    properties (including the capital-prefixed ``From``), so the Python
    surface uses properties throughout. ``from`` is a Python keyword, so its
    property is named ``from_``. The only method-shaped member is the
    ``setInstantiates`` setter for the read-only ``instantiates`` property.
    """

    # IRPLink method parity checklist:
    # [x] end1_multiplicity              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] end1_name                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] end2_multiplicity              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] end2_name                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] from_                          [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPInstance]
    # [x] from_element                   [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPModelElement]
    # [x] from_port                      [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPPort]
    # [x] from_sys_ml_port               [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPSysMLPort]
    # [x] instantiates                   [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPRelation]
    # [x] other                          [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPLink]
    # [x] to                             [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPInstance]
    # [x] to_element                     [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPModelElement]
    # [x] to_port                        [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPPort]
    # [x] to_sys_ml_port                 [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPSysMLPort]
    # [x] set_instantiates               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # [inherited] irp_unit methods (covered by irp_unit checklist)
    # No deprecated IRPLink methods.

    @property
    def end1_multiplicity(self) -> str:
        """Returns the multiplicity of the first end of this link.

        Returns:
            The multiplicity of the first end of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getEnd1Multiplicity()
        """
        return str(self.get_com_property(self._com, "end1Multiplicity"))

    @end1_multiplicity.setter
    def end1_multiplicity(self, end1_multiplicity: str) -> None:
        """Sets the multiplicity of the first end of this link.

        Args:
            end1_multiplicity: The multiplicity of the first end of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::setEnd1Multiplicity(java.lang.String end1Multiplicity)
        """
        self.set_com_property(self._com, "end1Multiplicity", end1_multiplicity)

    @property
    def end1_name(self) -> str:
        """Returns the name of the first end of this link.

        Returns:
            The name of the first end of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getEnd1Name()
        """
        return str(self.get_com_property(self._com, "end1Name"))

    @end1_name.setter
    def end1_name(self, end1_name: str) -> None:
        """Sets the name of the first end of this link.

        Args:
            end1_name: The name of the first end of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::setEnd1Name(java.lang.String end1Name)
        """
        self.set_com_property(self._com, "end1Name", end1_name)

    @property
    def end2_multiplicity(self) -> str:
        """Returns the multiplicity of the second end of this link.

        Returns:
            The multiplicity of the second end of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getEnd2Multiplicity()
        """
        return str(self.get_com_property(self._com, "end2Multiplicity"))

    @end2_multiplicity.setter
    def end2_multiplicity(self, end2_multiplicity: str) -> None:
        """Sets the multiplicity of the second end of this link.

        Args:
            end2_multiplicity: The multiplicity of the second end of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::setEnd2Multiplicity(java.lang.String end2Multiplicity)
        """
        self.set_com_property(self._com, "end2Multiplicity", end2_multiplicity)

    @property
    def end2_name(self) -> str:
        """Returns the name of the second end of this link.

        Returns:
            The name of the second end of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getEnd2Name()
        """
        return str(self.get_com_property(self._com, "end2Name"))

    @end2_name.setter
    def end2_name(self, end2_name: str) -> None:
        """Sets the name of the second end of this link.

        Args:
            end2_name: The name of the second end of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::setEnd2Name(java.lang.String end2Name)
        """
        self.set_com_property(self._com, "end2Name", end2_name)

    @property
    def from_(self) -> IRPInstance:
        """Returns the source instance of this link.

        Returns:
            The source instance of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getFrom()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance

        return cast(IRPInstance, self.wrap(self.get_com_property(self._com, "From")))

    @property
    def from_element(self) -> IRPModelElement:
        """Returns the source model element of this link.

        Returns:
            The source model element of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getFromElement()
        """
        return cast(IRPModelElement, self.wrap(self.get_com_property(self._com, "fromElement")))

    @property
    def from_port(self) -> IRPPort:
        """Returns the source port of this link.

        Returns:
            The source port of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getFromPort()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port import IRPPort

        return cast(IRPPort, self.wrap(self.get_com_property(self._com, "fromPort")))

    @property
    def from_sys_ml_port(self) -> IRPSysMLPort:
        """Returns the source SysML port of this link.

        Returns:
            The source SysML port of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getFromSysMLPort()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sysml_port import IRPSysMLPort

        return cast(IRPSysMLPort, self.wrap(self.get_com_property(self._com, "fromSysMLPort")))

    @property
    def instantiates(self) -> IRPRelation:
        """Returns the relation that this link instantiates.

        Returns:
            The relation that this link instantiates.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getInstantiates()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_relation import IRPRelation

        return cast(IRPRelation, self.wrap(self.get_com_property(self._com, "instantiates")))

    @property
    def other(self) -> IRPLink:
        """Returns the other link in a bidirectional relationship.

        Returns:
            The other link in a bidirectional relationship.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getOther()
        """
        return cast(IRPLink, self.wrap(self.get_com_property(self._com, "other")))

    @property
    def to(self) -> IRPInstance:
        """Returns the target of this link.

        When a link is connected to an object directly or via a port on the
        object, the target is the "to" object. When a link is connected to a
        port on a class, the target is the "to" port.

        Returns:
            The target of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getTo()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_instance import IRPInstance

        return cast(IRPInstance, self.wrap(self.get_com_property(self._com, "to")))

    @property
    def to_element(self) -> IRPModelElement:
        """Returns the target model element of this link.

        Returns:
            The target model element of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getToElement()
        """
        return cast(IRPModelElement, self.wrap(self.get_com_property(self._com, "toElement")))

    @property
    def to_port(self) -> IRPPort:
        """Returns the port through which this link reaches its target object.

        Returns:
            The port through which this link reaches its target object, or
            ``None`` when the link is connected directly or to a port on a
            class.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getToPort()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_port import IRPPort

        return cast(IRPPort, self.wrap(self.get_com_property(self._com, "toPort")))

    @property
    def to_sys_ml_port(self) -> IRPSysMLPort:
        """Returns the target SysML port of this link.

        Returns:
            The target SysML port of this link.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::getToSysMLPort()
        """
        # Exception: module-top import closes a runtime cycle (CODE_GUIDELINES.md).
        from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_sysml_port import IRPSysMLPort

        return cast(IRPSysMLPort, self.wrap(self.get_com_property(self._com, "toSysMLPort")))

    def set_instantiates(self, p_val: IRPRelation) -> None:
        """Sets the relation that this link instantiates.

        Args:
            p_val: The relation that this link should instantiate.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPLink::setInstantiates(com.telelogic.rhapsody.core.IRPRelation pVal)
        """
        self.call_com(lambda: self._com.setInstantiates(p_val._com))


IRPModelElement.register_wrapper("Link", IRPLink)
