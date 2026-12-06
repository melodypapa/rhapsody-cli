"""Unit tests for optional Java API bridge loading."""

import sys

import pytest

from tests.java_api_bridge import _jpype_module


def test_jpype_module_reports_missing_optional_dependency(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "jpype", None)

    with pytest.raises(RuntimeError, match="requires the optional JPype1 dependency"):
        _jpype_module()
