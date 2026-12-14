"""Core wrapping machinery shared by all rhapsody_cli element wrappers.

``ComHelper.call_com()`` translates COM failures into ``RhapsodyRuntimeException``.
``ComHelper`` provides the shared COM helpers and is inherited only by
``IRPModelElement``, the base interface for every wrapped Rhapsody model
element (mirroring ``com.telelogic.rhapsody.core.IRPModelElement``).
``ComHelper.wrap()`` dispatches a raw COM object to its matching wrapper
class using a registry populated by each element module at import time.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Callable, TypeVar

from rhapsody_cli.exceptions import RhapsodyRuntimeException

try:
    import pywintypes
except ImportError:  # pragma: no cover - pywintypes is Windows-only
    pywintypes = None

try:
    import win32com.client as _win32com_client
except ImportError:  # pragma: no cover - pywin32 is Windows-only
    _win32com_client = None

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


T = TypeVar("T")


class ComHelper:
    """Mixin providing the single COM boundary for ``IRPModelElement``.

    Not a Java interface and not instantiated directly: it owns COM error
    translation, property access, element wrapping and wrapper registration
    for ``IRPModelElement`` and every subclass that inherits from it.
    """

    #: Maps a Rhapsody ``getMetaClass()`` string (e.g. "Class", "Package") to the
    #: wrapper class that should represent it. Populated by each element module
    #: at import time via ``register_wrapper``. Unmapped meta classes fall back
    #: to ``IRPModelElement`` in ``ComHelper.wrap()``.
    _WRAPPER_REGISTRY: dict[str, type[IRPModelElement]] = {}

    @classmethod
    def register_wrapper(cls, meta_class: str, wrapper_cls: type[IRPModelElement]) -> None:
        """Register ``wrapper_cls`` as the wrapper for COM objects of ``meta_class``."""
        cls._WRAPPER_REGISTRY[meta_class] = wrapper_cls

    #: Resolves wrapper classes by their Python name without a runtime import,
    #: breaking cycles between wrapper modules that construct each other.
    _WRAPPER_BY_NAME: dict[str, type[IRPModelElement]] = {}

    @classmethod
    def register_wrapper_class(cls, name: str, wrapper_cls: type[IRPModelElement]) -> None:
        """Register ``wrapper_cls`` under its Python class name."""
        cls._WRAPPER_BY_NAME[name] = wrapper_cls

    @classmethod
    def wrap_as(cls, com_obj: object, wrapper_name: str) -> IRPModelElement | None:
        """Wrap ``com_obj`` with the named wrapper class, falling back to meta-class dispatch."""
        if com_obj is None:
            return None  # Match wrap(): a null COM result is not an element to wrap.
        wrapper_cls = cls._WRAPPER_BY_NAME.get(wrapper_name)
        if wrapper_cls is None:
            return cls.wrap(com_obj)
        return wrapper_cls(com_obj)

    @classmethod
    def call_com(cls, func: Callable[[], T]) -> T:
        """Invoke a COM call, translating ``pywintypes.com_error`` into ``RhapsodyRuntimeException``."""
        try:
            return func()
        except Exception as exc:
            if pywintypes is not None and isinstance(exc, pywintypes.com_error):
                raise RhapsodyRuntimeException(str(exc)) from exc
            raise

    @classmethod
    def _wrap_if_element(cls, value: Any) -> Any:
        """Wrap ``value`` if it looks like a Rhapsody model element."""
        is_element = False
        try:
            value.getMetaClass  # noqa: B018 - probe, not a value use
            is_element = True
        except AttributeError:
            try:
                value.metaClass  # noqa: B018 - probe, not a value use
                is_element = True
            except Exception:
                # A COM dispatch may raise on a missing property instead of
                # AttributeError; the interface-name probe below still applies.
                pass
        except Exception:
            pass
        if not is_element:
            try:
                value.interfaceName  # noqa: B018 - probe, not a value use
                is_element = True
            except Exception:
                pass
        return cls.wrap(value) if is_element else value

    @classmethod
    def wrap(cls, com_obj: object) -> IRPModelElement | None:
        """Wrap a raw Rhapsody COM model element in its matching wrapper class.

        Args:
            com_obj: A raw COM object from Rhapsody API, or None.

        Returns:
            An IRPModelElement (or specific subclass) wrapping the COM object,
            or None if com_obj is None. None typically indicates a search/find
            operation returned no result (e.g., findNestedElement not found).
        """
        if com_obj is None:
            return None  # Truthfully return None instead of wrapping it
        return cls._wrapper_class_for(com_obj)(com_obj)

    @classmethod
    def _wrapper_class_for(cls, com_obj: object) -> type[IRPModelElement]:
        """Resolve the wrapper class for one raw COM object.

        Primary registry key is the ``metaClass`` property. Two live-object
        families need the ``interfaceName`` fallback (one authoritative
        pywin32 property read, never a name-probing chain):

        - graphics-layer objects (``IRPGraphNode``/``IRPGraphEdge``/...) do not
          implement the ``IRPModelElement`` dispatch at all, so ``metaClass``
          is an unknown name for them;
        - connector elements report type-specific meta classes
          (``Condition``, ``JunctionConnector``, ...) that are not registry
          keys, while their ``interfaceName`` maps by dropping the ``IRP``
          prefix (``IRPConnector`` -> ``Connector``).
        """
        try:
            meta_class = str(cls.get_com_property(com_obj, "metaClass"))
        except (AttributeError, RhapsodyRuntimeException):
            meta_class = ""
        if meta_class in cls._WRAPPER_REGISTRY:
            return cls._WRAPPER_REGISTRY[meta_class]
        try:
            interface_name = str(cls.get_com_property(com_obj, "interfaceName"))
        except (AttributeError, RhapsodyRuntimeException):
            return cls._WRAPPER_BY_NAME["IRPModelElement"]
        key = interface_name[3:] if interface_name.startswith("IRP") else interface_name
        return cls._WRAPPER_REGISTRY.get(key, cls._WRAPPER_BY_NAME["IRPModelElement"])

    @classmethod
    def cast_to_interface(cls, com_obj: object, interface_name: str) -> object:
        """Cast one typed pywin dispatch to the named COM interface.

        Some COM calls return dispatches whose type info is a generic/foreign
        interface (e.g. ``addNewAggr`` returns an ``IRPModelElement``-typed
        dispatch for the created ``IRPMatrixView``), so the specific wrapper
        members are missing from the generated surface. Casting re-wraps the
        same object at its real interface. Returns ``com_obj`` unchanged when
        pywin32 is unavailable (unit tests on any OS) or the object is not a
        generated dispatch (fakes and dynamic proxies resolve members at call
        time already).
        """
        if _win32com_client is None:
            return com_obj
        if isinstance(com_obj, _win32com_client.DispatchBaseClass):
            return _win32com_client.CastTo(com_obj, interface_name)
        return com_obj

    @classmethod
    def get_com_property(cls, com_obj: object, prop_name: str) -> Any:
        """Read one pywin32-exposed COM property (authoritative name; no fallback).

        The generated pywin32 interface (``docs/reports/pywin32_authority.json``)
        is the single source of truth for the member name and shape.

        Waiver (AGENTS.md forbidden-list): the ``getattr`` here is the sanctioned
        dynamic-name mechanism — COM member names are *string arguments* by
        project rule, never Python identifiers, so there is no static attribute
        to read.
        """
        return cls.call_com(lambda: getattr(com_obj, prop_name))

    @classmethod
    def set_com_property(cls, com_obj: object, prop_name: str, value: object) -> None:
        """Write one pywin32-exposed COM property (authoritative name; no fallback).

        See :meth:`get_com_property` for the pywin32-authoritative naming rule
        and the dynamic-name ``setattr`` waiver.
        """
        cls.call_com(lambda: setattr(com_obj, prop_name, value))
