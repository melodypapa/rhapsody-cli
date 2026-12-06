"""Unit tests for IRPImageMap."""

import pytest

from rhapsody_cli.models.com.telelogic.rhapsody.core import IRPImageMap
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from tests.unit.models.fakes import make_fake_element


class TestIRPImageMap:
    def test_is_registered(self) -> None:
        fake = make_fake_element("ImageMap", properties={"name": "im1"})

        assert isinstance(IRPModelElement.wrap(fake), IRPImageMap)

    def test_interface_name_reads_com_property(self) -> None:
        fake = make_fake_element("ImageMap", properties={"interfaceName": "IRPGraphNode"})

        assert IRPImageMap(fake).interface_name == "IRPGraphNode"
        fake.getInterfaceName.assert_not_called()

    def test_is_guid_reads_com_property(self) -> None:
        fake = make_fake_element("ImageMap", properties={"isGUID": 1})

        assert IRPImageMap(fake).is_guid == 1
        fake.getIsGUID.assert_not_called()

    def test_name_reads_com_property(self) -> None:
        fake = make_fake_element("ImageMap", properties={"name": "MapName"})

        assert IRPImageMap(fake).name == "MapName"
        fake.getName.assert_not_called()

    def test_name_is_read_only(self) -> None:
        fake = make_fake_element("ImageMap", properties={"name": "MapName"})

        attribute = "name"
        with pytest.raises(AttributeError):
            setattr(IRPImageMap(fake), attribute, "RenamedMap")

    def test_picture_file_name_reads_com_property(self) -> None:
        fake = make_fake_element("ImageMap", properties={"pictureFileName": "diagram.emf"})

        assert IRPImageMap(fake).picture_file_name == "diagram.emf"
        fake.getPictureFileName.assert_not_called()

    def test_points_reads_com_property(self) -> None:
        fake = make_fake_element("ImageMap", properties={"points": "20,20,80,50"})

        assert IRPImageMap(fake).points == "20,20,80,50"
        fake.getPoints.assert_not_called()

    def test_shape_reads_com_property(self) -> None:
        fake = make_fake_element("ImageMap", properties={"shape": "Rectangle"})

        assert IRPImageMap(fake).shape == "Rectangle"
        fake.getShape.assert_not_called()

    def test_target_reads_com_property(self) -> None:
        fake = make_fake_element("ImageMap", properties={"target": "NodeName"})

        assert IRPImageMap(fake).target == "NodeName"
        fake.getTarget.assert_not_called()
