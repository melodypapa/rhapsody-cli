"""YAML import/export for Rhapsody models.

Public API:
    - RhapsodyImporter: YAML dict -> Rhapsody model
    - RhapsodyExporter: Rhapsody model -> YAML dict
    - RhapsodyYaml: file I/O wrapper around PyYAML and JSON (format by extension)
    - ExchangeSchema: schema version, document keys and type helpers
"""

from rhapsody_cli.exchange.schema import ExchangeSchema

__all__ = [
    "ExchangeSchema",
]

# RhapsodyImporter, RhapsodyExporter, RhapsodyYaml are imported lazily by actions
# to avoid importing pywin32 at module load on non-Windows dev machines.
