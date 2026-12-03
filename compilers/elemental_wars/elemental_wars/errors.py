from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Location:
    line: int
    column: int

    def __str__(self):
        return f"line {self.line}, column {self.column}"


class ElementalError(Exception):
    phase = "error"

    def __init__(self, location, message):
        super().__init__(f"{self.phase} error at {location}: {message}")
        self.location = location
        self.message = message


class LexicalError(ElementalError):
    phase = "lexical"


class ParseError(ElementalError):
    phase = "syntax"


class SemanticError(ElementalError):
    phase = "semantic"


class EvaluationError(ElementalError):
    phase = "runtime"
