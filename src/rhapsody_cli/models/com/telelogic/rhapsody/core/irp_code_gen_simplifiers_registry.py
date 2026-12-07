"""IRPCodeGenSimplifiersRegistry wrapper (canonical Java-interface module)."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_base_external_code_generator_tool import IRPBaseExternalCodeGeneratorTool


class IRPCodeGenSimplifiersRegistry(IRPBaseExternalCodeGeneratorTool):
    """Wraps ``IRPCodeGenSimplifiersRegistry``."""

    # IRPCodeGenSimplifiersRegistry method parity checklist:
    # [x] get_interface_name             [x] impl (inherited from rp_model_element)
    # [x] notify_simplification_done     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_base_external_code_generator_tool methods (covered by rp_base_external_code_generator_tool checklist)
    # No deprecated IRPCodeGenSimplifiersRegistry methods.

    @property
    def interface_name(self) -> str:
        """Returns the interface name of this registry.

        Reference:
            com.telelogic.rhapsody.core.IRPCodeGenSimplifiersRegistry::getInterfaceName()
        """
        return str(self.get_com_property(self._com, "interfaceName"))

    def notify_simplification_done(self) -> None:
        """Notifies that simplification is done.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPCodeGenSimplifiersRegistry::notifySimplificationDone()
        """
        self.call_com(lambda: self._com.notifySimplificationDone())
