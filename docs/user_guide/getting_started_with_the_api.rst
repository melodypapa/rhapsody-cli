Getting Started with the Rhapsody API
=====================================

A Python-first walkthrough of IBM's *Getting started with the Rational
Rhapsody API* tutorial (``docs/java_api/rational_rhapsody_api_getting_started.pdf``).
The Java tutorial uses Eclipse and ``rhapsody.jar``; this guide uses the
``rhapsody-cli`` COM wrappers and runnable examples. Every example can be run
against a throwaway project with ``rhapsody-cli demo <example>``.

Where do I start?
-----------------

Install the package and connect to Rhapsody:

.. code-block:: bash

   pip install rhapsody-cli

.. code-block:: python

   from rhapsody_cli import RhapsodyApplication

   app = RhapsodyApplication.connect(attach_only=False)  # attach, or launch

``RhapsodyApplication.connect`` returns the connected application wrapper. Use
``app.quit()`` only when your script owns the launched instance; use
``app.disconnect()`` for normal connection cleanup.

What is the main object?
------------------------

The Java API's ``RhapsodyAppServer.getActiveRhapsodyApplication()`` corresponds
to ``RhapsodyApplication.connect()``. The active project is available through
``app.active_project()``; project-level APIs return wrappers such as
``IRPProject`` and ``IRPPackage``.

.. code-block:: python

   project = app.active_project()
   if project is None:
       raise RuntimeError("No project is open")

How do I create or open a project?
----------------------------------

Create a temporary project and use the returned active project. Rhapsody
versions may save projects with either a ``.rpy`` or ``.rpyx`` extension, so
avoid guessing the extension when ``create_new_project`` returns the project:

.. code-block:: python

   project = app.create_new_project(r"C:\temp\hello_world", "Hello_World")
   if project is None:
       raise RuntimeError("Rhapsody did not return the new project")

To open an existing project, pass its actual file path:

.. code-block:: python

   project = app.open_project(r"C:\models\Hello_World.rpyx")

Run it live: ``rhapsody-cli demo model-elements``

How do I add elements to the model?
-----------------------------------

Specific ``add_*`` methods return typed wrappers. For example, a package's
``add_class`` returns an ``IRPClass``:

.. code-block:: python

   package = project.add_package("GreeterPackage")
   writer = package.add_class("TextWriter")
   operation = writer.add_operation("writeGreeting")
   operation.body = 'System.out.println("Hello from Rhapsody");'

Run it live: ``rhapsody-cli demo model-elements``

How do I use an existing package?
---------------------------------

Use the model-element navigation methods. The recursive variant searches
nested elements at any depth:

.. code-block:: python

   package = project.find_nested_element("GreeterPackage", "Package")
   nested_package = project.find_nested_element_recursive("GreeterPackage", "Package")
   if package is None:
       raise RuntimeError("Package not found")

Which methods add new elements?
--------------------------------

Use a domain-specific factory when its return type is known. The generic
``add_new_aggr(meta_type, name)`` returns an ``IRPModelElement`` contract and
registry-resolves a more specific wrapper when Rhapsody supplies matching
metadata.

.. code-block:: python

   writer = package.add_class("TextWriter")
   generic_element = package.add_new_aggr("Class", "TextComposer")

Run it live: ``rhapsody-cli demo model-elements``

How do I work with groups of elements?
--------------------------------------

``IRPCollection`` uses 1-based indices. ``count`` is a property and
``get_item`` returns the wrapper at the requested index:

.. code-block:: python

   elements = project.get_nested_elements_recursive()
   for index in range(1, elements.count + 1):
       element = elements.get_item(index)
       print(element.meta_class, element.interface_name)

Run it live: ``rhapsody-cli demo collections``

Are there inheritance relationships between the interfaces?
-----------------------------------------------------------

Yes. ``IRPModelElement`` is the base model-element wrapper, and unit-like
interfaces extend ``IRPUnit``. Packages, classifiers, diagrams, states, and
other domain interfaces provide their own typed wrappers. See
:doc:`../api/elements` for the Python wrapper hierarchy and ``docs/java_api``
for the source JavaDoc hierarchy.

How do I modify properties?
---------------------------

COM properties are Python properties; method-shaped COM members remain
methods. Property keys used by Rhapsody's property system are still strings:

