"""IRPFile wrapper (canonical Java-interface module)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_unit import IRPUnit

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_classifier import IRPClassifier
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage


class IRPFile(IRPUnit):
    """Wraps ``IRPFile``: represents a file or folder to be generated during code generation."""

    # IRPFile method parity checklist:
    # [x] add_element                   [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_model_element              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_package_to_scope            [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_text_element               [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_to_scope                   [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_elements                  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_file_fragments             [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_file_type                  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_files                     [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_imp_name                   [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_path                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_spec_name                  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] is_empty                      [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] set_file_type                  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] set_path                      [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [inherited] irp_model_element methods (covered by rp_model_element checklist)
    # [inherited] irp_unit methods (covered by rp_unit checklist)
    # No deprecated IRPFile methods.

    def add_element(self, element: IRPClassifier, file_fragment_type: str) -> None:
        """Adds an element to the file with the specified fragment type.

        Args:
            element: The classifier element to add.
            file_fragment_type: The file fragment type. Choose from: undefFragment,
                textFragment, implFragment, specFragment, moduleFragment.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::addElement(com.telelogic.rhapsody.core.IRPClassifier element, java.lang.String fileFragmentType)
        """
        self.call_com(lambda: self._com.addElement(element._com, file_fragment_type))

    def add_model_element(self, element: IRPModelElement, file_fragment_type: str) -> None:
        """Adds a model element to the file with the specified fragment type.

        Args:
            element: The model element to add.
            file_fragment_type: The file fragment type. Choose from: undefFragment,
                textFragment, implFragment, specFragment, moduleFragment.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::addModelElement(com.telelogic.rhapsody.core.IRPModelElement element, java.lang.String fileFragmentType)
        """
        self.call_com(lambda: self._com.addModelElement(element._com, file_fragment_type))

    def add_package_to_scope(self, p: IRPPackage) -> None:
        """Adds a package to the scope of the file.

        Args:
            p: The package to add to the scope.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::addPackageToScope(com.telelogic.rhapsody.core.IRPPackage p)
        """
        self.call_com(lambda: self._com.addPackageToScope(p._com))

    def add_text_element(self, text: str) -> None:
        """Adds a text element to the file.

        Args:
            text: The text to add.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::addTextElement(java.lang.String text)
        """
        self.call_com(lambda: self._com.addTextElement(text))

    def add_to_scope(self, element: IRPClassifier) -> None:
        """Adds an element to the scope of the file.

        Args:
            element: The classifier element to add to the scope.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::addToScope(com.telelogic.rhapsody.core.IRPClassifier element)
        """
        self.call_com(lambda: self._com.addToScope(element._com))

    @property
    def elements(self) -> IRPCollection:
        """Gets the elements property.

        Returns:
            A collection of the file's elements.

        Raises:
            RhapsodyRuntimeException: If an error occurs while retrieving the property.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::getElements()
        """
        return IRPCollection(self.get_com_property(self._com, "elements"))

    @property
    def file_fragments(self) -> IRPCollection:
        """Gets the fileFragments property.

        Returns:
            A collection of the file's file fragments.

        Raises:
            RhapsodyRuntimeException: If an error occurs while retrieving the property.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::getFileFragments()
        """
        return IRPCollection(self.get_com_property(self._com, "fileFragments"))

    @property
    def file_type(self) -> str:
        """Gets the fileType property.

        Returns:
            The file type.

        Raises:
            RhapsodyRuntimeException: If an error occurs while retrieving the property.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::getFileType()
        """
        return str(self.get_com_property(self._com, "fileType"))

    @file_type.setter
    def file_type(self, value: str) -> None:
        """Sets the fileType property.

        Args:
            file_type: The file type to set.

        Raises:
            RhapsodyRuntimeException: If an error occurs while setting the property.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::setFileType(java.lang.String fileType)
        """
        self.set_com_property(self._com, "fileType", value)

    @property
    def files(self) -> IRPCollection:
        """Gets the files property.

        Returns:
            A collection of the file's files.

        Raises:
            RhapsodyRuntimeException: If an error occurs while retrieving the property.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::getFiles()
        """
        return IRPCollection(self.get_com_property(self._com, "files"))

    def get_imp_name(self, including_path: int) -> str:
        """Gets the implementation name.

        Args:
            including_path: Whether to include the path in the name.

        Returns:
            The implementation name.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::getImpName(int includingPath)
        """
        return str(self.call_com(lambda: self._com.getImpName(including_path)))

    def get_path(self, full_path: int) -> str:
        """Gets the path property.

        Args:
            full_path: Whether to return the full path.

        Returns:
            The path.

        Raises:
            RhapsodyRuntimeException: If an error occurs while retrieving the property.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::getPath(int fullPath)
        """
        return str(self.call_com(lambda: self._com.path(full_path)))

    def get_spec_name(self, including_path: int) -> str:
        """Gets the specification name.

        Args:
            including_path: Whether to include the path in the name.

        Returns:
            The specification name.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::getSpecName(int includingPath)
        """
        return str(self.call_com(lambda: self._com.getSpecName(including_path)))

    def is_empty(self) -> int:
        """Checks whether the file is empty.

        Returns:
            1 if the file is empty, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs during the operation.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::isEmpty()
        """
        return int(self.call_com(lambda: self._com.isEmpty()))

    def set_path(self, path: str) -> None:
        """Sets the path property.

        Args:
            path: The path to set.

        Raises:
            RhapsodyRuntimeException: If an error occurs while setting the property.

        Reference:
            com.telelogic.rhapsody.core.IRPFile::setPath(java.lang.String path)
        """
        self.call_com(lambda: self._com.setPath(path))
