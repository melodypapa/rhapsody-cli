"""Wrapper for the Java interface ``com.telelogic.rhapsody.core.IRPImageMap``."""

from __future__ import annotations

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement


class IRPImageMap(IRPModelElement):
    """Wraps ``IRPImageMap``: one picture-region mapping produced by diagram export.

    pywin32 exposes every JavaDoc getter as a read-only COM property, so the
    Python surface uses ``@property`` accessors.
    """

    # IRPImageMap method parity checklist:
    # [x] interface_name                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] is_guid                       [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] name                          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] picture_file_name             [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] points                        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] shape                         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] target                        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [inherited] irp_model_element methods (covered by irp_model_element checklist)
    # No deprecated IRPImageMap methods.

    @property
    def interface_name(self) -> str:
        """Returns the interface name of this image map.

        Returns:
            The interface name of this image map.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPImageMap::getInterfaceName()
        """
        return str(self.get_com_property(self._com, "interfaceName"))

    @property
    def is_guid(self) -> int:
        """Returns whether this image map uses a GUID.

        Returns:
            1 if this image map uses a GUID, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPImageMap::getIsGUID()
        """
        return int(self.get_com_property(self._com, "isGUID"))

    @property  # type: ignore[misc]  # COM exposes name read-only on IRPImageMap; the base wrapper declares a setter.
    def name(self) -> str:
        """Returns the name of this image map.

        Returns:
            The name of this image map.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPImageMap::getName()
        """
        return str(self.get_com_property(self._com, "name"))

    @property
    def picture_file_name(self) -> str:
        """Returns the picture file name of this image map.

        Returns:
            The picture file name of this image map.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPImageMap::getPictureFileName()
        """
        return str(self.get_com_property(self._com, "pictureFileName"))

    @property
    def points(self) -> str:
        """Returns the points of this image map.

        Returns:
            The points of this image map.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPImageMap::getPoints()
        """
        return str(self.get_com_property(self._com, "points"))

    @property
    def shape(self) -> str:
        """Returns the shape of this image map.

        Returns:
            The shape of this image map.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPImageMap::getShape()
        """
        return str(self.get_com_property(self._com, "shape"))

    @property
    def target(self) -> str:
        """Returns the target of this image map.

        Returns:
            The target of this image map.

        Raises:
            RhapsodyRuntimeException: If the operation fails.

        Reference:
            com.telelogic.rhapsody.core.IRPImageMap::getTarget()
        """
        return str(self.get_com_property(self._com, "target"))


IRPModelElement.register_wrapper("ImageMap", IRPImageMap)
