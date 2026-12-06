"""YAML schema constants for Rhapsody model exchange.

SWR_XCH_005: YAML Schema (version 3)

Version history:
  1 — original 14 metaclasses.
  2 — adds Actor, UseCase, Statechart, Requirement and Constraint.
  3 — adds Tag, HyperLink, TableView and diagram element specs.

The importer accepts every version in ``[MIN_SCHEMA_VERSION, SCHEMA_VERSION]``:
existing v1 files stay importable, while an older CLI refuses a v2 file
instead of silently dropping the new element types.
"""

# Current schema format version emitted by the exporter.
SCHEMA_VERSION: int = 3

# Oldest format version the importer still accepts (v1 files contain no new types).
MIN_SCHEMA_VERSION: int = 1

# Top-level YAML keys (kept as constants so importer/exporter stay in sync).
VERSION_KEY: str = "version"
PROJECT_KEY: str = "project"
RHAPSODY_MODEL_KEY: str = "rhapsody-model"
