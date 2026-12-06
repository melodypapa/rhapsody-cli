"""Opt-in integration coverage for the optional Java API bridge.

Starting a JVM inside the pytest process lets Rhapsody's JNI layer call COM
from native JVM threads that were never COM-initialized, which produces
``Windows fatal exception: code 0x800401f0``. The default suite therefore
skips these self-tests; pass ``--java-api-tests`` to run them deliberately in
a fresh process. Java-side exception messages are captured for comparison with
the pywin32 COM messages.
"""

import uuid

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_project import IRPProject
from tests.java_api_bridge import JavaApiBridge


@pytest.mark.integration
def test_java_api_attaches_to_running_instance(java_bridge: JavaApiBridge, test_project: IRPProject) -> None:
    app = java_bridge.attach()
    project = app.activeProject()
    assert project is not None
    assert str(project.getName()) == "TestProject"


@pytest.mark.integration
def test_java_api_reports_not_implemented_message(java_bridge: JavaApiBridge, test_project: IRPProject) -> None:
    app = java_bridge.attach()
    project = app.activeProject()
    assert project is not None
    package = project.addPackage(f"JavaApi_{uuid.uuid4().hex[:8]}")
    try:
        classifier = package.addClass("ChartOwner")
        chart = classifier.addStatechart()
        chart.createGraphics()
        with pytest.raises(Exception) as captured:
            chart.overrideInheritance()
        assert "Not implemented" in str(captured.value)
    finally:
        package.deleteFromProject()
