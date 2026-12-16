"""Abstract base class for CLI actions (subcommands)."""

import argparse
import json
import logging
from typing import Dict, List, NoReturn, Optional, cast

from rhapsody_cli.actions.support import ActionSupport
from rhapsody_cli.application import RhapsodyApplication
from rhapsody_cli.cli.formatters import OutputFormatter
from rhapsody_cli.cli.path_resolver import PathResolver, PathResolverError
from rhapsody_cli.exceptions import CliExecutionError, RhapsodyConnectionError
from rhapsody_cli.exchange.draw_plan import DrawPlanDocument
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from rhapsody_cli.session import SessionManager


class AbstractAction:
    """Base class for a single subcommand action.

    Each action owns:
      - command_id: The subcommand identifier (e.g., "add", "open", "import")
      - logger: Instance-specific logger for this action
      - its own argument registration (init_arguments)
      - its own execution logic (execute)

    Instance Attributes:
      command_id (str): Subcommand identifier used for CLI dispatch (e.g., "add" for "element add")
      logger (logging.Logger): Shared logger declared on this class
    """

    logger: logging.Logger = logging.getLogger(__name__)

    def __init__(self, command_id: str = "") -> None:
        """Initialize the action with a command identifier.

        Args:
            command_id: The subcommand identifier (e.g., "add", "open", "import")
        """
        self.command_id = command_id
        self.output_format: str = "table"

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register this action's subparser and arguments.

        Args:
            sub_parser: The subparsers object returned by
                ArgumentParser.add_subparsers(), used to add this action's
                own subparser via sub_parser.add_parser(...).
        """
        raise NotImplementedError("Subclasses must implement the init_arguments method.")

    def execute(self, args: argparse.Namespace) -> None:
        """Execute the action using the parsed arguments.

        Args:
            args: The parsed argparse.Namespace for the command group.
        """
        raise NotImplementedError("Subclasses must implement the execute method.")

    def emit_result(self, message: str, payload: "Optional[Dict[str, object]]" = None) -> None:
        """Report a command result in the active output format.

        The table form keeps the historical logger.info line; json/csv forms
        emit a structured payload on stdout so it stays safe for piping.
        """
        if self.output_format == "table":
            self.logger.info(message)
            return
        data: Dict[str, object] = payload if payload is not None else {"message": message}
        print(self._render_output(data, ["Field", "Value"], [[key, str(value)] for key, value in data.items()]))

    def _print_formatted_output(self, data: object, headers: List[str], table_rows: List[List[str]], *, force_table: bool = False) -> None:
        """Format `data` per this action's output_format and print to stdout.

        Result data goes to stdout (not the logger) so it stays safe for
        piping/redirection (e.g. `> out.json`).

        Args:
            data: Payload to emit when the output format is JSON.
            headers: Column headers for the table form.
            table_rows: Rows (each a list of cells) for the table form.
            force_table: When True, always render the table form even if
                output_format is JSON. Use this to preserve an existing
                table-only contract while sharing the helper.
        """
        # NOTE: Result data to stdout (not logger) so it stays safe for piping/redirection.
        print(self._render_output(data, headers, table_rows, force_table=force_table))

    def _render_output(self, data: object, headers: List[str], table_rows: List[List[str]], *, force_table: bool = False) -> str:
        """Format `data` per this action's output_format and return the string.

        Args:
            data: Payload to emit when the output format is JSON.
            headers: Column headers for the table/csv forms.
            table_rows: Rows (each a list of cells) for the table/csv forms.
            force_table: When True, always render the table form even if
                output_format is JSON. Use this to preserve an existing
                table-only contract while sharing the helper.

        Returns:
            The formatted output string (not printed).
        """
        if self.output_format == "json" and not force_table:
            return OutputFormatter.json_format(data)
        if self.output_format == "plain":
            return OutputFormatter.plain_format(data)
        if self.output_format == "csv":
            return OutputFormatter.csv_format(headers, table_rows)
        return OutputFormatter.table(headers, table_rows)

    def _report(self, payload: dict[str, object]) -> None:
        """Print a flat payload as the shared Field/Value table (or JSON/csv).

        Shared by every action that reports a flat result dictionary;
        subclasses with a different output contract (session/connect)
        shadow it.
        """
        self._print_formatted_output(payload, ["Field", "Value"], [[key, str(value)] for key, value in payload.items()])


class RhapsodyContextAction(AbstractAction):
    """Base class for actions that require a live Rhapsody connection.

    Provides shared error handling and lazily-cached application/project
    state, plus multi-format output rendering.
    """

    _NO_ACTIVE_INSTANCE_MESSAGE = "No running Rhapsody instance found. Please open Rhapsody and a project first."

    def __init__(self, command_id: str = "") -> None:
        """Initialize the action with a command identifier and empty connection state.

        Args:
            command_id: The subcommand identifier (e.g., "add", "open", "import")
        """
        super().__init__(command_id)
        self._app: Optional[RhapsodyApplication] = None
        self._project: Optional[IRPProject] = None

    def _connect_app(self) -> RhapsodyApplication:
        """Lazily connect to Rhapsody and cache the connection for this action.

        Returns:
            The cached RhapsodyApplication, connecting on first access.
        """
        if self._app is None:
            self._app = RhapsodyApplication.connect()
        return self._app

    def _get_active_project(self) -> IRPProject:
        """Return the active project or raise a CLI error when none is open."""
        try:
            project = self._connect_app().active_project()
            if project is None:
                raise CliExecutionError("No active project is open")
            self._project = project
            return project
        except RhapsodyConnectionError as exc:
            self._handle_connection_error(exc)

    def _handle_connection_error(self, error: RhapsodyConnectionError, context_msg: str = "") -> NoReturn:
        """Log a connection error and raise CliExecutionError for the user.

        Args:
            error: The RhapsodyConnectionError to handle.
            context_msg: Optional context message to log.

        Raises:
            CliExecutionError: Always, with the user-facing "no active
                instance" message.
        """
        msg = f"Failed to attach to Rhapsody: {error}"
        if context_msg:
            msg = f"{context_msg}: {msg}"
        self.logger.error(msg)
        raise CliExecutionError(self._NO_ACTIVE_INSTANCE_MESSAGE) from error

    def _handle_execution_error(self, error: Exception, operation: str = "Operation") -> NoReturn:
        """Log an execution error and raise CliExecutionError for the user.

        Args:
            error: The exception to handle.
            operation: Description of what operation failed.

        Raises:
            CliExecutionError: Always, wrapping `error`'s message.
        """
        self.logger.error("%s failed: %s", operation, error)
        raise CliExecutionError(f"Error: {error}") from error


class SessionAwareAction(RhapsodyContextAction):
    """Base class for actions that require a valid session.

    Extends RhapsodyContextAction to enforce session pre-check before execution.
    All element actions (project, package, class, etc.) should inherit from this class.

    Usage:
        Subclasses can call ``super().execute(args)`` or ``validate_session()``
        at the start of ``execute()`` to trigger the session check.

    Raises:
        CliExecutionError: If session is not valid or not connected.
    """

    def validate_session(self) -> None:
        """Check the persisted CLI session and update its activity timestamp.

        Raises:
            CliExecutionError: If no valid session is available.
        """
        session_manager = SessionManager()
        session = session_manager.load()
        if not session or not session_manager.is_valid(session):
            raise CliExecutionError("Not connected. Run 'rhapsody-cli connect' first.")
        session_manager.update_activity(session)

    def execute(self, args: argparse.Namespace) -> None:
        """Check session validity before allowing execution.

        Subclasses should call this via ``super().execute(args)`` or call
        :meth:`validate_session` directly at the start of their own execute.

        Args:
            args: Parsed command-line arguments.
        """
        self.validate_session()


class RootCommandAction(AbstractAction):
    """Base for top-level single commands registered directly in the root registry.

    Implements the CliEntry protocol (register/run) by delegating to the
    action's own init_arguments/execute.
    """

    def register(self, subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register this command's subparser in the root parser.

        Args:
            subparsers: The root parser's subparsers action.
        """
        self.init_arguments(subparsers)

    def run(self, namespace: argparse.Namespace) -> None:
        """Execute this command from the parsed root namespace.

        Args:
            namespace: The argparse namespace parsed by the root parser.
        """
        self.output_format = namespace.format
        self.execute(namespace)


