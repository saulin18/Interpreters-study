from dataclasses import dataclass
from enum import Enum

from errors import LexicalError, Location

KEYWORDS = {"Element", "Card", "weak", "strong", "power", "elements"}
SYMBOLS = {"+", "-", "*", "/", "=", ";", "{", "}", "(", ")"}


class TokenType(Enum):
    NUMBER = "number"
    TEXT = "text"
    KEYWORD = "keyword"
    IDENTIFIER = "identifier"
    SYMBOL = "symbol"
    END = "end"


@dataclass(frozen=True)
class Token:
    type: TokenType
    value: str
    location: Location

    def __str__(self):
        return f"{self.type.name:<10} {self.value!r:<12} {self.location}"


class Lexer:
    def __init__(self, code):
        self.code = code
        self.position = 0
        self.line = 1
        self.column = 1

    def tokenize(self):
        tokens = []
        while not self.at_end():
            char = self.peek()
            location = Location(self.line, self.column)
            if char.isspace():
                self.advance()
            elif char.isalpha() or char == "_":
                word = self.read_while(lambda c: c.isalnum() or c == "_")
                kind = TokenType.KEYWORD if word in KEYWORDS else TokenType.IDENTIFIER
                tokens.append(Token(kind, word, location))
            elif char.isdigit():
                tokens.append(Token(TokenType.NUMBER, self.read_number(location), location))
            elif char == '"':
                tokens.append(Token(TokenType.TEXT, self.read_text(location), location))
            elif char in SYMBOLS:
                tokens.append(Token(TokenType.SYMBOL, self.advance(), location))
            else:
                raise LexicalError(location, f"unknown character {char!r}")
        tokens.append(Token(TokenType.END, "", Location(self.line, self.column)))
        return tokens

    def at_end(self):
        return self.position >= len(self.code)

    def peek(self):
        return self.code[self.position]

    def advance(self):
        char = self.code[self.position]
        self.position += 1
        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def read_while(self, condition):
        start = self.position
        while not self.at_end() and condition(self.peek()):
            self.advance()
        return self.code[start:self.position]

    def read_number(self, location):
        number = self.read_while(str.isdigit)
        if not self.at_end() and self.peek() == ".":
            number += self.advance() + self.read_while(str.isdigit)
        if not self.at_end() and (self.peek().isalpha() or self.peek() == "_"):
            raise LexicalError(location, f"invalid number {number + self.peek()!r}")
        return number

    def read_text(self, location):
        self.advance()
        text = self.read_while(lambda c: c not in '"\n')
        if self.at_end() or self.peek() != '"':
            raise LexicalError(location, "text without closing quotes")
        self.advance()
        return text


def tokenize(code):
    return Lexer(code).tokenize()
