import re
from ast_nodes import *


class Interpreter:
    def __init__(self, input_fn=input, output_fn=print):
        self.variables = {}
        self.types = {}
        self.input = input_fn
        self.output = output_fn

    def interpret(self, node):
        if node is None:
            return None

        if isinstance(node, Program):
            for stmt in node.statements:
                self.interpret(stmt)

        elif isinstance(node, Number):
            return node.value

        elif isinstance(node, Variable):
            if node.name not in self.variables:
                raise NameError(
                    f"Variable '{node.name}' is not defined"
                )
            return self.variables[node.name]

        elif isinstance(node, UnaryOp):
            value = self.interpret(node.operand)
            return -value if node.op == 'MINUS' else +value

        elif isinstance(node, BinaryOp):
            a = self.interpret(node.left)
            b = self.interpret(node.right)

            if node.op == 'PLUS':
                return a + b
            if node.op == 'MINUS':
                return a - b
            if node.op == 'MULTIPLY':
                return a * b
            if node.op == 'DIVIDE':
                return a / b

            raise RuntimeError(f'Unknown operator {node.op}')

        elif isinstance(node, Declaration):
            if node.value is None:
                if node.var_type is None:
                    raise NameError(
                        f"Cannot assign empty value to {node.name}"
                    )
                value = 0.0 if node.var_type == 'float' else 0
            else:
                value = self.interpret(node.value)

            if node.var_type == 'int':
                value = int(value)
            elif node.var_type == 'float':
                value = float(value)

            self.variables[node.name] = value

            if node.var_type:
                self.types[node.name] = node.var_type

            return value

        elif isinstance(node, Printf):
            values = [self.interpret(x) for x in node.args]
            iterator = iter(values)

            def replace(m):
                try:
                    value = next(iterator)
                except StopIteration:
                    raise ValueError(
                        'printf: not enough arguments for format string'
                    )

                spec = m.group(0)

                if spec in ('%i', '%d'):
                    return str(int(value))
                if spec in ('%f', '%g'):
                    return (
                        str(float(value))
                        if spec == '%f'
                        else str(value)
                    )
                if spec == '%s':
                    return str(value)
                if spec == '%%':
                    return '%'

                raise ValueError(
                    f'Unsupported format specifier {spec}'
                )

            result = re.sub(
                r'%(?:%|[idfgs])',
                replace,
                node.format_str
            )

            try:
                next(iterator)
                raise ValueError(
                    'printf: too many arguments for format string'
                )
            except StopIteration:
                pass

            self.output(result, end='')

        elif isinstance(node, Scanf):
            specs = re.findall(
                r'%(?:%|[idfgs])',
                node.format_str
            )
            specs = [s for s in specs if s != '%%']

            if len(specs) != len(node.args):
                raise ValueError(
                    'scanf: format/argument count mismatch'
                )

            for name, spec in zip(node.args, specs):
                if name not in self.variables:
                    raise NameError(
                        f"Variable '{name}' is not defined"
                    )

                raw = self.input().strip()

                if spec in ('%f', '%g'):
                    value = float(raw)
                elif spec in ('%i', '%d'):
                    value = int(raw)
                else:
                    value = raw

                self.variables[name] = value

        elif isinstance(node, Switch):
            value = self.interpret(node.expr)

            selected = next(
                (case for case in node.cases
                 if value == case.value),
                None
            )

            body = (
                selected.body
                if selected
                else (node.default or [])
            )

            for stmt in body:
                self.interpret(stmt)

        elif isinstance(node, Tuer):
            if node.var_name not in self.variables:
                raise NameError(
                    f"Variable '{node.var_name}' is not defined"
                )

            old = self.variables[node.var_name]

            if isinstance(old, (int, float)):
                new = -old
            elif isinstance(old, str):
                new = old[::-1]
            else:
                new = old

            self.variables[node.var_name] = new

            self.interpret(
                Printf(
                    node.format_str,
                    [Variable(node.var_name)]
                )
            )

            return new

        else:
            raise TypeError(
                f'Unsupported AST node: {type(node).__name__}'
            )
