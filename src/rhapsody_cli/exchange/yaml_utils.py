"""Exchange document I/O helper.

The historical YAML behaviour is preserved, and ``.json`` paths are read and
written as JSON. The format is inferred from the file extension unless a
caller passes an explicit ``document_format`` (needed for stdin/stdout, which
have no extension).

SWR_XCH_005: YAML Schema (version 2) — file I/O layer
"""

import json
import os
from pathlib import Path
from typing import Dict, Optional, cast

import yaml

from rhapsody_cli.exceptions import CliExecutionError

JSON_SUFFIX = ".json"


def format_for_path(path: str) -> str:
    """Return ``json`` for a .json path, otherwise ``yaml``.

    Grandfathered module-level helper (still imported by ``document.py``);
    new format helpers belong on :class:`RhapsodyYaml`.
    """
    return "json" if Path(path).suffix.lower() == JSON_SUFFIX else "yaml"


class RhapsodyYaml:
    """Read/write exchange documents. Translates parse errors to CliExecutionError.

    Stateless: instances are cheap to create. Wraps PyYAML's safe_load /
    safe_dump and ``json`` so callers never see raw parser errors or OSError.
    """

    @staticmethod
    def normalize_format(value: Optional[str]) -> Optional[str]:
        """Return ``value`` when it names a supported document format, else ``None``.

        ``None`` means "infer": file I/O infers from the path extension and
        stdout defaults to YAML. Every I/O method runs its ``document_format``
        argument through this, so callers may pass the raw ``--file-format``
        value straight through.
        """
        return value if value in ("yaml", "json") else None

    def read(self, path: str, document_format: Optional[str] = None) -> Dict[str, object]:
        """Read and parse a document, inferring the format from the extension.

        Args:
            path: Path to the exchange document.
            document_format: Raw ``--file-format`` value; unrecognizable values
                are treated as "infer".

        Returns:
            Parsed mapping.

        Raises:
            CliExecutionError: If the file is missing, invalid, or not a mapping.
        """
        fmt = self.normalize_format(document_format) or format_for_path(path)
        try:
            text = Path(path).read_text(encoding="utf-8")
        except FileNotFoundError as e:
            raise CliExecutionError(f"Input file not found: {path}") from e
        except OSError as e:
            raise CliExecutionError(f"Failed to read {path}: {e}") from e
        return self.loads(text, path, fmt)

    def loads(self, text: str, source: str = "<stdin>", document_format: Optional[str] = "yaml") -> Dict[str, object]:
        """Parse document text.

        Args:
            text: Document text.
            source: Label used in error messages.
            document_format: ``yaml`` (default) or ``json``; unrecognizable
                values fall back to YAML.
        """
        if self.normalize_format(document_format) == "json":
            try:
                data = json.loads(text)
            except json.JSONDecodeError as e:
                raise CliExecutionError(f"Invalid JSON in {source}: {e}") from e
            if not isinstance(data, dict):
                raise CliExecutionError(f"Expected JSON mapping at top level of {source}, got {type(data).__name__}")
            return cast(Dict[str, object], data)
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError as e:
            raise CliExecutionError(f"Invalid YAML in {source}: {e}") from e
        if not isinstance(data, dict):
            raise CliExecutionError(f"Expected YAML mapping at top level of {source}, got {type(data).__name__}")
        return cast(Dict[str, object], data)

    def dumps(self, data: Dict[str, object], document_format: Optional[str] = "yaml") -> str:
        """Serialize a mapping to document text.

        ``document_format`` is the raw ``--file-format`` value; unrecognizable
        values fall back to YAML.
        """
        if self.normalize_format(document_format) == "json":
            return json.dumps(data, indent=2, ensure_ascii=False)
        try:
            return str(yaml.safe_dump(data, sort_keys=False, default_flow_style=False, allow_unicode=True))
        except yaml.YAMLError as e:
            raise CliExecutionError(f"Failed to serialize YAML: {e}") from e

    def write(self, path: str, data: Dict[str, object], document_format: Optional[str] = None) -> None:
        """Write a document atomically, inferring format from the extension.

        Args:
            path: Output file path.
            data: Mapping to serialize.
            document_format: Raw ``--file-format`` value; unrecognizable values
                are treated as "infer".
        """
        fmt = self.normalize_format(document_format) or format_for_path(path)
        text = self.dumps(data, fmt)
        temp = Path(path).with_name(Path(path).name + ".tmp")
        try:
            with open(temp, "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(temp, path)
        except OSError as e:
            try:
                os.unlink(temp)
            except OSError:
                pass
            raise CliExecutionError(f"Failed to write {path}: {e}") from e
