"""Optional JPype bridge to the Rhapsody Java API.

This module is test/dev support only. It attaches to the **already running**
Rhapsody instance (it never calls ``createRhapsodyApplication``, which would
launch a new process per call). Vendor binaries are discovered from the
installed Rhapsody, not copied into the repository.
"""

from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path
from typing import Iterator, Protocol, cast

_RHAPSODY_CLSID = "{c1e0f602-2b50-11e8-9927-463500000031}"


class JavaPackage(Protocol):
    def addClass(self, name: str) -> JavaClass: ...  # noqa: N802

    def addInstanceSpecification(self, name: str, classifier: JavaClass) -> object: ...  # noqa: N802

    def deleteFromProject(self) -> None: ...  # noqa: N802


class JavaClass(Protocol):
    def addStatechart(self) -> JavaStatechart: ...  # noqa: N802

    def addAttribute(self, name: str) -> object: ...  # noqa: N802


class JavaStatechart(Protocol):
    def createGraphics(self) -> None: ...  # noqa: N802

    def overrideInheritance(self) -> None: ...  # noqa: N802


class JavaProject(Protocol):
    def getName(self) -> object: ...  # noqa: N802

    def addPackage(self, name: str) -> JavaPackage: ...  # noqa: N802


class JavaApplication(Protocol):
    def activeProject(self) -> JavaProject: ...  # noqa: N802


class _RhapsodyAppServer(Protocol):
    def getActiveRhapsodyApplication(self) -> JavaApplication: ...  # noqa: N802


class _JPypeModule(Protocol):
    def JClass(self, name: str) -> _RhapsodyAppServer: ...  # noqa: N802

    def startJVM(self, *args: str, **kwargs: object) -> None: ...  # noqa: N802

    def shutdownJVM(self) -> None: ...  # noqa: N802


def _jpype_module() -> _JPypeModule:
    try:
        return cast(_JPypeModule, importlib.import_module("jpype"))
    except ImportError as exc:
        raise RuntimeError("The Java API bridge requires the optional JPype1 dependency") from exc


def _rhapsody_install_dir() -> Path:
    """Resolve the Rhapsody install directory from the COM CLSID registration."""
    if sys.platform != "win32":
        raise RuntimeError("Rhapsody Java API is only available on Windows")
    import winreg

    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, f"SOFTWARE\\Classes\\CLSID\\{_RHAPSODY_CLSID}\\LocalServer32") as key:
        server = winreg.QueryValue(key, "")
    return Path(server.strip('"')).parent


def discover_java_api_dir() -> Path:
    """Locate the directory holding ``rhapsody.jar`` and the JNI ``rhapsody.dll``."""
    configured = os.getenv("RHAPSODY_JAVA_API_DIR")
    if configured and Path(configured).is_dir():
        return Path(configured)
    candidate = _rhapsody_install_dir() / "Share" / "JavaAPI"
    if not (candidate / "rhapsody.jar").is_file() or not (candidate / "rhapsody.dll").is_file():
        raise RuntimeError(f"Rhapsody Java API artifacts not found in {candidate}")
    return candidate


def discover_jvm_path(java_api_dir: Path) -> Path:
    """Prefer the JDK bundled with Rhapsody, then JAVA_HOME, then JPype's default."""
    configured = os.getenv("RHAPSODY_JAVA_HOME")
    candidates: list[Path] = []
    if configured:
        candidates.append(Path(configured) / "bin" / "server" / "jvm.dll")
    candidates.append(java_api_dir.parent.parent / "jdk" / "bin" / "server" / "jvm.dll")
    java_home = os.getenv("JAVA_HOME")
    if java_home:
        candidates.append(Path(java_home) / "bin" / "server" / "jvm.dll")
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise RuntimeError("No 64-bit JVM found; set RHAPSODY_JAVA_HOME or JAVA_HOME")


class JavaApiBridge:
    """Start one JVM and attach it to the single running Rhapsody instance."""

    def __init__(self) -> None:
        self.java_api_dir = discover_java_api_dir()
        self.jvm_path = discover_jvm_path(self.java_api_dir)
        self._started = False

    def start(self) -> None:
        if self._started:
            return
        _jpype_module().startJVM(
            str(self.jvm_path),
            f"-Djava.class.path={self.java_api_dir / 'rhapsody.jar'}",
            f"-Djava.library.path={self.java_api_dir}",
            convertStrings=False,
        )
        self._started = True

    def attach(self) -> JavaApplication:
        if not self._started:
            self.start()
        server = _jpype_module().JClass("com.telelogic.rhapsody.core.RhapsodyAppServer")
        return server.getActiveRhapsodyApplication()

    def shutdown(self) -> None:
        if self._started:
            _jpype_module().shutdownJVM()
            self._started = False


def java_bridge() -> Iterator[JavaApiBridge]:
    """Module-scoped pytest fixture body: one JVM, one attached instance."""
    bridge = JavaApiBridge()
    bridge.start()
    try:
        yield bridge
    finally:
        bridge.shutdown()