.. code-block:: python

   property_key = "Java_CG.Class.GenerateDestructor"
   value = writer.get_property_value(property_key)
   writer.set_property_value(property_key, "False")
   explicit_value = writer.get_property_value_explicit(property_key)

``get_property_value_explicit`` raises if the value is still the default.

Run it live: ``rhapsody-cli demo properties``

What else can a collection do?
------------------------------

``IRPCollection`` supports ``empty``, ``add_item``, ``set_size``,
``set_model_element``, ``set_string``, and other operations. Indices remain
1-based. Diagrams can be populated from model collections and relation types:

.. code-block:: python

   classes = vehicle_package.classes
   classes.empty()
   classes.add_item(car)
   classes.set_size(2)
   classes.set_model_element(1, car)
   classes.set_model_element(2, bus)

   diagram = vehicle_package.add_object_model_diagram("Classes in Vehicles")
   relation_types = app.create_new_collection()
   relation_types.set_size(1)
   relation_types.set_string(1, "Inheritance")
   diagram.populate_diagram(vehicle_package.classes, relation_types, "fromto")

Run it live: ``rhapsody-cli demo collection-tricks``

Can I add diagrams to my model?
-------------------------------

Packages provide diagram factories such as ``add_object_model_diagram``,
``add_sequence_diagram``, ``add_component_diagram``,
``add_deployment_diagram``, ``add_use_case_diagram``,
``add_collaboration_diagram``, and ``add_activity_diagram``. Classifiers can
also add statecharts and activity diagrams. The generic ``add_new_aggr`` is
available when no specific factory is appropriate.

How do I add elements to a diagram?
-----------------------------------

Use ``populate_diagram(elements, relation_types, create_content)``. The
``create_content`` argument controls relation placement; ``"fromto"`` can
include related elements that were not in the original collection.

.. code-block:: python

   relation_types = app.create_new_collection()
   relation_types.set_size(1)
   relation_types.set_string(1, "Inheritance")
   diagram.populate_diagram(package.classes, relation_types, "fromto")

Run it live: ``rhapsody-cli demo diagrams``

Does the API generate code?
---------------------------

Yes. ``generate_elements`` generates a selected collection,
``generate`` generates for the active configuration, and
``generate_entire_project`` covers the whole project.

.. code-block:: python

   selection = app.create_new_collection()
   selection.add_item(package.find_class("TextWriter"))
   app.generate_elements(selection)
   app.generate()

Run it live: ``rhapsody-cli demo codegen``

Can I build and run the application?
------------------------------------

Yes. Configure the active component and configuration, add an initial class
instance, set initialization code, then generate, build, and run. Some
Rhapsody installations default new projects to C++; the ``build-run`` demo
sets the application language to Java before creating its throwaway project
and restores the previous language afterward.

.. code-block:: python

   app.language = "Java"
   project = app.create_new_project(r"C:\temp\hello_world", "Hello_World")
   component = project.active_component
   component.build_type = "executable"
   configuration = project.active_configuration
   configuration.build_set = "debug"
   configuration.add_initial_instance(writer)
   configuration.initialization_code = "p_Writer.displayText();"
   project.save()
   app.generate()
   app.build()
   app.run_application()
   app.terminate_application()

Run it live: ``rhapsody-cli demo build-run``

How do I save a model?
----------------------

Use the project methods to save, save under a new path, and close:

.. code-block:: python

   project.save()
   project.save_as(r"C:\temp\copy.rpy")
   project.close()

Run it live: ``rhapsody-cli demo save-close``

How do I create a statechart?
-----------------------------

Create a statechart on a classifier, add states and transitions, and request
graphics when the diagram representation is needed. ``IRPTrigger.body``,
``IRPAction.body``, and ``IRPGuard.body`` are Python properties; setters such
as ``set_its_trigger`` return the corresponding typed wrapper.

.. code-block:: python

   chart = coach.add_statechart()
   root = chart.root_state
   thinking = root.add_state("Thinking")
   celebrating = root.add_state("Celebrating")
   transition = thinking.add_transition(celebrating)
   trigger = transition.set_its_trigger("touchdown")
   trigger.body = "touchdown"
   transition.set_its_action("raiseHands();")
   chart.create_graphics()

