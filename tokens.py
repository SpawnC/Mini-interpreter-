from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    INT = auto()
    FLOAT = auto()
    INTR = auto()

    SWITCH = auto()
    CASE = auto()
    DEFAULT = auto()
    BREAK = auto()

    PRINTF = auto()
    SCANF = auto()
    TUER = auto()

    PLUS = auto()
    MINUS = auto()
    MULTIPLY = auto()
    DIVIDE = auto()

    ASSIGN = auto()
    EQUALS = auto()

    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()

    SEMICOLON = auto()
    COMMA = auto()
    COLON = auto()

    NUMBER = auto()
    FLOAT_NUMBER = auto()
    IDENTIFIER = auto()
    STRING = auto()
    EOF = auto()


@dataclass(frozen=True)
class Token:
    type: TokenType
    value: object
    line: int
    column: int
