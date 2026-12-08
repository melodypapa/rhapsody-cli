"""Pure helpers shared by CLI actions (no COM, no session; file I/O only).

These consolidate the per-file ``_load_json_data``/``_write_to_file`` copies.
They preserve the exact error-message contracts of the implementations they
replaced — actions may assert on those messages.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import cast

from rhapsody_cli.exceptions import CliExecutionError


class ActionSupport:
    """Pure helpers shared by CLI actions (no COM, no session; file I/O only)."""

    @staticmethod
    def load_json_data(attributes_input: str) -> object:
        """Load JSON data from an inline string or an external file.

        Resolution order (identical to the per-file implementations this
        consolidates): a string starting with ``{`` or ``[`` is parsed inline;
        anything else is treated as a file path.

        Args:
            attributes_input: Inline JSON text, or a path to a JSON file.

        Returns:
            The parsed JSON value (object or list, per caller's contract).

        Raises:
            CliExecutionError: "Invalid JSON: ..." for bad inline text,
                "File not found: ..." for a missing path, "Invalid JSON in
                file: ..." for unreadable file contents, "Failed to read
                file: ..." for OS-level read errors.
        """
        if attributes_input.startswith("{") or attributes_input.startswith("["):
            try:
                return json.loads(attributes_input)
            except json.JSONDecodeError as e:
                raise CliExecutionError(f"Invalid JSON: {e}") from e

        if not Path(attributes_input).exists():
            raise CliExecutionError(f"File not found: {attributes_input}")

        try:
            with open(attributes_input, encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise CliExecutionError(f"Invalid JSON in file: {e}") from e
        except OSError as e:
            raise CliExecutionError(f"Failed to read file: {e}") from e

    @staticmethod
    def load_json_mapping(attributes_input: str) -> "dict[str, object]":
        """Load a JSON object (mapping) via :func:`load_json_data` and cast it.

        Args:
            attributes_input: Inline JSON object text, or a path to a JSON file
                containing an object.

        Returns:
            The parsed JSON mapping.
        """
        return cast("dict[str, object]", ActionSupport.load_json_data(attributes_input))

    @staticmethod
    def write_text_file(file_path: str, content: str) -> None:
        """Write text content to a file (UTF-8).

        Args:
            file_path: Destination file path.
            content: Text content to write.

        Raises:
            CliExecutionError: "Failed to write file '<path>': ..." on OS errors.
        """
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
        except OSError as e:
            raise CliExecutionError(f"Failed to write file '{file_path}': {e}") from e

    @staticmethod
    def apply_stereotypes(element: object, attrs: "dict[str, object]", meta_class: str) -> None:
        """Apply the 'stereotypes' list via element.add_stereotype(name, meta_class).

        Exact semantics of the per-domain copies this consolidates (package and
        class create/update); the meta-class argument is domain-specific.

        Args:
            element: The model element receiving the stereotypes.
            attrs: Attribute mapping possibly containing a 'stereotypes' list.
            meta_class: The meta-class name passed to add_stereotype (e.g. "Package").
        """
        stereotypes = attrs.get("stereotypes")
        if stereotypes is not None:
            for stereotype in cast("list[str]", stereotypes):
                element.add_stereotype(stereotype, meta_class)  # type: ignore[attr-defined]

    @staticmethod
    def apply_tags(element: object, attrs: "dict[str, object]") -> None:
        """Apply the 'tags' mapping via element.set_property_value(key, value).

        Exact semantics of the per-domain copies this consolidates (package and
        class create/update): tags are implemented as custom property values.

        Args:
            element: The model element receiving the tags.
            attrs: Attribute mapping possibly containing a 'tags' mapping.
        """
        tags = attrs.get("tags")
        if tags is not None:
            for key, val in cast("dict[str, str]", tags).items():
                element.set_property_value(key, val)  # type: ignore[attr-defined]

    @staticmethod
    def confirm_or_dry_run(args: argparse.Namespace, description: str) -> str:
        """Gate a destructive command behind --dry-run / --yes / interactive confirm.

        Priority (agent-UX Task 10):
        1. ``args.dry_run`` truthy → print the plan and return ``"dry"``; the
           caller must then return without performing the action.
        2. ``args.yes`` truthy → return ``"confirmed"`` without prompting.
        3. Interactive TTY (``sys.stdin.isatty()``) → prompt ``Proceed? [y/N]``;
           anything other than y/yes aborts with a validation error.
        4. Non-interactive (piped/agent) → refuse with a ``--yes`` hint; an
           agent must never be left hanging on a prompt it cannot answer.

        Args:
            args: Parsed argparse namespace with ``dry_run`` and ``yes`` flags.
            description: Human-readable plan line (what will happen).

        Returns:
            ``"dry"`` when it was a dry run; ``"confirmed"`` when the caller
            should proceed.

        Raises:
            CliExecutionError: ``category="validation"``, ``exit_code=2`` when
                the user aborts or a non-interactive session omits ``--yes``.
        """
        if args.dry_run:
            print(f"DRY RUN: would {description}")
            return "dry"
        if args.yes:
            return "confirmed"
        if sys.stdin.isatty():
            answer = input(f"Proceed to {description}? [y/N] ").strip().lower()
            if answer in ("y", "yes"):
                return "confirmed"
            raise CliExecutionError("Aborted by user", exit_code=2, category="validation")
        raise CliExecutionError(
            f"Refusing to {description} without confirmation",
            exit_code=2,
            category="validation",
            hint="Non-interactive session: re-run with --yes to proceed (or --dry-run to preview).",
        )
