"""Tests for DocumentUnion — multi-file exchange document union.

UTS_XCH_00110: union fills fields missing from the first document
UTS_XCH_00111: identical values are kept once
UTS_XCH_00112: differing values are conflicts with file attribution
UTS_XCH_00113: children merge recursively by (type, name)
UTS_XCH_00114: arguments merge by name; graphics merge by model_element
UTS_XCH_00115: list-of-strings fields merge as order-preserving sets
UTS_XCH_00116: tags merge per key with the conflict rule
UTS_XCH_00117: union is order-independent (same inputs, any order)
UTS_XCH_00118: overlaps counts merged pairs; single document passes through
"""

from typing import Dict, List, Tuple, cast

from rhapsody_cli.exchange.document_union import DocumentUnion, UnionConflict


def _doc(*specs: Dict[str, object]) -> Dict[str, object]:
    return {"version": 3, "project": "P", "rhapsody-model": list(specs)}


def _cls(name: str, **fields: object) -> Dict[str, object]:
    fields.update({"name": name, "type": "Class"})
    return fields


class TestUnionFillAndKeep:
    """UTS_XCH_00110/00111/00118: gap-fill, identical keep, passthrough."""

    def test_later_file_fills_field_missing_from_first(self) -> None:
        unioner = DocumentUnion()
        union = unioner.merge([("a.yaml", _doc(_cls("X", visibility="public"))), ("b.yaml", _doc(_cls("X", multiplicity="1")))])
        specs = cast(List[Dict[str, object]], union["rhapsody-model"])
        assert specs[0]["visibility"] == "public"
        assert specs[0]["multiplicity"] == "1"
        assert unioner.conflicts == []

    def test_identical_values_kept_once(self) -> None:
        unioner = DocumentUnion()
        union = unioner.merge([("a.yaml", _doc(_cls("X", visibility="public"))), ("b.yaml", _doc(_cls("X", visibility="public")))])
        specs = cast(List[Dict[str, object]], union["rhapsody-model"])
        assert specs[0]["visibility"] == "public"
        assert unioner.conflicts == []

    def test_single_document_passes_through_and_counts_no_overlaps(self) -> None:
        unioner = DocumentUnion()
        union = unioner.merge([("a.yaml", _doc(_cls("X")))])
        assert unioner.overlaps == 0
        assert union["rhapsody-model"] == [_cls("X")]


class TestUnionConflicts:
    """UTS_XCH_00112: conflicts are collected with file attribution."""

    def test_conflicting_scalar_is_collected_not_resolved(self) -> None:
        unioner = DocumentUnion()
        unioner.merge([("a.yaml", _doc(_cls("X", multiplicity="1"))), ("b.yaml", _doc(_cls("X", multiplicity="0..*")))])
        assert len(unioner.conflicts) == 1
        conflict = unioner.conflicts[0]
        assert conflict["field"] == "multiplicity"
        assert {conflict["first_source"], conflict["second_source"]} == {"a.yaml", "b.yaml"}
        assert conflict["first_value"] == "1"
        assert conflict["second_value"] == "0..*"

    def test_all_conflicts_across_files_are_collected(self) -> None:
        unioner = DocumentUnion()
        unioner.merge(
            [
                ("a.yaml", _doc(_cls("X", visibility="public", multiplicity="1"))),
                ("b.yaml", _doc(_cls("X", visibility="private", multiplicity="0..*"))),
            ]
        )
        assert len(unioner.conflicts) == 2

    def test_elements_only_in_one_file_never_conflict(self) -> None:
        unioner = DocumentUnion()
        union = unioner.merge([("a.yaml", _doc(_cls("X"))), ("b.yaml", _doc(_cls("Y")))])
        specs = cast(List[Dict[str, object]], union["rhapsody-model"])
        assert [spec["name"] for spec in specs] == ["X", "Y"]
        assert unioner.conflicts == []


