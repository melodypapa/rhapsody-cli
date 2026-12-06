"""Extension-driven exchange document helpers.

Thin wrappers around :class:`RhapsodyYaml`, which now handles both YAML and
JSON. ``.json`` paths select JSON; every other extension keeps YAML behaviour.
"""

from typing import Dict, Optional

from rhapsody_cli.exchange.yaml_utils import RhapsodyYaml, format_for_path

__all__ = ["format_for_path", "parse_document", "read_document", "serialize_document", "write_document"]


def parse_document(text: str, document_format: str, source: str = "<document>") -> Dict[str, object]:
    """Parse an exchange document from text in the requested format."""
    return RhapsodyYaml().loads(text, source, document_format)


def serialize_document(data: Dict[str, object], document_format: str) -> str:
    """Serialize an exchange document to text in the requested format."""
    return RhapsodyYaml().dumps(data, document_format)


def read_document(path: str, document_format: Optional[str] = None) -> Dict[str, object]:
    """Read an exchange document, inferring the format from the extension."""
    return RhapsodyYaml().read(path, document_format)


def write_document(path: str, data: Dict[str, object], document_format: Optional[str] = None) -> None:
    """Write an exchange document, inferring the format from the extension."""
    RhapsodyYaml().write(path, data, document_format)
