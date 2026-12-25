from tokens import TokenType
from ast_nodes import *


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        return self.tokens[self.pos]

    def accept(self, kind):
        if self.current().type == kind:
            token = self.current()
            self.pos += 1
            return token
        return None

    def expect(self, kind):
        token = self.accept(kind)
        if token is None:
            raise SyntaxError(
                f"Expected {kind.name}, got {self.current().type.name} "
                f"at line {self.current().line}, column {self.current().column}"
            )
        return token

    def parse_program(self):
        items = []
        while self.current().type != TokenType.EOF:
            items.append(self.parse_statement())
        return Program(items)

    def parse_statement(self):
        t = self.current().type

        if t in (TokenType.INT, TokenType.FLOAT, TokenType.INTR):
            return self.parse_declaration()
        if t == TokenType.PRINTF:
            return self.parse_printf()
        if t == TokenType.SCANF:
            return self.parse_scanf()
        if t == TokenType.SWITCH:
            return self.parse_switch()
        if t == TokenType.TUER:
            return self.parse_tuer()
        if t == TokenType.IDENTIFIER:
            return self.parse_assignment()
        if t == TokenType.BREAK:
            self.expect(TokenType.BREAK)
            self.expect(TokenType.SEMICOLON)
            return None

        raise SyntaxError(
            f"Unexpected token {self.current().type.name} "
            f"at line {self.current().line}"
        )

    def parse_declaration(self):
        typ = self.current().type.name.lower()
        self.pos += 1
        name = self.expect(TokenType.IDENTIFIER).value

        value = (
            None
            if self.accept(TokenType.SEMICOLON)
            else self._decl_value()
        )

        return Declaration(typ, name, value)

    def _decl_value(self):
        self.expect(TokenType.ASSIGN)
        value = self.parse_expression()
        self.expect(TokenType.SEMICOLON)
        return value

    def parse_assignment(self):
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.ASSIGN)
        value = self.parse_expression()
        self.expect(TokenType.SEMICOLON)
        return Declaration(None, name, value)

    def parse_printf(self):
        self.expect(TokenType.PRINTF)
        self.expect(TokenType.LPAREN)
        fmt = self.expect(TokenType.STRING).value
        args = []

        while self.accept(TokenType.COMMA):
            args.append(self.parse_expression())

        self.expect(TokenType.RPAREN)
        self.expect(TokenType.SEMICOLON)

        return Printf(fmt, args)

    def parse_scanf(self):
        self.expect(TokenType.SCANF)
        self.expect(TokenType.LPAREN)
        fmt = self.expect(TokenType.STRING).value
        args = []

        while self.accept(TokenType.COMMA):
            args.append(self.expect(TokenType.IDENTIFIER).value)

        self.expect(TokenType.RPAREN)
        self.expect(TokenType.SEMICOLON)

        return Scanf(fmt, args)

    def parse_tuer(self):
        self.expect(TokenType.TUER)
        self.expect(TokenType.LPAREN)
        fmt = self.expect(TokenType.STRING).value
        self.expect(TokenType.COMMA)
        name = self.expect(TokenType.IDENTIFIER).value
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.SEMICOLON)

        return Tuer(fmt, name)

    def parse_switch(self):
        self.expect(TokenType.SWITCH)
        self.expect(TokenType.LPAREN)
        expr = self.parse_expression()
        self.expect(TokenType.RPAREN)
        self.expect(TokenType.LBRACE)

        cases = []
        default = None

        while self.current().type != TokenType.RBRACE:
            if self.accept(TokenType.CASE):
                sign = -1 if self.accept(TokenType.MINUS) else 1
                val = self.current()

                if val.type not in (
                    TokenType.NUMBER,
                    TokenType.FLOAT_NUMBER
                ):
                    raise SyntaxError(
                        'case requires a numeric constant'
                    )

                self.pos += 1
                self.expect(TokenType.COLON)
                body = []

                while self.current().type not in (
                    TokenType.CASE,
                    TokenType.DEFAULT,
                    TokenType.RBRACE
                ):
                    stmt = self.parse_statement()
                    if stmt is not None:
                        body.append(stmt)

                cases.append(Case(sign * val.value, body))

            elif self.accept(TokenType.DEFAULT):
                if default is not None:
                    raise SyntaxError('duplicate default label')

                self.expect(TokenType.COLON)
                default = []

                while self.current().type not in (
                    TokenType.CASE,
                    TokenType.RBRACE
                ):
                    stmt = self.parse_statement()
                    if stmt is not None:
                        default.append(stmt)

            else:
                raise SyntaxError(
                    'Expected case, default, or } in switch'
                )

        self.expect(TokenType.RBRACE)
        return Switch(expr, cases, default)

    def parse_expression(self):
        return self.parse_add()

    def parse_add(self):
        node = self.parse_mul()

        while self.current().type in (
            TokenType.PLUS,
            TokenType.MINUS
        ):
            op = self.current().type.name
            self.pos += 1
            node = BinaryOp(node, op, self.parse_mul())

        return node

    def parse_mul(self):
        node = self.parse_unary()

        while self.current().type in (
            TokenType.MULTIPLY,
            TokenType.DIVIDE
        ):
            op = self.current().type.name
            self.pos += 1
            node = BinaryOp(node, op, self.parse_unary())

        return node

    def parse_unary(self):
        if self.accept(TokenType.MINUS):
            return UnaryOp('MINUS', self.parse_unary())

        if self.accept(TokenType.PLUS):
            return UnaryOp('PLUS', self.parse_unary())

        return self.parse_primary()

    def parse_primary(self):
        t = self.current()

        if t.type in (TokenType.NUMBER, TokenType.FLOAT_NUMBER):
            self.pos += 1
            return Number(t.value)

        if t.type == TokenType.IDENTIFIER:
            self.pos += 1
            return Variable(t.value)

        if self.accept(TokenType.LPAREN):
            node = self.parse_expression()
            self.expect(TokenType.RPAREN)
            return node

        raise SyntaxError(
            f"Expected expression, got {t.type.name} "
            f"at line {t.line}, column {t.column}"
        )
