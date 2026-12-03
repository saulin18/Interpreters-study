"""Recursive descent parser for Elemental Wars.

program         -> (element | card)* END
element         -> Element NAME { weak = NAME* ; strong = NAME* ; } ;
card            -> Card NAME { power = expression ; elements = NAME* ; } ;
expression      -> term expression_rest
expression_rest -> (+ | -) term expression_rest | nothing
term            -> atom term_rest
term_rest       -> (* | /) atom term_rest | nothing
atom            -> NUMBER | TEXT | ( expression )
"""

from errors import ParseError
from lexer import TokenType
from nodes import Add, Card, Div, Element, ElementReference, Mul, Number, Program, Sub, Text

OPERATORS = {"+": Add, "-": Sub, "*": Mul, "/": Div}


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0

    def peek(self):
        return self.tokens[self.position]

    def advance(self):
        token = self.peek()
        if token.type is not TokenType.END:
            self.position += 1
        return token

    def at(self, *values):
        token = self.peek()
        return token.type in (TokenType.SYMBOL, TokenType.KEYWORD) and token.value in values

    def fail(self, expected):
        token = self.peek()
        found = "the end of the file" if token.type is TokenType.END else repr(token.value)
        raise ParseError(token.location, f"expected {expected} but found {found}")

    def expect(self, value):
        if not self.at(value):
            self.fail(repr(value))
        return self.advance()

    def expect_name(self):
        if self.peek().type is not TokenType.IDENTIFIER:
            self.fail("a name")
        return self.advance()

    def parse_program(self):
        elements, cards = [], []
        while self.peek().type is not TokenType.END:
            if self.at("Element"):
                elements.append(self.parse_element())
            elif self.at("Card"):
                cards.append(self.parse_card())
            else:
                self.fail("Element or Card")
        return Program(elements, cards)

    def parse_element(self):
        start = self.expect("Element")
        name = self.expect_name().value
        self.expect("{")
        weak = self.parse_property("weak", self.parse_names)
        strong = self.parse_property("strong", self.parse_names)
        self.expect("}")
        self.expect(";")
        return Element(name, weak, strong, start.location)

    def parse_card(self):
        start = self.expect("Card")
        name = self.expect_name().value
        self.expect("{")
        power = self.parse_property("power", self.parse_expression)
        elements = self.parse_property("elements", self.parse_names)
        self.expect("}")
        self.expect(";")
        return Card(name, power, elements, start.location)

    def parse_property(self, key, parse_value):
        self.expect(key)
        self.expect("=")
        value = parse_value()
        self.expect(";")
        return value

    def parse_names(self):
        names = []
        while self.peek().type is TokenType.IDENTIFIER:
            token = self.advance()
            names.append(ElementReference(token.value, token.location))
        return names

    def parse_expression(self):
        return self.parse_expression_rest(self.parse_term())

    def parse_expression_rest(self, left):
        if not self.at("+", "-"):
            return left
        operator = self.advance()
        right = self.parse_term()
        return self.parse_expression_rest(OPERATORS[operator.value](left, right, operator.location))

    def parse_term(self):
        return self.parse_term_rest(self.parse_atom())

    def parse_term_rest(self, left):
        if not self.at("*", "/"):
            return left
        operator = self.advance()
        right = self.parse_atom()
        return self.parse_term_rest(OPERATORS[operator.value](left, right, operator.location))

    def parse_atom(self):
        token = self.peek()
        if token.type is TokenType.NUMBER:
            self.advance()
            return Number(float(token.value), token.location)
        if token.type is TokenType.TEXT:
            self.advance()
            return Text(token.value, token.location)
        if self.at("("):
            self.advance()
            expression = self.parse_expression()
            self.expect(")")
            return expression
        self.fail("a number, a text or '('")


def parse(tokens):
    return Parser(tokens).parse_program()
