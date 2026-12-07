"""IRPSearchQuery wrapper (canonical Java-interface module)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_collection import IRPCollection
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_model_element import IRPModelElement
from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_layout import IRPTableLayout

if TYPE_CHECKING:
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_diagram import IRPDiagram
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_matrix_view import IRPMatrixView
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_package import IRPPackage
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_stereotype import IRPStereotype
    from rhapsody_cli.models.com.telelogic.rhapsody.core.irp_table_view import IRPTableView


class IRPSearchQuery(IRPModelElement):
    """Wraps ``IRPSearchQuery``: search criteria objects used by IRPSearchManager."""

    # IRPSearchQuery method parity checklist:
    # [x] interface_name                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_diagram_to_views_list          [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_filter_element_type            [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] add_filter_search_in_field         [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_filter_stereotype              [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_filter_sub_query               [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_matrix_to_views_list           [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_search_scope                   [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] add_table_to_views_list            [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_element_types           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] get_filter_reference_include_referenced_elements_in_search_results [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_reference_name_of_referenced_elements [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_reference_number_of_references [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_reference_quantity_operator [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_reference_relation_kind [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_reference_stereotype_of_referenced_elements [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_reference_type_of_referenced_elements [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_search_in_fields        [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_stereotypes             [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_sub_queries             [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_sub_query_use_with_not_operator [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_tag_find_as             [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_tag_match_case          [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_tag_match_whole_word    [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_tag_name                [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_filter_tag_value               [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_search_scope_elements          [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_view                           [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] get_view_count                     [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] load_from_query                    [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] remove_filter_element_types        [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] remove_filter_references           [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] remove_filter_search_in_fields     [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] remove_filter_stereotypes          [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] remove_filter_sub_queries          [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] remove_filter_sub_query            [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] remove_filter_tag                  [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] remove_search_scope_element        [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] remove_view                        [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] reset_search_scope                 [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] save_as_query                      [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] set_filter_reference               [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] set_filter_tag                     [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] filter_sub_queries_operator        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] filter_tag_local_only              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] filter_units_only                  [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] filter_unresolved_kind             [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] include_descendants                [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] match_case                         [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] match_specified_criteria           [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] match_whole_word                   [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] search_find_as_option              [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] search_scope_object                [x] impl  [x] docstring  [x] unit test  [ ] integration test
    # [x] search_text                        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] view_include_model_elements        [x] impl  [x] docstring  [x] unit test  [x] integration test
    # [x] views_to_search                    [x] impl  [x] docstring  [x] unit test  [x] integration test

    @property
    def interface_name(self) -> str:
        """Returns the interface name of this search query.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getInterfaceName()
        """
        return str(self.get_com_property(self._com, "interfaceName"))

    def add_diagram_to_views_list(self, view: IRPDiagram) -> int:
        """Adds the specified diagram to the list of views to be searched for
        the search text.

        Args:
            view: The diagram to add to the list of views to search.

        Returns:
            int: The location of the new item in the list of views.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::addDiagramToViewsList(com.telelogic.rhapsody.core.IRPDiagram view)
        """
        return int(self.call_com(lambda: self._com.AddDiagramToViewsList(view._com)))

    def add_filter_element_type(self, element_type: str) -> None:
        """Adds an element type to the list of element types that the search
        should be applied to.

        Args:
            element_type: The element type to add to the list of element types
                to search.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::addFilterElementType(java.lang.String elementType)
        """
        self.call_com(lambda: self._com.AddFilterElementType(element_type))

    def add_filter_search_in_field(self, search_in_field: str) -> None:
        """Adds an element field to the list of element fields that the search
        should be applied to, for example, element name or element description.

        Args:
            search_in_field: The element field to add to the list of element
                fields to search.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::addFilterSearchInField(java.lang.String searchInField)
        """
        self.call_com(lambda: self._com.AddFilterSearchInField(search_in_field))

    def add_filter_stereotype(self, stereotype: IRPStereotype) -> None:
        """Specifies that the search should be limited to model elements with a
        specific stereotype applied to them.

        Args:
            stereotype: The stereotype to use as a search criterion. Use null to
                search for model elements that do not have any stereotypes
                applied to them.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::addFilterStereotype(com.telelogic.rhapsody.core.IRPStereotype stereotype)
        """
        self.call_com(lambda: self._com.AddFilterStereotype(stereotype._com))

    def add_filter_sub_query(self, sub_query: IRPTableLayout, use_with_not_operator: int) -> None:
        """Adds a subquery to the list of subqueries specified for the search.

        Args:
            sub_query: The subquery to add for the search.
            use_with_not_operator: Use 1 if you want the NOT operator to be used
                for the specified subquery, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::addFilterSubQuery(com.telelogic.rhapsody.core.IRPTableLayout subQuery, int useWithNotOperator)
        """
        self.call_com(lambda: self._com.AddFilterSubQuery(sub_query._com, use_with_not_operator))

    def add_matrix_to_views_list(self, view: IRPMatrixView) -> int:
        """Adds the specified matrix to the list of views to be searched for
        the search text.

        Args:
            view: The matrix to add to the list of views to search.

        Returns:
            int: The location of the new item in the list of views.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::addMatrixToViewsList(com.telelogic.rhapsody.core.IRPMatrixView view)
        """
        return int(self.call_com(lambda: self._com.AddMatrixToViewsList(view._com)))

    def add_search_scope(self, scope_element: IRPModelElement) -> None:
        """Adds an element to the scope for the search.

        Args:
            scope_element: Model element that represents a part of the model
                that should be searched, for example, a specific package.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::addSearchScope(com.telelogic.rhapsody.core.IRPModelElement scopeElement)
        """
        self.call_com(lambda: self._com.AddSearchScope(scope_element._com))

    def add_table_to_views_list(self, view: IRPTableView) -> int:
        """Adds the specified table to the list of views to be searched for
        the search text.

        Args:
            view: The table to add to the list of views to search.

        Returns:
            int: The location of the new item in the list of views.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::addTableToViewsList(com.telelogic.rhapsody.core.IRPTableView view)
        """
        return int(self.call_com(lambda: self._com.AddTableToViewsList(view._com)))

    def get_filter_element_types(self) -> IRPCollection:
        """Returns the element types that are to be searched for the search text.

        Returns:
            IRPCollection: The element types that are to be searched.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterElementTypes()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetFilterElementTypes()))

    def get_filter_reference_include_referenced_elements_in_search_results(self) -> int:
        """Checks whether the reference search criterion specified that the
        referenced elements should also be displayed in the search results.

        Returns:
            int: 1 if the referenced elements should be displayed in the search
            results, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterReferenceIncludeReferencedElementsInSearchResults()
        """
        return int(self.call_com(lambda: self._com.GetFilterReferenceIncludeReferencedElementsInSearchResults()))

    def get_filter_reference_name_of_referenced_elements(self) -> str:
        """Returns the model element name that was specified for the reference
        criterion that was defined.

        Returns:
            str: The model element name specified for the reference criterion.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterReferenceNameOfReferencedElements()
        """
        return str(self.call_com(lambda: self._com.GetFilterReferenceNameOfReferencedElements()))

    def get_filter_reference_number_of_references(self) -> int:
        """Returns the number of references that was specified as a search
        criterion.

        Returns:
            int: The number of references that was specified as a search
            criterion.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterReferenceNumberOfReferences()
        """
        return int(self.call_com(lambda: self._com.GetFilterReferenceNumberOfReferences()))

    def get_filter_reference_quantity_operator(self) -> str:
        """Returns a value indicating whether the reference criterion was an
        exact number of references, less than that number, or more than that
        number.

        Returns:
            str: Value indicating the quantity operator for the reference
            criterion.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterReferenceQuantityOperator()
        """
        return str(self.call_com(lambda: self._com.GetFilterReferenceQuantityOperator()))

    def get_filter_reference_relation_kind(self) -> str:
        """Returns the type of reference used in the search criterion, for
        example, aggregates or incoming relations.

        Returns:
            str: The type of reference used in the search criterion.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterReferenceRelationKind()
        """
        return str(self.call_com(lambda: self._com.GetFilterReferenceRelationKind()))

    def get_filter_reference_stereotype_of_referenced_elements(self) -> str:
        """Returns the stereotype that was specified for the reference criterion
        that was defined.

        Returns:
            str: The stereotype specified for the reference criterion.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterReferenceStereotypeOfReferencedElements()
        """
        return str(self.call_com(lambda: self._com.GetFilterReferenceStereotypeOfReferencedElements()))

    def get_filter_reference_type_of_referenced_elements(self) -> str:
        """Returns the model element type that was specified for the reference
        criterion that was defined.

        Returns:
            str: The model element type specified for the reference criterion.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterReferenceTypeOfReferencedElements()
        """
        return str(self.call_com(lambda: self._com.GetFilterReferenceTypeOfReferencedElements()))

    def get_filter_search_in_fields(self) -> IRPCollection:
        """Returns the list of element fields that the search is to be applied
        to.

        Returns:
            IRPCollection: The list of element fields that the search is to be
            applied to.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterSearchInFields()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetFilterSearchInFields()))

    def get_filter_stereotypes(self) -> IRPCollection:
        """Returns the names of the stereotypes that were specified as search
        criteria.

        Returns:
            IRPCollection: The names of the stereotypes specified as search
            criteria.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterStereotypes()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetFilterStereotypes()))

    def get_filter_sub_queries(self) -> IRPCollection:
        """Returns the subqueries that were specified for the search.

        Returns:
            IRPCollection: The subqueries that were specified for the search.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterSubQueries()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetFilterSubQueries()))

    def get_filter_sub_query_use_with_not_operator(self, sub_query: IRPTableLayout) -> int:
        """Checks whether the NOT operator was specified for the specified
        subquery.

        Args:
            sub_query: The subquery to be checked.

        Returns:
            int: 1 if the NOT operator was specified for the subquery, 0
            otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterSubQueryUseWithNotOperator(com.telelogic.rhapsody.core.IRPTableLayout subQuery)
        """
        return int(self.call_com(lambda: self._com.GetFilterSubQueryUseWithNotOperator(sub_query._com)))

    def get_filter_tag_find_as(self) -> str:
        """Returns the type of search that was specified for the tag name and
        tag value search criteria.

        Returns:
            str: The type of search specified for the tag criteria - regular
            text, wildcard, regular expression, or empty string.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterTagFindAs()
        """
        return str(self.call_com(lambda: self._com.GetFilterTagFindAs()))

    def get_filter_tag_match_case(self) -> int:
        """Checks whether an exact match was specified for the tag name and tag
        value search criteria, in terms of upper and lower case.

        Returns:
            int: 1 if an exact match was specified in terms of upper and lower
            case, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterTagMatchCase()
        """
        return int(self.call_com(lambda: self._com.GetFilterTagMatchCase()))

    def get_filter_tag_match_whole_word(self) -> int:
        """Checks whether a whole word match was specified for the tag name and
        tag value search criteria.

        Returns:
            int: 1 if whole word match was specified for the tag criteria, 0
            otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterTagMatchWholeWord()
        """
        return int(self.call_com(lambda: self._com.GetFilterTagMatchWholeWord()))

    def get_filter_tag_name(self) -> str:
        """Returns the tag name specified as a criterion for the search.

        Returns:
            str: The tag name specified as a criterion for the search.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterTagName()
        """
        return str(self.call_com(lambda: self._com.GetFilterTagName()))

    def get_filter_tag_value(self) -> str:
        """Returns the tag value specified as a criterion for the search.

        Returns:
            str: The tag value specified as a criterion for the search.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterTagValue()
        """
        return str(self.call_com(lambda: self._com.GetFilterTagValue()))

    def get_search_scope_elements(self) -> IRPCollection:
        """Returns a collection of the model elements that constitute the scope
        for the search.

        Returns:
            IRPCollection: The model elements that constitute the scope for the
            search.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getSearchScopeElements()
        """
        return IRPCollection(self.call_com(lambda: self._com.GetSearchScopeElements()))

    def get_view(self, index: int) -> IRPModelElement | None:
        """Retrieves the specified item from the list of tables, matrices, and
        diagrams that are to be searched.

        Args:
            index: The index of the view to retrieve. The index of the first
                view in the list is 0.

        Returns:
            IRPModelElement | None: The specified item from the list of views to be searched.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getView(int Index)
        """
        return self.wrap(self.call_com(lambda: self._com.GetView(index)))

    def get_view_count(self) -> int:
        """Returns the number of views in the list of views that are to be
        searched.

        Returns:
            int: The number of views in the list of views to be searched.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getViewCount()
        """
        return int(self.call_com(lambda: self._com.GetViewCount()))

    def load_from_query(self, query: IRPTableLayout) -> None:
        """Loads the settings from the specified query into the search query
        object.

        Args:
            query: The query element whose settings should be loaded into the
                search query object.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::loadFromQuery(com.telelogic.rhapsody.core.IRPTableLayout query)
        """
        self.call_com(lambda: self._com.LoadFromQuery(query._com))

    def remove_filter_element_types(self) -> None:
        """Removes any element type filters that you defined to limit the search
        to certain element types.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::removeFilterElementTypes()
        """
        self.call_com(lambda: self._com.RemoveFilterElementTypes())

    def remove_filter_references(self) -> None:
        """Removes reference search criterion that was defined for the search
        query.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::removeFilterReferences()
        """
        self.call_com(lambda: self._com.RemoveFilterReferences())

    def remove_filter_search_in_fields(self) -> None:
        """Removes any element field filters that you defined to limit the
        search to certain element fields.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::removeFilterSearchInFields()
        """
        self.call_com(lambda: self._com.RemoveFilterSearchInFields())

    def remove_filter_stereotypes(self) -> None:
        """Removes any stereotype filter that was defined to limit the search to
        model elements that have certain stereotypes applied to them.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::removeFilterStereotypes()
        """
        self.call_com(lambda: self._com.RemoveFilterStereotypes())

    def remove_filter_sub_queries(self) -> None:
        """Removes the subquery criteria that were specified for the search.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::removeFilterSubQueries()
        """
        self.call_com(lambda: self._com.RemoveFilterSubQueries())

    def remove_filter_sub_query(self, sub_query: IRPTableLayout) -> int:
        """Removes the specified subquery from the search.

        Args:
            sub_query: The subquery that should be removed from the list of
                subqueries for the search.

        Returns:
            int: Result code indicating success or failure.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::removeFilterSubQuery(com.telelogic.rhapsody.core.IRPTableLayout subQuery)
        """
        return int(self.call_com(lambda: self._com.RemoveFilterSubQuery(sub_query._com)))

    def remove_filter_tag(self) -> None:
        """Removes the tag name and tag value criteria that were defined for
        the search query.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::removeFilterTag()
        """
        self.call_com(lambda: self._com.RemoveFilterTag())

    def remove_search_scope_element(self, scope_element: IRPModelElement) -> int:
        """Removes the specified model element from the scope for the search.

        Args:
            scope_element: The model element that should be removed from the
                scope of the search.

        Returns:
            int: Result code indicating success or failure.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::removeSearchScopeElement(com.telelogic.rhapsody.core.IRPModelElement scopeElement)
        """
        return int(self.call_com(lambda: self._com.RemoveSearchScopeElement(scope_element._com)))

    def remove_view(self, index: int) -> None:
        """Removes the specified view from the list of views to be searched for
        the search text.

        Args:
            index: The index of the view in the list of views to search.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::removeView(int Index)
        """
        self.call_com(lambda: self._com.RemoveView(index))

    def reset_search_scope(self) -> None:
        """Resets the search scope to include the entire project, or all
        projects if multiple projects are open.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::resetSearchScope()
        """
        self.call_com(lambda: self._com.ResetSearchScope())

    def save_as_query(self, query_owner: IRPPackage) -> IRPTableLayout:
        """Saves the search query object that you defined as a query in your
        model.

        Args:
            query_owner: The model element under which the new query should be
                created.

        Returns:
            IRPTableLayout: The new query element that was created.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::saveAsQuery(com.telelogic.rhapsody.core.IRPPackage queryOwner)
        """
        return IRPTableLayout(self.call_com(lambda: self._com.SaveAsQuery(query_owner._com)))

    def set_filter_reference(
        self,
        quantity_operator: str,
        number_of_references: int,
        relation_kind: str,
        type_of_referenced_elements: str,
        stereotype_of_referenced_elements: str,
        name_of_referenced_elements: str,
        include_referenced_elements_in_search_results: int,
    ) -> None:
        """Sets criteria for the search based on an element's references.

        Args:
            quantity_operator: Specifies whether the criterion should be exactly
                that number of references, less than, or more than.
            number_of_references: The number of references that should be used as
                a search criterion.
            relation_kind: The type of references to use as a search criterion,
                for example, aggregates or incoming relations.
            type_of_referenced_elements: Model element type to further limit the
                reference criterion.
            stereotype_of_referenced_elements: Limit to references to elements with
                a specific stereotype.
            name_of_referenced_elements: Limit to references to elements with a
                specific name.
            include_referenced_elements_in_search_results: Use 1 to display
                referenced elements in search results, 0 otherwise.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setFilterReference(
                java.lang.String quantityOperator, int numberOfReferences,
                java.lang.String relationKind,
                java.lang.String typeOfReferencedElements,
                java.lang.String stereotypeOfReferencedElements,
                java.lang.String nameOfReferencedElements,
                int includeReferencedElementsInSearchResults)
        """
        self.call_com(
            lambda: self._com.SetFilterReference(
                quantity_operator,
                number_of_references,
                relation_kind,
                type_of_referenced_elements,
                stereotype_of_referenced_elements,
                name_of_referenced_elements,
                include_referenced_elements_in_search_results,
            )
        )

    def set_filter_tag(self, tag_name: str, tag_value: str, match_case: int, match_whole_word: int, find_as: str) -> None:
        """Sets tag name and tag value criteria for the search query.

        Args:
            tag_name: The text to use for the tag name criterion.
            tag_value: The text to use for the tag value criterion.
            match_case: Use 1 to require an exact match in terms of upper and
                lower case, 0 otherwise.
            match_whole_word: Use 1 to require a whole word match, 0 otherwise.
            find_as: Use one of the constants defined in SearchFindAsEnum to
                indicate the type of search.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setFilterTag(java.lang.String tagName, java.lang.String tagValue, int matchCase, int matchWholeWord, char findAs)
        """
        self.call_com(lambda: self._com.SetFilterTag(tag_name, tag_value, match_case, match_whole_word, find_as))

    @property
    def filter_sub_queries_operator(self) -> str:
        """Returns indication of how the specified subqueries are to be combined
        in the search.

        Returns:
            str: Indication of how the subqueries are to be combined - one of
            the constants defined in IRPSearchQuery.SubQueriesOperator.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterSubQueriesOperator()
        """
        return str(self.get_com_property(self._com, "filterSubQueriesOperator"))

    @filter_sub_queries_operator.setter
    def filter_sub_queries_operator(self, value: str) -> None:
        """Specifies how the various subqueries specified should be combined -
        as an AND operation or an OR operation.

        Args:
            filter_sub_queries_operator: Use one of the constants defined in
                IRPSearchQuery.SubQueriesOperator to indicate how the specified
                subqueries should be combined.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setFilterSubQueriesOperator(java.lang.String filterSubQueriesOperator)
        """
        self.set_com_property(self._com, "filterSubQueriesOperator", value)

    @property
    def filter_tag_local_only(self) -> int:
        """Checks whether the tag criterion set for a search is limited to only
        local tags.

        Returns:
            int: 1 if the tag criterion is limited to local tags only, 0
            otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterTagLocalOnly()
        """
        return int(self.get_com_property(self._com, "FilterTagLocalOnly"))

    @filter_tag_local_only.setter
    def filter_tag_local_only(self, value: int) -> None:
        """Specifies whether the tag criterion for a search should be limited to
        only local tags.

        Args:
            filter_tag_local_only: Use 1 to specify that the tag criterion should
                be limited to only local tags, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setFilterTagLocalOnly(int filterTagLocalOnly)
        """
        self.set_com_property(self._com, "FilterTagLocalOnly", value)

    @property
    def filter_units_only(self) -> int:
        """Checks whether the search is limited to model elements that are
        saved units.

        Returns:
            int: 1 if the search is limited to saved units, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterUnitsOnly()
        """
        return int(self.get_com_property(self._com, "filterUnitsOnly"))

    @filter_units_only.setter
    def filter_units_only(self, value: int) -> None:
        """Specifies whether the search should be limited to model elements that
        are saved units.

        Args:
            filter_units_only: Use 1 to specify that the search should be limited
                to model elements that are saved units, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setFilterUnitsOnly(int filterUnitsOnly)
        """
        self.set_com_property(self._com, "filterUnitsOnly", value)

    @property
    def filter_unresolved_kind(self) -> str:
        """Returns the method that was specified for handling unresolved
        elements in the search.

        Returns:
            str: The method specified for handling unresolved elements - one of
            the constants from IRPSearchQuery.UnresolvedKind.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getFilterUnresolvedKind()
        """
        return str(self.get_com_property(self._com, "filterUnresolvedKind"))

    @filter_unresolved_kind.setter
    def filter_unresolved_kind(self, value: str) -> None:
        """Specifies how unresolved elements should be handled in the search.

        Args:
            filter_unresolved_kind: How unresolved elements should be handled in
                the search. One of the constants from
                IRPSearchQuery.UnresolvedKind.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setFilterUnresolvedKind(java.lang.String filterUnresolvedKind)
        """
        self.set_com_property(self._com, "filterUnresolvedKind", value)

    @property
    def include_descendants(self) -> int:
        """Checks whether the scope of the search is to include the descendants
        of the elements specified for the scope.

        Returns:
            int: 1 if the scope of the search is to include descendants, 0
            otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getIncludeDescendants()
        """
        return int(self.get_com_property(self._com, "includeDescendants"))

    @include_descendants.setter
    def include_descendants(self, value: int) -> None:
        """Specifies whether the scope for the search should include the
        descendants of the elements specified for the scope.

        Args:
            include_descendants: Use 1 if you want the search scope to include
                the descendants of the specified elements, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setIncludeDescendants(int includeDescendants)
        """
        self.set_com_property(self._com, "includeDescendants", value)

    @property
    def match_case(self) -> int:
        """Checks whether an exact match was specified for the query in terms of
        upper and lower case.

        Returns:
            int: 1 if an exact match was specified in terms of upper and lower
            case, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getMatchCase()
        """
        return int(self.get_com_property(self._com, "matchCase"))

    @match_case.setter
    def match_case(self, value: int) -> None:
        """Specifies whether the search should require an exact match in terms
        of upper and lower case.

        Args:
            match_case: Use 1 to specify that an exact match is required in
                terms of upper and lower case, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setMatchCase(int matchCase)
        """
        self.set_com_property(self._com, "matchCase", value)

    @property
    def match_specified_criteria(self) -> int:
        """Checks whether the query is to return the model elements that match
        the criteria specified, or the model elements that do not match the
        criteria specified.

        Returns:
            int: 1 if the query is to return the model elements that match the
            criteria specified, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getMatchSpecifiedCriteria()
        """
        return int(self.get_com_property(self._com, "MatchSpecifiedCriteria"))

    @match_specified_criteria.setter
    def match_specified_criteria(self, value: int) -> None:
        """Specifies whether the query should return the model elements that
        match the criteria specified, or the model elements that do not match
        the criteria specified.

        Args:
            match_specified_criteria: Use 1 if you want the query to return the
                model elements that match the criteria specified, use 0
                otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setMatchSpecifiedCriteria(int matchSpecifiedCriteria)
        """
        self.set_com_property(self._com, "MatchSpecifiedCriteria", value)

    @property
    def match_whole_word(self) -> int:
        """Checks whether a whole word match was specified for the search.

        Returns:
            int: 1 if a whole word match was specified, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getMatchWholeWord()
        """
        return int(self.get_com_property(self._com, "matchWholeWord"))

    @match_whole_word.setter
    def match_whole_word(self, value: int) -> None:
        """Specifies whether the search should require whole word matches.

        Args:
            match_whole_word: Use 1 to specify that a whole word match is
                required, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setMatchWholeWord(int matchWholeWord)
        """
        self.set_com_property(self._com, "matchWholeWord", value)

    @property
    def search_find_as_option(self) -> str:
        """Returns the type of search that was specified for the search text -
        regular text, wildcard, regular expression, or empty string.

        Returns:
            str: The type of search specified for the search text - one of the
            constants defined in SearchFindAsEnum.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getSearchFindAsOption()
        """
        return str(self.get_com_property(self._com, "searchFindAsOption"))

    @search_find_as_option.setter
    def search_find_as_option(self, value: str) -> None:
        """Sets the type of search that should be used for the search text -
        regular text, wildcard, regular expression, or empty string.

        Args:
            search_find_as_option: Use one of the constants defined in
                SearchFindAsEnum to indicate the type of search.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setSearchFindAsOption(char searchFindAsOption)
        """
        self.set_com_property(self._com, "searchFindAsOption", value)

    @property
    def search_scope_object(self) -> IRPModelElement | None:
        """Returns the scope specified for the search.

        Deprecated. Use getSearchScopeElements instead, as Rhapsody now
        allows specifying a list of elements as the scope.

        Returns:
            IRPModelElement | None: The model element that constitutes the scope for the search.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getSearchScopeObject()
        """
        return self.wrap(self.get_com_property(self._com, "searchScopeObject"))

    @search_scope_object.setter
    def search_scope_object(self, value: IRPModelElement) -> None:
        """Sets the scope for the search.

        Deprecated. Use addSearchScope instead, as Rhapsody now allows
        specifying a list of elements as the scope.

        Args:
            search_scope_object: The model element to set as the scope for the
                search.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setSearchScopeObject(com.telelogic.rhapsody.core.IRPModelElement searchScopeObject)
        """
        self.set_com_property(self._com, "searchScopeObject", value)

    @property
    def search_text(self) -> str:
        """Returns the text that was specified as the text to search for.

        Returns:
            str: The text to search for.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getSearchText()
        """
        return str(self.get_com_property(self._com, "searchText"))

    @search_text.setter
    def search_text(self, value: str) -> None:
        """Specifies the text that should be searched for.

        Args:
            search_text: The text that should be searched for.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setSearchText(java.lang.String searchText)
        """
        self.set_com_property(self._com, "searchText", value)

    @property
    def view_include_model_elements(self) -> int:
        """Checks whether the query specifies that the search results should
        also include model elements that were found by the search but are not
        referenced in any of the views specified.

        Returns:
            int: 1 if the search results should also include model elements not
            referenced in any of the views, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getViewIncludeModelElements()
        """
        return int(self.get_com_property(self._com, "viewIncludeModelElements"))

    @view_include_model_elements.setter
    def view_include_model_elements(self, value: int) -> None:
        """Specifies whether the search results should also include model
        elements that were found by the search but are not referenced in any of
        the views specified.

        Args:
            view_include_model_elements: Use 1 to specify that the search results
                should also include model elements not referenced in any of the
                views, 0 otherwise.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setViewIncludeModelElements(int viewIncludeModelElements)
        """
        self.set_com_property(self._com, "viewIncludeModelElements", value)

    @property
    def views_to_search(self) -> str:
        """Returns indication of which views (diagrams, tables, and matrices)
        are supposed to be searched.

        Returns:
            str: Indication of which views are supposed to be searched - one of
            the constants defined in IRPSearchQuery.ViewsToSearch.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::getViewsToSearch()
        """
        return str(self.get_com_property(self._com, "ViewsToSearch"))

    @views_to_search.setter
    def views_to_search(self, value: str) -> None:
        """Specifies which views (tables, matrices, and diagrams) should be
        searched - all, none, all open, or just the views that were specified.

        Args:
            views_to_search: Use one of the constants defined in
                IRPSearchQuery.ViewsToSearch to indicate which views should be
                searched.

        Raises:
            RhapsodyRuntimeException: If an error occurs in the Rhapsody API.

        Reference:
            com.telelogic.rhapsody.core.IRPSearchQuery::setViewsToSearch(java.lang.String viewsToSearch)
        """
        self.set_com_property(self._com, "ViewsToSearch", value)