``set_its_trigger("tm(10000)")`` creates a timeout trigger. Guards use
``set_its_guard``; condition connectors can be added with
``root.add_connector("Condition")``.

Run it live: ``rhapsody-cli demo statechart``

How do I generate reports or export diagrams?
---------------------------------------------

The application can create a basic report. Project templates enable
ReporterPLUS reports; diagram exports can save EMF and other image formats.
``get_picture`` takes a filename, while ``get_picture_as`` takes a filename,
format, image-map flag, and image-map collection.

.. code-block:: python

   app.report("RTF", r"C:\temp\project_report")
   project.generate_report("", template, "html", output_path, 0, 1)
   diagram.get_picture(r"C:\temp\omd.emf")
   empty_collection = app.create_new_collection()
   diagram.get_picture_as(r"C:\temp\omd.jpg", "JPG", 0, empty_collection)

Run it live: ``rhapsody-cli demo reports``

What can I do with classes, attributes, and operations?
------------------------------------------------------

The wrapper exposes classifiers, attributes, operations, and inheritance in
snake_case. Attributes and operations use Python properties where pywin32
exposes COM properties.

.. code-block:: python

   stills.add_generalization(camera)        # or stills.add_superclass(camera)
   stills.delete_generalization(camera)      # or stills.delete_superclass(camera)
   base_classes = stills.base_classifiers
   derived_classes = camera.derived_classifiers
   stills.find_base_classifier("Camera")

   attribute = camera.add_attribute("maxResolution")
   attribute.visibility = "private"
   attribute.is_constant = True
   attribute.default_value = "1920x1080"

   operation = camera.add_operation("takePicture")
   operation.body = "openShutter();\ncloseShutter();"
   operation.returns.display_name

Run it live: ``rhapsody-cli demo class-demo``

Java-to-Python member mapping
-----------------------------

The examples above use Python wrapper names rather than Java or COM member
names:

+--------------------------------------+----------------------------------------------+
| Java/COM member                      | Python wrapper member                        |
+======================================+==============================================+
| ``getCount()``                       | ``count`` (property)                         |
+--------------------------------------+----------------------------------------------+
| ``getItem(i)``                       | ``get_item(i)`` (1-based index)              |
+--------------------------------------+----------------------------------------------+
| ``getNestedElementsRecursive()``     | ``get_nested_elements_recursive()``          |
+--------------------------------------+----------------------------------------------+
| ``getClasses()``                     | ``classes`` (property)                       |
+--------------------------------------+----------------------------------------------+
| ``getGeneralizations()``              | ``generalizations`` (property)                |
+--------------------------------------+----------------------------------------------+
| ``getAttributesIncludingBases()``    | ``get_attributes_including_bases()``         |
+--------------------------------------+----------------------------------------------+
| ``getMetaClass()``                   | ``meta_class`` (property)                    |
+--------------------------------------+----------------------------------------------+
| ``getInterfaceName()``               | ``interface_name`` (property)                |
+--------------------------------------+----------------------------------------------+
| ``getDisplayName()``                 | ``display_name`` (property)                  |
+--------------------------------------+----------------------------------------------+
| ``getIsConstant()`` / ``setIsConstant`` | ``is_constant`` (property; assign ``True``) |
+--------------------------------------+----------------------------------------------+
| ``getBody()`` on trigger/action/guard | ``body`` (property)                          |
+--------------------------------------+----------------------------------------------+
| ``createDefaultTransition``          | ``create_default_transition``                |
+--------------------------------------+----------------------------------------------+
| ``addTransition``                    | ``add_transition``                           |
+--------------------------------------+----------------------------------------------+
| ``getRootState()``                   | ``root_state`` (property)                    |
+--------------------------------------+----------------------------------------------+
| ``getAllTriggers()``                 | ``get_all_triggers()``                       |
+--------------------------------------+----------------------------------------------+
| ``getItsClass()``                    | ``its_class`` (property)                     |
+--------------------------------------+----------------------------------------------+

For transition labels, call ``transition.set_its_trigger(...)`` to obtain an
``IRPTrigger`` wrapper and then use its ``body`` property; likewise use
``transition.set_its_action(...)`` and ``set_its_guard(...)`` for action and
guard wrappers. Rhapsody may report a model element's meta-class differently
from its Java interface name; wrapper resolution uses the registered
``interfaceName`` mapping as a fallback.
