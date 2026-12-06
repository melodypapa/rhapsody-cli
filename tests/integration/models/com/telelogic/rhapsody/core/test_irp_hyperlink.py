"""Integration tests for IRPHyperLink's owned members.

No documented API creates an authentic ``HyperLink`` element: the COM catalog
exposes no hyperlink factory, ``setDescriptionAndHyperlinks`` rejects the
available RTF/collection combinations with ``-2147024809``, and
``setDescriptionHTML`` is a JavaDoc "Not implemented" stub. The deprecated
``getDisplayOption`` deprecated stub is exercised through a generic
``addNewAggr`` creation; the remaining cases are user-approved skips
(2026-11-29) with exact catalog bindings retained and blockers open in
issue #202.
"""

import pytest

from rhapsody_cli.exceptions.core import RhapsodyDeprecatedException
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_hyperlink import IRPHyperLink
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject


@pytest.mark.integration
class TestIRPHyperLinkIntegration:
    @pytest.mark.skip(
        reason=(
            "User-approved 2026-11-29: no live HyperLink fixture. "
            "setDescriptionAndHyperlinks rejects RTF/collection with COM -2147024809; "
            "no COM hyperlink factory exists. See P0 blocker ledger and issue #202."
        )
    )
    def test_url_is_user_approved_skip(self) -> None:
        """Guard against reporting a pass without an authentic HyperLink fixture."""
        pytest.fail("No supported live HyperLink fixture exists; keep this case skipped until one is available.")

    @pytest.mark.skip(
        reason=(
            "User-approved 2026-11-29: no live HyperLink fixture. "
            "setDescriptionAndHyperlinks rejects RTF/collection with COM -2147024809; "
            "no COM hyperlink factory exists. See P0 blocker ledger and issue #202."
        )
    )
    def test_target_is_user_approved_skip(self) -> None:
        """Guard against reporting a pass without an authentic HyperLink fixture."""
        pytest.fail("No supported live HyperLink fixture exists; keep this case skipped until one is available.")

    def test_get_display_option_is_deprecated_stub(self, test_project: IRPProject) -> None:
        """Deprecated Java member raises before any COM dispatch."""
        package = test_project.add_package("HyperLinkGetDisplay")
        try:
            raw = package.add_new_aggr("HyperLink", "LinkSourceGet")
            # Windows-only import: keeps macOS collect-only green (pywin32 never installs off-Windows).
            from win32com.client import CastTo

            link = IRPHyperLink(CastTo(raw._com, "IRPHyperLink"))

            with pytest.raises(RhapsodyDeprecatedException, match="getTextToDisplayType"):
                link.get_display_option()
        finally:
            package.delete_from_project()

    @pytest.mark.skip(
        reason=(
            "User-approved 2026-11-29: no live HyperLink fixture. "
            "setDescriptionAndHyperlinks rejects RTF/collection with COM -2147024809; "
            "no COM hyperlink factory exists. See P0 blocker ledger and issue #202."
        )
    )
    def test_set_display_option_is_user_approved_skip(self) -> None:
        """Guard against reporting a pass without an authentic HyperLink fixture."""
        pytest.fail("No supported live HyperLink fixture exists; keep this case skipped until one is available.")
