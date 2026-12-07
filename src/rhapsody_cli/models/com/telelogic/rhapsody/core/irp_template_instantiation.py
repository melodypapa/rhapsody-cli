"""Wrapper for ``com.telelogic.rhapsody.core.IRPTemplateInstantiation``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPTemplateInstantiation(IRPModelElement):
    """Wraps ``IRPTemplateInstantiation``: an instantiation of a template class."""

    # IRPTemplateInstantiation member parity checklist:
    # [x] template_instantiation_parameters  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element members (covered by irp_model_element checklist)
    # No deprecated IRPTemplateInstantiation members.

    @property
    def template_instantiation_parameters(self) -> IRPCollection:
        """Returns the template instantiation parameters of this template instantiation.

        Returns:
            An ``IRPCollection`` of the template instantiation parameters.

        Raises:
            RhapsodyRuntimeException: If the property cannot be retrieved.

        Reference:
            com.telelogic.rhapsody.core.IRPTemplateInstantiation::getTemplateInstantiationParameters()
        """
        return IRPCollection(self.get_com_property(self._com, "templateInstantiationParameters"))


IRPModelElement.register_wrapper("TemplateInstantiation", IRPTemplateInstantiation)