class ElementManagementAction(RhapsodyContextAction):
    """Base class for element management actions (add, delete, query, view).

    Provides shared element-specific utilities.
    """

    _PATH_ARGUMENT_HELP = "Container path using '/' or '\\' separators (default: project root)"

    _RECURSIVE_QUERY_HELP = "Include elements nested at any depth below the container"
    _RECURSIVE_DELETE_HELP = "Delete the element and all elements nested within it"

    @staticmethod
    def add_path_argument(parser: argparse.ArgumentParser, *, required: bool = False, help_text: str = _PATH_ARGUMENT_HELP) -> None:
        """Add the shared --path argument to a subcommand parser.

        Args:
            parser: The argument parser to add the path argument to.
            required: Whether the argument is required (defaults to False).
            help_text: Help text shown in --help (defaults to the standard
                container-path description).
        """
        parser.add_argument("--path", default=None, required=required, help=help_text)

    @staticmethod
    def add_recursive_argument(parser: argparse.ArgumentParser, *, help_text: str) -> None:
        """Add the shared --recursive flag to a subcommand parser.

        Args:
            parser: The argument parser to add the recursive flag to.
            help_text: Help text shown in --help (caller-supplied because
                query vs. delete have different descriptions).
        """
        parser.add_argument("--recursive", action="store_true", help=help_text)

    def _get_active_root(self) -> IRPModelElement:
        """Return the root element of the active project.

        Returns:
            The root model element of the active project.
        """
        return self._get_active_project()

    def resolve_and_validate_meta_class(self, root: IRPModelElement, path: str, meta_class: str, *, operation: str) -> IRPModelElement:
        """Resolve ``path`` and require the target to carry ``meta_class``.

        Command-neutral container validation: any command that addresses a
        typed path uses this instead of reaching into another command's
        package (one command, one package rule).

        Args:
            root: The project root element.
            path: Container path using ``/`` separators.
            meta_class: The required metaclass of the resolved element.
            operation: Human-readable operation label for error context.

        Returns:
            The resolved element when its metaclass matches.

        Raises:
            CliExecutionError: If the path cannot be resolved or resolves to
                a different metaclass.
        """
        return self.resolve_and_validate_meta_classes(root, path, {meta_class}, label=meta_class, operation=operation, resolve_element=False)

    def resolve_and_validate_meta_classes(self, root: IRPModelElement, path: str, meta_classes: set[str], *, label: str, operation: str, resolve_element: bool = False) -> IRPModelElement:
        """Resolve ``path`` and require the target's metaclass to be in ``meta_classes``.

        Generalized form of :meth:`resolve_and_validate_meta_class` for
        paths that accept several metaclasses (e.g. Package or Project at
        the model root).

        Args:
            root: The project root element.
            path: Container path using ``/`` separators.
            meta_classes: The acceptable metaclasses of the resolved element.
            label: Human-readable metaclass wording for the error message.
            operation: Human-readable operation label for error context.
            resolve_element: ``True`` to require a strict element path
                (empty path is an error); ``False`` to let an empty path
                resolve to ``root``.

        Returns:
            The resolved element when its metaclass is allowed.

        Raises:
            CliExecutionError: If the path cannot be resolved or resolves to
                a disallowed metaclass.
        """
        container = self._resolve_container_or_element(root, path, resolve_element=resolve_element, operation=operation)
        found = container.meta_class
        if found not in meta_classes:
            raise CliExecutionError(f"Path '{path}' does not resolve to a {label} (found {found})")
        return container

    def _resolve_classifier(self, path: str) -> IRPModelElement:
        """Resolve a parent classifier path.

        Shared by the element-management domains (attribute, operation,
        port), whose parent classifiers are classifiers.

        Args:
            path: Classifier path to resolve.

        Returns:
            Classifier COM object.

        Raises:
            CliExecutionError: If path not found.
        """
        root = self._get_active_root()
        return self._resolve_container_or_element(root, path, resolve_element=True, operation=f"resolve classifier path '{path}'")

    def _resolve_container_or_element(self, root: IRPModelElement, path: Optional[str], *, resolve_element: bool, operation: str = "resolve path") -> IRPModelElement:
        """Resolve `path` to a container or element, mapping errors to CliExecutionError.

        Args:
            root: The root element to navigate from (typically the active
                project's root).
            path: A "/" or "\\"-separated path, or None/"" to mean the root
                itself (only valid when `resolve_element` is False).
            resolve_element: True to use PathResolver.resolve_element (strict,
                path required); False to use PathResolver.resolve_container
                (lenient, empty path returns root).
            operation: Short description of the calling operation, used in
                the error message if an unexpected exception occurs.

        Returns:
            The element/container resolved at the end of the path.

        Raises:
            CliExecutionError: If the path cannot be parsed or navigated, or
                if PathResolver raises any other exception.
        """
        try:
            if resolve_element:
                if path is None:
                    raise CliExecutionError(f"A path is required to {operation}")
                return cast(IRPModelElement, PathResolver.resolve_element(root, path))
            return cast(IRPModelElement, PathResolver.resolve_container(root, path))
        except PathResolverError as e:
            self.logger.error("%s", e)
            raise CliExecutionError(str(e)) from e
        except Exception as e:
            self._handle_execution_error(e, f"Failed to {operation}")


