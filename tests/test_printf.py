import io
import unittest

from interpreter import Interpreter
from lexer import Lexer
from parser import Parser


class PrintfTests(unittest.TestCase):
    def run_source(self, source):
        out = io.StringIO()
        interpreter = Interpreter(
            output_fn=lambda message, end="": out.write(message + end),
        )
        interpreter.interpret(Parser(Lexer(source).tokenize()).parse_program())
        return out.getvalue()

    def test_literal_percent_needs_no_argument(self):
        self.assertEqual(self.run_source('printf("100%%");'), "100%")

    def test_escaped_percent_before_value(self):
        self.assertEqual(self.run_source('printf("%% %i", 42);'), "% 42")

    def test_escaped_percent_after_value(self):
        self.assertEqual(self.run_source('printf("%i%%", 42);'), "42%")

    def test_multiple_consecutive_percents(self):
        self.assertEqual(self.run_source('printf("%%%%");'), "%%")

    def test_escaped_percent_and_conversion_adjacent(self):
        self.assertEqual(self.run_source('printf("%%%i", 42);'), "%42")

    def test_escaped_percent_does_not_hide_extra_argument(self):
        with self.assertRaisesRegex(ValueError, "too many arguments"):
            self.run_source('printf("%%", 7);')

    def test_missing_conversion_argument_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "not enough arguments"):
            self.run_source('printf("%% %i");')

    def test_existing_integer_and_float_conversions(self):
        self.assertEqual(self.run_source('printf("%i %f", 42, 2.5);'), "42 2.5")

if __name__ == "__main__":
    unittest.main()
