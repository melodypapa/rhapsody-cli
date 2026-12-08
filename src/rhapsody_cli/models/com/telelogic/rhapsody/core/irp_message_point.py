"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPMessagePoint``."""

from __future__ import annotations

from typing import cast

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier_role import IRPClassifierRole
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_occurrence import IRPInteractionOccurrence
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_operator import IRPInteractionOperator
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_message import IRPMessage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPMessagePoint(IRPModelElement):
    """Wraps ``IRPMessagePoint``: a connection point of a message in a sequence diagram.

    A message point belongs to exactly one of a message, an interaction
    occurrence, or an interaction operator. pywin32 exposes those three
    JavaDoc getters as read-only COM properties.
    """

    # IRPMessagePoint method parity checklist:
    # [x] get_classifier_role           [x] impl  [x] docstring  [x] unit test  [ ] integration test  [cast typing IRPModelElement|None→IRPClassifierRole]
    # [x] interaction_occurrence        [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPInteractionOccurrence]
    # [x] interaction_operator          [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPInteractionOperator]
    # [x] message                       [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPMessage]
    # [x] type                          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPMessagePoint methods.

    def get_classifier_role(self) -> IRPClassifierRole:
        """Returns the classifier role associated with this message point.

        Returns:
            The classifier role associated with this message point.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessagePoint::getClassifierRole()
        """
        return cast(IRPClassifierRole, self.wrap(self.call_com(lambda: self._com.getClassifierRole())))

    @property
    def interaction_occurrence(self) -> IRPInteractionOccurrence | None:
        """Returns the interaction occurrence associated with this message point.

        Returns:
            The interaction occurrence, or None when the point belongs to a
            message or interaction operator instead.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessagePoint::getInteractionOccurrence()
        """
        return cast(IRPInteractionOccurrence, self.wrap(self.get_com_property(self._com, "interactionOccurrence")))

    @property
    def interaction_operator(self) -> IRPInteractionOperator | None:
        """Returns the interaction operator associated with this message point.

        Returns:
            The interaction operator, or None when the point belongs to a
            message or interaction occurrence instead.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessagePoint::getInteractionOperator()
        """
        return cast(IRPInteractionOperator, self.wrap(self.get_com_property(self._com, "interactionOperator")))

    @property
    def message(self) -> IRPMessage | None:
        """Returns the message associated with this message point.

        Returns:
            The message, or None when the point belongs to an interaction
            occurrence or interaction operator instead.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessagePoint::getMessage()
        """
        return cast(IRPMessage, self.wrap(self.get_com_property(self._com, "message")))

    @property
    def type(self) -> str:
        """Returns the type of this message point.

        Returns:
            The type of this message point.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPMessagePoint::getType()
        """
        return str(self.get_com_property(self._com, "type"))


IRPModelElement.register_wrapper("MessagePoint", IRPMessagePoint)
