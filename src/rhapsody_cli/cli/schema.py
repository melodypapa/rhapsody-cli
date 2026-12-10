"""Offline introspection over the packaged pywin32 authority catalog (Task 4).

Ground truth per AGENTS.md: member existence from JavaDoc (captured in the
authority snapshot), COM method/property shape from the packaged catalog.
No runtime COM probing. The catalog ships as package data
(``rhapsody_cli/data/pywin32_authority.json``) so lookups work from an
installed wheel, not just a source checkout; ``docs/reports/`` keeps the
authoring copy.
"""

import argparse
import json
import pkgutil
from typing import TYPE_CHECKING, Callable, Dict, List, Optional, TypedDict

from rhapsody_cli.exceptions import CliExecutionError

if TYPE_CHECKING:
    from rhapsody_cli.cli.cli import CliEntry


class _SignatureRecord(TypedDict):
    """One COM member's encoded call signature from the authority catalog."""

    codes: List[int]
    count: int
    names: List[str]
    required: int
    types: List[int]


class Pywin32AuthorityDocument(TypedDict):
    """The packaged pywin32 authority document (``data/pywin32_authority.json``)."""

    catalog: Dict[str, Dict[str, str]]
    documented_aliases: Dict[str, Dict[str, str]]
    documented_intentionally_unsupported: Dict[str, List[str]]
    documented_unavailable: Dict[str, List[str]]
    signatures: Dict[str, Dict[str, _SignatureRecord]]


class CommandCatalogEntry(TypedDict):
    """One command's entry in the catalog surfaced by the schema command."""

    name: str
    help: str
    arguments: List[str]


class AuthorityCatalog:
    """Offline lookups over the packaged pywin32 authority catalog."""

    @staticmethod
    def load() -> Pywin32AuthorityDocument:
        """Load the packaged pywin32 authority catalog.

        Returns:
            The full authority document: ``catalog`` (interface -> member ->
            ``method``/``property``), ``documented_unavailable``,
            ``documented_aliases`` and ``signatures``.
        """
        # pkgutil.get_data works on every supported Python (3.8 lacks
        # importlib.resources.files) and resolves package data identically for
        # a source checkout and an installed wheel.
        raw = pkgutil.get_data("rhapsody_cli", "data/pywin32_authority.json")
        if raw is None:
            raise CliExecutionError(
                "The packaged authority catalog is missing (data/pywin32_authority.json)",
                exit_code=1,
                category="internal",
            )
        document: Pywin32AuthorityDocument = json.loads(raw.decode("utf-8"))
        return document

    @staticmethod
    def lookup_member(interface: str, member: str) -> Dict[str, str]:
        """Look up one COM member's existence and kind, fully offline.

        Args:
            interface: Java interface name (e.g. ``IRPApplication``).
            member: COM member name (e.g. ``checkModel``).

        Returns:
            ``{interface, member, kind, source}`` where ``kind`` is ``method``,
            ``property`` or ``unavailable`` (a JavaDoc member the registered
            pywin32 interface does not expose — the wrapper stub raises
            ``NotImplementedError``).

        Raises:
            CliExecutionError: ``category="validation"``, ``exit_code=2`` for an
                unknown interface or member.
        """
        data = AuthorityCatalog.load()
        catalog = data.get("catalog", {})
        if interface not in catalog:
            raise CliExecutionError(
                f"Unknown interface '{interface}'",
                exit_code=2,
                category="validation",
                hint="Run 'schema' with an interface from the catalog, e.g. IRPApplication.checkModel.",
            )
        if member in catalog[interface]:
            return {"interface": interface, "member": member, "kind": catalog[interface][member], "source": "pywin32_authority.json"}
        if member in data.get("documented_unavailable", {}).get(interface, []):
            return {"interface": interface, "member": member, "kind": "unavailable", "source": "pywin32_authority.json"}
        raise CliExecutionError(
            f"Unknown member '{member}' for interface '{interface}'",
            exit_code=2,
            category="validation",
            hint="Check the spelling against the Java API docs for this interface.",
        )


class CommandCatalog:
    """Builds the command catalog from the real root parser."""

    #: Injected by the CLI bootstrap to avoid a circular import back to cli.cli.
    parser_factory: Optional[Callable[[Dict[str, "CliEntry"]], argparse.ArgumentParser]] = None

    @classmethod
    def build(cls, registry: Dict[str, "CliEntry"]) -> List[CommandCatalogEntry]:
        """Build the sorted command catalog from the real root parser.

        Args:
            registry: The command registry from ``cli.cli.build_registry()``.

        Returns:
            Sorted ``{name, help, arguments}`` entries; ``arguments`` lists the
            option strings and positional destinations of each command parser
            (help flags excluded).
        """
        if cls.parser_factory is None:
            raise CliExecutionError("Command catalog requires the CLI bootstrap to be imported first")
        parser = cls.parser_factory(registry)
        subparsers = next(action for action in parser._actions if isinstance(action, argparse._SubParsersAction))
        helps = {action.dest: action.help for action in subparsers._choices_actions}
        catalog: List[CommandCatalogEntry] = []
        for name, sub in sorted(subparsers.choices.items()):
            nested = next((a for a in sub._actions if isinstance(a, argparse._SubParsersAction)), None)
            if nested is not None:
                # Command group: the useful signature is its subcommand list.
                arguments: List[str] = sorted(nested.choices.keys())
            else:
                arguments = []
                for action in sub._actions:
                    if action.dest == "help":
                        continue
                    arguments.extend(action.option_strings or [action.dest])
            catalog.append({"name": name, "help": helps.get(name) or "", "arguments": sorted(arguments)})
        return catalog
