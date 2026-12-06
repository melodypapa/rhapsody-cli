"""Tests for rhapsody_cli.models.com.telelogic.rhapsody.core.IRPHyperLink."""

from typing import cast

import pytest

from rhapsody_cli.exceptions.core import RhapsodyDeprecatedException
from rhapsody_cli.models.com.telelogic.rhapsody.core import IRPDependency, IRPHyperLink
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from tests.unit.models.fakes import make_fake_element


def test_hyperlink_is_a_dependency() -> None:
    fake = make_fake_element("HyperLink")
    link = IRPHyperLink(fake)

    assert isinstance(link, IRPDependency)


def test_hyperlink_is_registered_for_meta_class_hyperlink() -> None:
    fake = make_fake_element("HyperLink")

    wrapped = IRPModelElement.wrap(fake)

    assert isinstance(wrapped, IRPHyperLink)


def test_url_property_reads_and_writes_catalogued_com_property() -> None:
    link = IRPHyperLink(make_fake_element("HyperLink", properties={"URL": "https://example.test"}))

    assert link.url == "https://example.test"

    link.url = "https://other.test"

    assert link.url == "https://other.test"


def test_target_property_reads_and_writes_catalogued_com_property() -> None:
    target = make_fake_element("Class", properties={"name": "Target"})
    other = make_fake_element("Class", properties={"name": "Other"})
    link = IRPHyperLink(make_fake_element("HyperLink", properties={"target": target}))

    assert link.target is not None and link.target.name == "Target"

    link.target = cast(IRPModelElement, IRPModelElement.wrap(other))

    assert link.target is not None and link.target.name == "Other"


def test_get_display_option_is_deprecated_stub() -> None:
    fake = make_fake_element("HyperLink", getDisplayOption=None)

    with pytest.raises(RhapsodyDeprecatedException, match="getTextToDisplayType"):
        IRPHyperLink(fake).get_display_option()

    fake.getDisplayOption.assert_not_called()


def test_set_display_option_calls_catalogued_method() -> None:
    fake = make_fake_element("HyperLink")

    IRPHyperLink(fake).set_display_option(1, "label")

    fake.setDisplayOption.assert_called_once_with(1, "label")
