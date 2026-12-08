"""Demo actions: runnable examples from the Rhapsody API getting-started guide."""

from typing import List

from rhapsody_cli.actions.abstract_action import AbstractAction
from rhapsody_cli.actions.demo.build_run import BuildRunDemoAction
from rhapsody_cli.actions.demo.class_demo import ClassDemoDemoAction
from rhapsody_cli.actions.demo.classifier import ClassifierDemoAction
from rhapsody_cli.actions.demo.codegen import CodegenDemoAction
from rhapsody_cli.actions.demo.collection_tricks import CollectionTricksDemoAction
from rhapsody_cli.actions.demo.collections import CollectionsDemoAction
from rhapsody_cli.actions.demo.diagrams import DiagramsDemoAction
from rhapsody_cli.actions.demo.model_elements import ModelElementsDemoAction
from rhapsody_cli.actions.demo.properties import PropertiesDemoAction
from rhapsody_cli.actions.demo.reports import ReportsDemoAction
from rhapsody_cli.actions.demo.save_close import SaveCloseDemoAction
from rhapsody_cli.actions.demo.set_tag import SetTagDemoAction
from rhapsody_cli.actions.demo.statechart import StatechartDemoAction

DEMO_ACTIONS: List[AbstractAction] = [
    ModelElementsDemoAction(),
    CollectionsDemoAction(),
    PropertiesDemoAction(),
    CollectionTricksDemoAction(),
    DiagramsDemoAction(),
    CodegenDemoAction(),
    BuildRunDemoAction(),
    SaveCloseDemoAction(),
    StatechartDemoAction(),
    ReportsDemoAction(),
    ClassDemoDemoAction(),
    ClassifierDemoAction(),
    SetTagDemoAction(),
]

__all__ = [
    "BuildRunDemoAction",
    "ClassDemoDemoAction",
    "ClassifierDemoAction",
    "CodegenDemoAction",
    "CollectionTricksDemoAction",
    "CollectionsDemoAction",
    "DEMO_ACTIONS",
    "DiagramsDemoAction",
    "ModelElementsDemoAction",
    "PropertiesDemoAction",
    "ReportsDemoAction",
    "SaveCloseDemoAction",
    "SetTagDemoAction",
    "StatechartDemoAction",
]