class TestUnionChildrenAndIdentityLists:
    """UTS_XCH_00113/00114: recursion and identity-keyed list merges."""

    def test_children_merge_recursively_by_type_and_name(self) -> None:
        unioner = DocumentUnion()
        first = _doc({"name": "P", "type": "Package", "children": [_cls("X", visibility="public")]})
        second = _doc({"name": "P", "type": "Package", "children": [_cls("X", multiplicity="1"), _cls("Y")]})
        union = unioner.merge([("a.yaml", first), ("b.yaml", second)])
        packages = cast(List[Dict[str, object]], union["rhapsody-model"])
        children = cast(List[Dict[str, object]], packages[0]["children"])
        assert [child["name"] for child in children] == ["X", "Y"]
        assert children[0]["visibility"] == "public"
        assert children[0]["multiplicity"] == "1"
        assert unioner.overlaps == 2  # the Package and its Class X

    def test_arguments_merge_by_name(self) -> None:
        unioner = DocumentUnion()
        first = _doc({"name": "op", "type": "Operation", "arguments": [{"name": "speed", "type": "Argument", "direction": "in"}]})
        second = _doc({"name": "op", "type": "Operation", "arguments": [{"name": "speed", "type": "Argument", "data_type": "int"}]})
        union = unioner.merge([("a.yaml", first), ("b.yaml", second)])
        operations = cast(List[Dict[str, object]], union["rhapsody-model"])
        arguments = cast(List[Dict[str, object]], operations[0]["arguments"])
        assert arguments[0]["direction"] == "in"
        assert arguments[0]["data_type"] == "int"

    def test_graphics_merge_by_model_element(self) -> None:
        unioner = DocumentUnion()
        graphic_a = {"type": "IRPGraphNode", "model_element": "P::X", "geometry": {"x": 1, "y": 2, "width": 3, "height": 4}}
        graphic_b = {"type": "IRPGraphNode", "model_element": "P::Y"}
        first = _doc({"name": "D", "type": "ObjectModelDiagram", "graphics": [graphic_a]})
        second = _doc({"name": "D", "type": "ObjectModelDiagram", "graphics": [graphic_b]})
        union = unioner.merge([("a.yaml", first), ("b.yaml", second)])
        diagrams = cast(List[Dict[str, object]], union["rhapsody-model"])
        graphics = cast(List[Dict[str, object]], diagrams[0]["graphics"])
        assert len(graphics) == 2

    def test_conflicting_geometry_is_a_conflict(self) -> None:
        unioner = DocumentUnion()
        first = _doc({"name": "D", "type": "ObjectModelDiagram", "graphics": [{"type": "IRPGraphNode", "model_element": "P::X", "geometry": {"x": 1, "y": 2, "width": 3, "height": 4}}]})
        second = _doc({"name": "D", "type": "ObjectModelDiagram", "graphics": [{"type": "IRPGraphNode", "model_element": "P::X", "geometry": {"x": 9, "y": 9, "width": 3, "height": 4}}]})
        unioner.merge([("a.yaml", first), ("b.yaml", second)])
        assert len(unioner.conflicts) == 1
        assert unioner.conflicts[0]["field"] == "geometry"


class TestUnionListsAndTags:
    """UTS_XCH_00115/00116: set-lists and tags."""

    def test_stereotypes_merge_as_set(self) -> None:
        unioner = DocumentUnion()
        union = unioner.merge([("a.yaml", _doc(_cls("X", **{"stereotypes": ["Interface"]}))), ("b.yaml", _doc(_cls("X", **{"stereotypes": ["Interface", "ExampleStereotype"]})))])
        specs = cast(List[Dict[str, object]], union["rhapsody-model"])
        assert specs[0]["stereotypes"] == ["Interface", "ExampleStereotype"]

    def test_tags_conflict_on_different_values(self) -> None:
        unioner = DocumentUnion()
        unioner.merge([("a.yaml", _doc(_cls("X", **{"tags": {"status": "draft"}}))), ("b.yaml", _doc(_cls("X", **{"tags": {"status": "final"}})))])
        assert len(unioner.conflicts) == 1
        assert unioner.conflicts[0]["field"] == "tag 'status'"


class TestUnionOrderIndependence:
    """UTS_XCH_00117: same inputs in any order produce the same conflicts."""

    def test_conflicts_are_order_independent(self) -> None:
        first = _doc(_cls("X", multiplicity="1"))
        second = _doc(_cls("X", multiplicity="0..*"))
        forward = DocumentUnion()
        forward.merge([("a.yaml", first), ("b.yaml", second)])
        reverse = DocumentUnion()
        reverse.merge([("b.yaml", second), ("a.yaml", first)])

        def key(conflict: UnionConflict) -> Tuple[object, ...]:
            return (conflict["field"], conflict["first_value"], conflict["second_value"], conflict["first_source"], conflict["second_source"])

        assert sorted(map(key, forward.conflicts)) == sorted(map(key, reverse.conflicts))
