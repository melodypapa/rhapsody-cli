"""Task 10: --dry-run / --yes on destructive commands via the shared helper.

`ActionSupport.confirm_or_dry_run(args, description, *, dry_run attr, yes attr)`:
- --dry-run → print the plan, return "dry"
- --yes → proceed, return "confirmed"
- neither, interactive TTY → prompt "Proceed? [y/N]" (stdin patched)
- neither, non-interactive (stdin not a tty) → refuse with
  CliExecutionError(category=validation, exit_code=2, hint 're-run with --yes')
"""

from unittest.mock import MagicMock, patch

import pytest

from rhapsody_cli.actions.support import ActionSupport
from rhapsody_cli.exceptions import CliExecutionError


def _args(dry_run: bool = False, yes: bool = False) -> MagicMock:
    return MagicMock(dry_run=dry_run, yes=yes)


class TestConfirmOrDryRun:
    def test_dry_run_prints_plan_and_returns_dry(self, capsys: pytest.CaptureFixture) -> None:
        result = ActionSupport.confirm_or_dry_run(_args(dry_run=True), "delete Package 'X'")
        assert result == "dry"
        out = capsys.readouterr().out
        assert "delete Package 'X'" in out

    def test_yes_proceeds_without_prompt(self) -> None:
        args = _args(yes=True)
        with patch("builtins.input") as mock_input:
            result = ActionSupport.confirm_or_dry_run(args, "delete Package 'X'")
        mock_input.assert_not_called()
        assert result == "confirmed"

    def test_interactive_prompt_yes(self) -> None:
        args = _args()
        with patch("sys.stdin") as mock_stdin:
            mock_stdin.isatty.return_value = True
            with patch("builtins.input", return_value="y"):
                result = ActionSupport.confirm_or_dry_run(args, "delete Package 'X'")
        assert result == "confirmed"

    def test_interactive_prompt_default_no_aborts(self) -> None:
        args = _args()
        with patch("sys.stdin") as mock_stdin:
            mock_stdin.isatty.return_value = True
            with patch("builtins.input", return_value="n"):
                with pytest.raises(CliExecutionError) as exc_info:
                    ActionSupport.confirm_or_dry_run(args, "delete Package 'X'")
        assert exc_info.value.exit_code == 2
        assert exc_info.value.category == "validation"

    def test_non_interactive_refuses_with_yes_hint(self) -> None:
        args = _args()
        with patch("sys.stdin") as mock_stdin:
            mock_stdin.isatty.return_value = False
            with patch("builtins.input") as mock_input:
                with pytest.raises(CliExecutionError) as exc_info:
                    ActionSupport.confirm_or_dry_run(args, "delete Package 'X'")
        mock_input.assert_not_called()
        assert exc_info.value.exit_code == 2
        assert exc_info.value.category == "validation"
        assert "--yes" in exc_info.value.hint
