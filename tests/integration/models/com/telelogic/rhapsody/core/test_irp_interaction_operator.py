"""Integration tests for IRPInteractionOperator with live Rhapsody COM API."""

import uuid

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collaboration import IRPCollaboration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_operand import IRPInteractionOperand
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_interaction_operator import IRPInteractionOperator
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


@pytest.mark.integration
class TestIRPInteractionOperatorIntegration:
    """Integration tests for IRPInteractionOperator with real Rhapsody COM API."""

    @staticmethod
    def _unique(prefix: str = "Test") -> str:
        return f"{prefix}_{uuid.uuid4().hex[:8]}"

    def _operator(self, pkg: IRPPackage) -> IRPInteractionOperator:
        diagram = pkg.add_collaboration_diagram(self._unique("OperatorDiagram"))
        collaboration = IRPCollaboration(diagram.get_logical_collaboration()._com)
        operator = collaboration.add_interaction_operator()
        assert isinstance(operator, IRPInteractionOperator)
        return operator

    def test_interaction_operands(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("OperatorOperandsPkg"))
        try:
            operator = self._operator(pkg)
            operand_name = self._unique("Operand")
            operand = operator.add_new_aggr("InteractionOperand", operand_name)
            assert isinstance(operand, IRPInteractionOperand)

            assert operand in list(operator.interaction_operands)
        finally:
            pkg.delete_from_project()

    def test_interaction_type(self, test_project: IRPProject) -> None:
        pkg = test_project.add_package(self._unique("OperatorTypePkg"))
        try:
            operator = self._operator(pkg)

            operator.interaction_type = "loop"

            assert operator.interaction_type == "loop"
        finally:
            pkg.delete_from_project()
