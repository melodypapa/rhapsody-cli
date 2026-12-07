"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPComponent``."""

from __future__ import annotations

from typing import TYPE_CHECKING, cast

from rhapsody_cli.models.com.telelogic.rhapsody.core import IRPUnit
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_configuration import IRPConfiguration
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_file import IRPFile
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_dependency import IRPDependency
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


class IRPComponent(IRPUnit):
    """Wraps ``IRPComponent``: a component that extends ``IRPUnit``.

    JavaDoc accessor pairs that pywin32 exposes as properties are surfaced as
    ``@property`` members. ``get_path``, ``set_path`` and
    ``update_contained_diagrams_on_server`` are JavaDoc-declared but absent from
    the pywin32 catalog, so they are documented pre-dispatch stubs.
    """

    # IRPComponent method parity checklist: properties, methods and unavailable
    # stubs are all reconciled against the committed API report.
    # [x] additional_sources                 [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] build_type                         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] configurations                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] files                              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] include_path                       [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] libraries                          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] nested_components                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] panel_diagrams                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] scope_by_selected_elements         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] scope_elements                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] standard_headers                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] variation_points                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_configuration                  [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPConfiguration]
    # [x] add_file                           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_folder                         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_nested_component               [x] impl  [x] docstring  [x] unit test  [x] integration test  [cast typing IRPModelElement|None→IRPComponent]
    # [x] add_scope_element                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_scope_element_without_aggregates [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_to_scope                       [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] all_elements_in_scope              [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] delete_configuration               [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] delete_file                        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] find_configuration                 [x] impl  [x] docstring  [x] unit test  [ ] integration test  [cast typing IRPModelElement|None→IRPConfiguration]
    # [x] get_config_by_dependency           [x] impl  [x] docstring  [x] unit test  [ ] integration test  [cast typing IRPModelElement|None→IRPConfiguration]
    # [x] get_file                           [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_file_name                      [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_model_element_file_name        [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_package_file                   [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_possible_variants              [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_scope_elements_by_category     [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_variant                        [x] impl  [x] docstring  [x] unit test  [ ] integration test  [cast typing IRPModelElement|None→IRPModelElement]
    # [x] is_directory_per_model_component   [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] remove_scope_element               [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_variant                        [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_path                           [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] set_path                           [x] stub  [x] docstring  [x] unit test  [x] integration test
    # [x] update_contained_diagrams_on_server [x] stub  [x] docstring  [x] unit test  [x] integration test

    @property
    def additional_sources(self) -> str:
        """COM-backed ``additionalSources`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::additionalSources()
        """
        return str(self.get_com_property(self._com, "additionalSources"))

    @additional_sources.setter
    def additional_sources(self, value: str) -> None:
        """Writes the COM-backed ``additionalSources`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::setAdditionalSources(value)
        """
        self.set_com_property(self._com, "additionalSources", value)

    @property
    def build_type(self) -> str:
        """COM-backed ``buildType`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::buildType()
        """
        return str(self.get_com_property(self._com, "buildType"))

    @build_type.setter
    def build_type(self, value: str) -> None:
        """Writes the COM-backed ``buildType`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::setBuildType(value)
        """
        self.set_com_property(self._com, "buildType", value)

    @property
    def configurations(self) -> IRPCollection:
        """COM-backed ``configurations`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::configurations()
        """
        return IRPCollection(self.get_com_property(self._com, "configurations"))

    @property
    def files(self) -> IRPCollection:
        """COM-backed ``files`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::files()
        """
        return IRPCollection(self.get_com_property(self._com, "files"))

    @property
    def include_path(self) -> str:
        """COM-backed ``includePath`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::includePath()
        """
        return str(self.get_com_property(self._com, "includePath"))

    @include_path.setter
    def include_path(self, value: str) -> None:
        """Writes the COM-backed ``includePath`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::setIncludePath(value)
        """
        self.set_com_property(self._com, "includePath", value)

    @property
    def libraries(self) -> str:
        """COM-backed ``libraries`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::libraries()
        """
        return str(self.get_com_property(self._com, "libraries"))

    @libraries.setter
    def libraries(self, value: str) -> None:
        """Writes the COM-backed ``libraries`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::setLibraries(value)
        """
        self.set_com_property(self._com, "libraries", value)

    @property
    def nested_components(self) -> IRPCollection:
        """COM-backed ``nestedComponents`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::nestedComponents()
        """
        return IRPCollection(self.get_com_property(self._com, "nestedComponents"))

    @property
    def panel_diagrams(self) -> IRPCollection:
        """COM-backed ``panelDiagrams`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::panelDiagrams()
        """
        return IRPCollection(self.get_com_property(self._com, "panelDiagrams"))

    @property
    def scope_by_selected_elements(self) -> int:
        """Returns whether the component scope is based on selected elements.

        Returns:
            ``1`` if scope is defined by selected elements, otherwise ``0``.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::getScopeBySelectedElements()
        """
        return int(self.get_com_property(self._com, "scopeBySelectedElements"))

    @scope_by_selected_elements.setter
    def scope_by_selected_elements(self, scope_by_selected_elements: int) -> None:
        """Specifies whether the component scope is based on selected elements.

        Args:
            scope_by_selected_elements: ``1`` to scope by selected elements, or ``0`` otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::setScopeBySelectedElements(int scopeBySelectedElements)
        """
        self.set_com_property(self._com, "scopeBySelectedElements", scope_by_selected_elements)

    @property
    def scope_elements(self) -> IRPCollection:
        """COM-backed ``scopeElements`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::scopeElements()
        """
        return IRPCollection(self.get_com_property(self._com, "scopeElements"))

    @property
    def standard_headers(self) -> str:
        """COM-backed ``standardHeaders`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::standardHeaders()
        """
        return str(self.get_com_property(self._com, "standardHeaders"))

    @standard_headers.setter
    def standard_headers(self, value: str) -> None:
        """Writes the COM-backed ``standardHeaders`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::setStandardHeaders(value)
        """
        self.set_com_property(self._com, "standardHeaders", value)

    @property
    def variation_points(self) -> IRPCollection:
        """COM-backed ``variationPoints`` property.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::variationPoints()
        """
        return IRPCollection(self.get_com_property(self._com, "variationPoints"))

    def add_configuration(self, name: str) -> IRPConfiguration:
        """JavaDoc ``addConfiguration`` forwarded to the catalog member ``addConfiguration``.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::addConfiguration
        """

        return cast(IRPConfiguration, self.wrap(self.call_com(lambda: self._com.addConfiguration(name))))

    def add_file(self, name: str) -> IRPFile:
        """JavaDoc ``addFile`` forwarded to the catalog member ``addFile``.

        Args:
            name: The name of the file to add.

        Returns:
            The file added to the component.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::addFile(java.lang.String name)
        """

        return IRPFile(self.call_com(lambda: self._com.addFile(name)))

    def add_folder(self, name: str) -> IRPFile:
        """JavaDoc ``addFolder`` forwarded to the catalog member ``addFolder``.

        Args:
            name: The name of the folder to add.

        Returns:
            The folder added to the component.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::addFolder(java.lang.String name)
        """

        return IRPFile(self.call_com(lambda: self._com.addFolder(name)))

    def add_nested_component(self, name: str) -> IRPComponent:
        """JavaDoc ``addNestedComponent`` forwarded to the catalog member ``addNestedComponent``.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::addNestedComponent
        """
        return cast(IRPComponent, self.wrap(self.call_com(lambda: self._com.addNestedComponent(name))))

    def add_scope_element(self, element: IRPModelElement) -> None:
        """JavaDoc ``addScopeElement`` forwarded to the catalog member ``addScopeElement``.

        Args:
            element: The model element to add to the component scope.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::addScopeElement(com.telelogic.rhapsody.core.IRPModelElement pVal)
        """
        self.call_com(lambda: self._com.addScopeElement(element._com))

    def add_scope_element_without_aggregates(self, element: IRPModelElement) -> None:
        """JavaDoc ``addScopeElementWithoutAggregates`` forwarded to the catalog member ``addScopeElementWithoutAggregates``.

        Args:
            element: The model element to add to the component scope.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::addScopeElementWithoutAggregates(com.telelogic.rhapsody.core.IRPModelElement pVal)
        """
        self.call_com(lambda: self._com.addScopeElementWithoutAggregates(element._com))

    def add_to_scope(self, file: IRPFile, classes: IRPCollection, packages: IRPCollection) -> None:
        """JavaDoc ``addToScope`` forwarded to the catalog member ``addToScope``.

        Args:
            file: The file whose scope is extended.
            classes: The classes to add to the file scope.
            packages: The packages to add to the file scope.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::addToScope(
                com.telelogic.rhapsody.core.IRPFile file, com.telelogic.rhapsody.core.IRPCollection classes,
                com.telelogic.rhapsody.core.IRPCollection packages)
        """
        self.call_com(lambda: self._com.addToScope(file._com, classes._com, packages._com))

    def all_elements_in_scope(self) -> None:
        """JavaDoc ``allElementsInScope`` forwarded to the catalog member ``allElementsInScope``.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::allElementsInScope()
        """
        self.call_com(lambda: self._com.allElementsInScope())

    def delete_configuration(self, configuration: IRPConfiguration) -> None:
        """JavaDoc ``deleteConfiguration`` forwarded to the catalog member ``deleteConfiguration``.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::deleteConfiguration
        """
        self.call_com(lambda: self._com.deleteConfiguration(configuration._com))

    def delete_file(self, file: IRPFile) -> None:
        """JavaDoc ``deleteFile`` forwarded to the catalog member ``deleteFile``.

        Args:
            file: The file to delete from the component.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::deleteFile(com.telelogic.rhapsody.core.IRPFile file)
        """
        self.call_com(lambda: self._com.deleteFile(file._com))

    def find_configuration(self, name: str) -> IRPConfiguration | None:
        """JavaDoc ``findConfiguration`` forwarded to the catalog member ``findConfiguration``.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::findConfiguration
        """

        return cast(IRPConfiguration, self.wrap(self.call_com(lambda: self._com.findConfiguration(name))))

    def get_config_by_dependency(self, dependency: IRPDependency) -> IRPConfiguration:
        """JavaDoc ``getConfigByDependency`` forwarded to the catalog member ``getConfigByDependency``.

        Args:
            dependency: The dependency whose configuration is requested.

        Returns:
            The configuration associated with the dependency.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::getConfigByDependency(com.telelogic.rhapsody.core.IRPDependency o)
        """

        return cast(IRPConfiguration, self.wrap(self.call_com(lambda: self._com.getConfigByDependency(dependency._com))))

    def get_file(self, classifier: IRPClassifier, spec: int) -> IRPFile:
        """JavaDoc ``getFile`` forwarded to the catalog member ``getFile``.

        Args:
            classifier: The classifier whose generated file is requested.
            spec: The file specification selector.

        Returns:
            The matching file.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::getFile(com.telelogic.rhapsody.core.IRPClassifier c, int spec)
        """

        return IRPFile(self.call_com(lambda: self._com.getFile(classifier._com, spec)))

    def get_file_name(self, classifier: IRPClassifier, spec: int, with_ext: int) -> str:
        """JavaDoc ``getFileName`` forwarded to the catalog member ``getFileName``.

        Args:
            classifier: The classifier whose generated file name is requested.
            spec: The file specification selector.
            with_ext: ``1`` to include the extension, ``0`` to omit it.

        Returns:
            The file name.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::getFileName(com.telelogic.rhapsody.core.IRPClassifier c, int spec, int withExt)
        """
        return str(self.call_com(lambda: self._com.getFileName(classifier._com, spec, with_ext)))

    def get_model_element_file_name(self, element: IRPModelElement, spec: int, with_ext: int) -> str:
        """JavaDoc ``getModelElementFileName`` forwarded to the catalog member ``getModelElementFileName``.

        Args:
            element: The model element whose generated file name is requested.
            spec: The file specification selector.
            with_ext: ``1`` to include the extension, ``0`` to omit it.

        Returns:
            The file name.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::getModelElementFileName(com.telelogic.rhapsody.core.IRPModelElement c, int spec, int withExt)
        """
        return str(self.call_com(lambda: self._com.getModelElementFileName(element._com, spec, with_ext)))

    def get_package_file(self, package: IRPPackage, spec: int) -> IRPFile:
        """JavaDoc ``getPackageFile`` forwarded to the catalog member ``getPackageFile``.

        Args:
            package: The package whose generated file is requested.
            spec: The file specification selector.

        Returns:
            The matching file.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::getPackageFile(com.telelogic.rhapsody.core.IRPPackage c, int spec)
        """

        return IRPFile(self.call_com(lambda: self._com.getPackageFile(package._com, spec)))

    def get_possible_variants(self, variation_point: IRPModelElement) -> IRPCollection:
        """JavaDoc ``getPossibleVariants`` forwarded to the catalog member ``getPossibleVariants``.

        Args:
            variation_point: The variation point whose possible variants are requested.

        Returns:
            The collection of possible variants.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::getPossibleVariants(com.telelogic.rhapsody.core.IRPModelElement variationPoint)
        """
        return IRPCollection(self.call_com(lambda: self._com.getPossibleVariants(variation_point._com)))

    def get_scope_elements_by_category(self, category: str) -> IRPCollection:
        """JavaDoc ``getScopeElementsByCategory`` forwarded to the catalog member ``getScopeElementsByCategory``.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::getScopeElementsByCategory
        """
        return IRPCollection(self.call_com(lambda: self._com.getScopeElementsByCategory(category)))

    def get_variant(self, variation_point: IRPModelElement) -> IRPModelElement:
        """JavaDoc ``getVariant`` forwarded to the catalog member ``getVariant``.

        Args:
            variation_point: The variation point whose current variant is requested.

        Returns:
            The current variant of the variation point.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::getVariant(com.telelogic.rhapsody.core.IRPModelElement variationPoint)
        """
        return cast(IRPModelElement, self.wrap(self.call_com(lambda: self._com.getVariant(variation_point._com))))

    def is_directory_per_model_component(self, element: IRPModelElement) -> int:
        """JavaDoc ``isDirectoryPerModelComponent`` forwarded to the catalog member ``isDirectoryPerModelComponent``.

        Args:
            element: The model element to check.

        Returns:
            ``1`` if a directory is created per model component, otherwise ``0``.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::isDirectoryPerModelComponent(com.telelogic.rhapsody.core.IRPModelElement o)
        """
        return int(self.call_com(lambda: self._com.isDirectoryPerModelComponent(element._com)))

    def remove_scope_element(self, element: IRPModelElement) -> None:
        """JavaDoc ``removeScopeElement`` forwarded to the catalog member ``removeScopeElement``.

        Args:
            element: The model element to remove from the component scope.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::removeScopeElement(com.telelogic.rhapsody.core.IRPModelElement pVal)
        """
        self.call_com(lambda: self._com.removeScopeElement(element._com))

    def set_variant(self, variation_point: IRPModelElement, variant: IRPModelElement) -> None:
        """JavaDoc ``setVariant`` forwarded to the catalog member ``setVariant``.

        Args:
            variation_point: The variation point to update.
            variant: The variant to select.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::setVariant(com.telelogic.rhapsody.core.IRPModelElement variationPoint, com.telelogic.rhapsody.core.IRPModelElement pVariant)
        """
        self.call_com(lambda: self._com.setVariant(variation_point._com, variant._com))

    def get_path(self, full_path: int) -> str:
        """JavaDoc ``getPath``; pywin32 exposes no such member.

        Args:
            full_path: ``1`` to return the full path, ``0`` to return the name only.

        Raises:
            NotImplementedError: Always; the member is unavailable in pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::getPath(int fullPath)
        """
        raise NotImplementedError("getPath is not exposed by pywin32")

    def set_path(self, value: str) -> None:
        """JavaDoc ``setPath``; pywin32 exposes no such member.

        Args:
            value: The path to set.

        Raises:
            NotImplementedError: Always; the member is unavailable in pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::setPath(java.lang.String path)
        """
        raise NotImplementedError("setPath is not exposed by pywin32")

    def update_contained_diagrams_on_server(self, enforce_update: int) -> int:
        """JavaDoc ``updateContainedDiagramsOnServer``; absent from pywin32.

        Args:
            enforce_update: ``1`` to enforce the update, ``0`` otherwise.

        Raises:
            NotImplementedError: Always; the member is unavailable in pywin32.

        Reference:
            com.telelogic.rhapsody.core.IRPComponent::updateContainedDiagramsOnServer(int enforceUpdate)
        """
        raise NotImplementedError("updateContainedDiagramsOnServer is not exposed by pywin32")


IRPModelElement.register_wrapper("Component", IRPComponent)
