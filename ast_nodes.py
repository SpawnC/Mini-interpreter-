from dataclasses import dataclass
from typing import Any, List, Optional


@dataclass
class Number:
    value: Any


@dataclass
class Variable:
    name: str


@dataclass
class BinaryOp:
    left: Any
    op: str
    right: Any


@dataclass
class UnaryOp:
    op: str
    operand: Any


@dataclass
class Declaration:
    var_type: Optional[str]
    name: str
    value: Optional[Any]


@dataclass
class Printf:
    format_str: str
    args: List[Any]


@dataclass
class Scanf:
    format_str: str
    args: List[str]


@dataclass
class Switch:
    expr: Any
    cases: List[Any]
    default: Optional[List[Any]]


@dataclass
class Case:
    value: Any
    body: List[Any]


@dataclass
class Program:
    statements: List[Any]


@dataclass
class Tuer:
    format_str: str
    var_name: str
