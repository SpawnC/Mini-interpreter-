import re
from tokens import Token, TokenType


class Lexer:
    PATTERNS = [
        (r'\s+', None),
        (r'//[^\n]*', None),

        (r'\d+\.\d+', TokenType.FLOAT_NUMBER),
        (r'\d+', TokenType.NUMBER),
        (r'"(?:\\.|[^"\\])*"', TokenType.STRING),

        (r'int\b', TokenType.INT),
        (r'float\b', TokenType.FLOAT),
        (r'intr\b', TokenType.INTR),

        (r'switch\b', TokenType.SWITCH),
        (r'case\b', TokenType.CASE),
        (r'default\b', TokenType.DEFAULT),
        (r'break\b', TokenType.BREAK),

        (r'printf\b', TokenType.PRINTF),
        (r'scanf\b', TokenType.SCANF),
        (r'tuer\b', TokenType.TUER),

        (r'==', TokenType.EQUALS),
        (r'[A-Za-z_][A-Za-z0-9_]*', TokenType.IDENTIFIER),

        (r'\+', TokenType.PLUS),
        (r'-', TokenType.MINUS),
        (r'\*', TokenType.MULTIPLY),
        (r'/', TokenType.DIVIDE),
        (r'=', TokenType.ASSIGN),

        (r'\(', TokenType.LPAREN),
        (r'\)', TokenType.RPAREN),
        (r'\{', TokenType.LBRACE),
        (r'\}', TokenType.RBRACE),

        (r';', TokenType.SEMICOLON),
        (r',', TokenType.COMMA),
        (r':', TokenType.COLON),
    ]

    def __init__(self, source):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1

    def next_token(self):
        while self.pos < len(self.source):
            for pattern, kind in self.PATTERNS:
                match = re.match(pattern, self.source[self.pos:])

                if not match:
                    continue

                value = match.group(0)
                line = self.line
                col = self.column

                self.pos += len(value)

                lines = value.split('\n')
                if len(lines) > 1:
                    self.line += len(lines) - 1
                    self.column = len(lines[-1]) + 1
                else:
                    self.column += len(value)

                if kind is None:
                    break

                if kind == TokenType.NUMBER:
                    value = int(value)
                elif kind == TokenType.FLOAT_NUMBER:
                    value = float(value)
                elif kind == TokenType.STRING:
                    value = bytes(
                        value[1:-1], 'utf-8'
                    ).decode('unicode_escape')

                return Token(kind, value, line, col)
            else:
                raise SyntaxError(
                    f"Unexpected character {self.source[self.pos]!r} "
                    f"at line {self.line}, column {self.column}"
                )

        return Token(TokenType.EOF, None, self.line, self.column)

    def tokenize(self):
        result = []

        while True:
            token = self.next_token()
            result.append(token)

            if token.type == TokenType.EOF:
                return result