class PlanDrawAction(SessionAwareAction, ElementManagementAction):
    """Shared skeleton for actions that draw a whole diagram from a plan document.

    Owns the ``--plan/--path/--dry-run/--yes/--print-schema`` argument
    surface, the print-schema / offline-validate / dry-run / confirm order,
    and the owning-package resolution. Subclasses supply the plan schema,
    the validator and dry-run-count hooks, and :meth:`_draw`.
    """

    #: The plan JSON schema printed by ``--print-schema``.
    PLAN_SCHEMA: dict[str, object]
    #: Subcommand grammar used in hints, e.g. ``sequence-diagram``.
    COMMAND_NAME: str
    #: The ``planned`` key of the dry-run payload, e.g. ``draw_sequence``.
    PLANNED: str
    #: Human diagram label for the confirmation prompt, e.g. ``sequence diagram``.
    DRAW_LABEL: str
    #: Example package used in the missing-``--path`` hint, e.g. ``Pkg``.
    PACKAGE_EXAMPLE: str

    def __init__(self) -> None:
        super().__init__(command_id="draw")

    def init_arguments(self, sub_parser: "argparse._SubParsersAction[argparse.ArgumentParser]") -> None:
        """Register the shared 'draw' subcommand arguments."""
        parser = sub_parser.add_parser(self.command_id, help=f"Draw a {self.DRAW_LABEL} from a plan document (JSON/YAML)")
        parser.add_argument("--plan", default=None, help="Path to the plan document (.json or .yaml)")
        parser.add_argument("--path", default=None, help="Path to the owning package")
        parser.add_argument("--dry-run", action="store_true", help="Validate the plan and print what would be drawn, without COM")
        parser.add_argument("--yes", action="store_true", help="Proceed without an interactive confirmation")
        parser.add_argument("--print-schema", action="store_true", help="Print the plan JSON schema and exit (no session)")

    def execute(self, args: argparse.Namespace) -> None:
        """Draw the diagram, validate offline under --dry-run, or print the schema."""
        if args.print_schema:
            print(json.dumps(self.PLAN_SCHEMA, indent=2))
            return
        super().execute(args)  # session gate
        self.output_format = args.format
        if not args.path:
            raise CliExecutionError("A package path is required", exit_code=2, category="validation", hint=f"Select the owning package with --path, e.g. --path {self.PACKAGE_EXAMPLE}")
        if not args.plan:
            raise CliExecutionError("A plan document is required", exit_code=2, category="validation", hint="Pass --plan <file> (.json or .yaml), or run with --print-schema to inspect the contract")
        plan = DrawPlanDocument()
        document = plan.load(args.plan)
        errors = self._validate_plan(plan, document)
        if errors:
            raise CliExecutionError("; ".join(errors), exit_code=2, category="validation", hint=f"Fix the plan document; see '{self.COMMAND_NAME} draw --print-schema'")
        if args.dry_run:
            self._report({"planned": self.PLANNED, "plan": args.plan, "path": args.path, **self._plan_counts(document)})
            return
        ActionSupport.confirm_or_dry_run(args, f"draw {self.DRAW_LABEL} from {args.plan} in {args.path}")
        root = self._get_active_root()
        package = cast(IRPPackage, self._resolve_container_or_element(root, args.path, resolve_element=True, operation="resolve package"))
        self._draw(root, package, document)

    def _validate_plan(self, plan: DrawPlanDocument, document: dict[str, object]) -> list[str]:
        """Hook: run the plan kind's offline structural validation."""
        raise NotImplementedError("Subclasses must implement the _validate_plan hook.")

    def _plan_counts(self, document: dict[str, object]) -> dict[str, object]:
        """Hook: the per-kind item counts of the dry-run payload."""
        raise NotImplementedError("Subclasses must implement the _plan_counts hook.")

    def _draw(self, root: IRPModelElement, package: IRPPackage, document: dict[str, object]) -> None:
        """Hook: pre-flight, draw, and report. Runs only after full validation."""
        raise NotImplementedError("Subclasses must implement the _draw hook.")
