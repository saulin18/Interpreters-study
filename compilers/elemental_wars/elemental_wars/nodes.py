from abc import ABC, abstractmethod
from enum import Enum

from errors import EvaluationError, Location, SemanticError


class ValueType(Enum):
    NUMBER = "number"
    TEXT = "text"
    ERROR = "error"


class Context:
    def __init__(self):
        self.elements = {}
        self.cards = {}


class Node(ABC):
    def __init__(self, location):
        self.location = location

    @abstractmethod
    def check(self, context, errors):
        pass


class Program(Node):
    def __init__(self, elements, cards):
        super().__init__(Location(1, 1))
        self.elements = elements
        self.cards = cards

    def check(self, context, errors):
        for definition in self.elements + self.cards:
            definition.declare(context, errors)
        for definition in self.elements + self.cards:
            definition.check(context, errors)


class ElementReference(Node):
    def __init__(self, name, location):
        super().__init__(location)
        self.name = name

    def check(self, context, errors):
        if self.name not in context.elements:
            errors.append(SemanticError(self.location, f"element {self.name} does not exist"))


def check_references(references, context, errors):
    seen = set()
    for reference in references:
        reference.check(context, errors)
        if reference.name in seen:
            errors.append(SemanticError(reference.location, f"element {reference.name} appears twice"))
        seen.add(reference.name)


class Element(Node):
    def __init__(self, name, weak, strong, location):
        super().__init__(location)
        self.name = name
        self.weak = weak
        self.strong = strong

    def declare(self, context, errors):
        if self.name in context.elements:
            errors.append(SemanticError(self.location, f"element {self.name} is already defined"))
        else:
            context.elements[self.name] = self

    def check(self, context, errors):
        check_references(self.weak + self.strong, context, errors)


class Card(Node):
    def __init__(self, name, power, elements, location):
        super().__init__(location)
        self.name = name
        self.power = power
        self.elements = elements

    def declare(self, context, errors):
        if self.name in context.cards:
            errors.append(SemanticError(self.location, f"card {self.name} is already defined"))
        else:
            context.cards[self.name] = self

    def check(self, context, errors):
        power_type = self.power.check(context, errors)
        if power_type is ValueType.TEXT:
            errors.append(SemanticError(self.power.location, f"the power of {self.name} must be a number"))
        check_references(self.elements, context, errors)


class Expression(Node):
    @abstractmethod
    def evaluate(self):
        pass

    @abstractmethod
    def children(self):
        pass


class Number(Expression):
    def __init__(self, value, location):
        super().__init__(location)
        self.value = value

    def check(self, context, errors):
        return ValueType.NUMBER

    def evaluate(self):
        return self.value

    def children(self):
        return []

    def __str__(self):
        return f"{self.value:g}"


class Text(Expression):
    def __init__(self, value, location):
        super().__init__(location)
        self.value = value

    def check(self, context, errors):
        return ValueType.TEXT

    def evaluate(self):
        return self.value

    def children(self):
        return []

    def __str__(self):
        return f'"{self.value}"'


class BinaryExpression(Expression):
    symbol = ""

    def __init__(self, left, right, location):
        super().__init__(location)
        self.left = left
        self.right = right

    def check(self, context, errors):
        left = self.left.check(context, errors)
        right = self.right.check(context, errors)
        if ValueType.ERROR in (left, right):
            return ValueType.ERROR
        if left is not ValueType.NUMBER or right is not ValueType.NUMBER:
            errors.append(SemanticError(
                self.location, f"cannot apply {self.symbol} to a {left.value} and a {right.value}"))
            return ValueType.ERROR
        return ValueType.NUMBER

    def evaluate(self):
        return self.operate(self.left.evaluate(), self.right.evaluate())

    @abstractmethod
    def operate(self, left, right):
        pass

    def children(self):
        return [self.left, self.right]

    def __str__(self):
        return self.symbol


class Add(BinaryExpression):
    symbol = "+"

    def operate(self, left, right):
        return left + right


class Sub(BinaryExpression):
    symbol = "-"

    def operate(self, left, right):
        return left - right


class Mul(BinaryExpression):
    symbol = "*"

    def operate(self, left, right):
        return left * right


class Div(BinaryExpression):
    symbol = "/"

    def operate(self, left, right):
        if right == 0:
            raise EvaluationError(self.location, "division by zero")
        return left / right


def draw(expression):
    lines = [str(expression)]
    children = expression.children()
    for i, child in enumerate(children):
        branch, indent = ("└── ", "    ") if i == len(children) - 1 else ("├── ", "│   ")
        child_lines = draw(child)
        lines.append(branch + child_lines[0])
        lines += [indent + line for line in child_lines[1:]]
    return lines


def check_semantics(program):
    errors = []
    program.check(Context(), errors)
    return sorted(errors, key=lambda error: error.location)
