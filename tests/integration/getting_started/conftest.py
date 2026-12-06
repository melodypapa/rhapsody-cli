"""Getting-started demo integration tests share the session Rhapsody app."""

from typing import Optional

import pytest

from rhapsody_cli import RhapsodyApplication


@pytest.fixture(scope="module")
def demo_app(rhapsody_app: Optional[RhapsodyApplication]) -> RhapsodyApplication:
    """Return the session app; integration setup skips if Rhapsody is absent."""
    assert rhapsody_app is not None
    return rhapsody_app
