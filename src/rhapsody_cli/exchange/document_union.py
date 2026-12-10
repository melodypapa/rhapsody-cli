"""Union of several exchange documents into one (multi-file import).

Elements with the same (type, name) in the same container position are merged
field-by-field; a field set by several files with different values is a
conflict — nothing is given precedence and nothing is dropped. All conflicts
are collected with file attribution; the caller reports them and aborts the
import when any exist, so a conflict never reaches the importer.

SWR_XCH_001: Import Command (multi-file union)
"""

from typing import Dict, List, Tuple, TypedDict, cast

from rhapsody_cli.exchange.schema import ExchangeSchema

# List-of-dict fields whose entries are matched by an identity key inside each entry.
_IDENTITY_LIST_KEY: Dict[str, str] = {"arguments": "name", "literals": "name", "graphics": "model_element"}
# List-of-string fields merged as an order-preserving set (never a conflict).
_SET_LIST_KEYS = frozenset({"stereotypes", "provided_interfaces", "required_interfaces", "elements", "scope"})


class UnionConflict(TypedDict):
    """One conflicting field definition, attributed to both source files."""

    context: str
    field: str
    first_source: str
    first_value: object
    second_source: str
    second_value: object


class DocumentUnion:
    """Union several validated exchange documents into one.

    Input is a list of ``(source_label, document)`` pairs; the label names the
    file in conflict reports. ``conflicts`` accumulates across the whole union
    — the caller renders them and aborts when non-empty. Union results are
    order-independent: the same inputs in any order produce the same union or
    the same conflicts, because no rule ever prefers one file over another.
    """

    def __init__(self) -> None:
        self.conflicts: List[UnionConflict] = []
        self.overlaps: int = 0

    def merge(self, documents: List[Tuple[str, Dict[str, object]]]) -> Dict[str, object]:
        """Return the union document of one or more validated documents."""
        if not documents:
            raise ValueError("no documents to union")
        union = documents[0][1]
        base_source = documents[0][0]
        for source, document in documents[1:]:
            union = self._union_documents(union, document, base_source, source, "<document>")
        return union

    def _union_documents(self, first: Dict[str, object], second: Dict[str, object], first_source: str, second_source: str, context: str) -> Dict[str, object]:
        """Merge two element documents field-by-field (``second`` fills gaps)."""
        union = dict(first)
        for key, second_value in second.items():
            if key not in first:
                union[key] = second_value
                continue
            union[key] = self._merge_field(key, first[key], second_value, first_source, second_source, context)
        return union

    def _merge_field(self, key: str, first_value: object, second_value: object, first_source: str, second_source: str, context: str) -> object:
        """Merge one field present in both documents.

        ``rhapsody-model`` (the document root) and ``children`` (any container)
        are the same shape — a list of element specs merged by (type, name).
        """
        if key in (ExchangeSchema.CHILDREN_KEY, ExchangeSchema.RHAPSODY_MODEL_KEY):
            return self._merge_children(first_value, second_value, first_source, second_source)
        if key in _IDENTITY_LIST_KEY:
            return self._merge_identity_list(key, first_value, second_value, first_source, second_source)
        if key in _SET_LIST_KEYS:
            return self._merge_set_list(first_value, second_value)
        if key == ExchangeSchema.TAGS_KEY:
            return self._merge_tags(first_value, second_value, first_source, second_source)
        if first_value == second_value:
            return first_value
        self._record_conflict(context, key, first_value, second_value, first_source, second_source)
        return first_value  # placeholder: the caller aborts while conflicts exist

    def _merge_children(self, first_value: object, second_value: object, first_source: str, second_source: str) -> List[Dict[str, object]]:
        """Merge ``children`` lists by (type, name); unmatched entries append."""
        union = list(cast(List[Dict[str, object]], first_value))
        positions: Dict[Tuple[str, str], int] = {}
        for index, child in enumerate(union):
            positions[self._child_identity(child)] = index
        for child in cast(List[Dict[str, object]], second_value):
            identity = self._child_identity(child)
            if identity in positions:
                position = positions[identity]
                self.overlaps += 1
                context = f"{identity[0]} '{identity[1]}'"
                union[position] = self._union_documents(union[position], child, first_source, second_source, context)
            else:
                positions[identity] = len(union)
                union.append(child)
        return union

    @staticmethod
    def _child_identity(child: Dict[str, object]) -> Tuple[str, str]:
        """Return the ``(type, name)`` identity key used to match union documents and children."""
        return (cast(str, child.get(ExchangeSchema.TYPE_KEY)), cast(str, child.get(ExchangeSchema.NAME_KEY)))

    def _merge_identity_list(self, key: str, first_value: object, second_value: object, first_source: str, second_source: str) -> List[Dict[str, object]]:
        """Merge list-of-dict fields entry-wise by the field's identity key."""
        identity_key = _IDENTITY_LIST_KEY[key]
        union = list(cast(List[Dict[str, object]], first_value))
        positions: Dict[object, int] = {}
        for index, item in enumerate(union):
            positions[item.get(identity_key)] = index
        for item in cast(List[Dict[str, object]], second_value):
            identity = item.get(identity_key)
            if identity in positions:
                position = positions[identity]
                self.overlaps += 1
                union[position] = self._union_documents(union[position], item, first_source, second_source, context=f"'{identity}'")
            else:
                positions[identity] = len(union)
                union.append(item)
        return union

    @staticmethod
    def _merge_set_list(first_value: object, second_value: object) -> List[object]:
        """Merge list-of-string fields as an order-preserving set."""
        union = list(cast(List[object], first_value))
        for item in cast(List[object], second_value):
            if item not in union:
                union.append(item)
        return union

    def _merge_tags(self, first_value: object, second_value: object, first_source: str, second_source: str) -> Dict[str, object]:
        """Merge ``tags`` per key; differing values for one key are conflicts."""
        union = dict(cast(Dict[str, object], first_value))
        for key, value in cast(Dict[str, object], second_value).items():
            if key not in union:
                union[key] = value
            elif union[key] != value:
                self._record_conflict("<tags>", f"tag '{key}'", union[key], value, first_source, second_source)
        return union

    def _record_conflict(self, context: str, field: str, first_value: object, second_value: object, first_source: str, second_source: str) -> None:
        # Normalize by source label so the record (and its rendered message) is
        # identical regardless of which file came first in the merge order.
        if second_source < first_source:
            first_source, second_source = second_source, first_source
            first_value, second_value = second_value, first_value
        self.conflicts.append(
            UnionConflict(
                context=context,
                field=field,
                first_source=first_source,
                first_value=first_value,
                second_source=second_source,
                second_value=second_value,
            )
        )
