from typing import Any

(
    BEGIN,
    END,
    DOT,
    ID,
    ASSIGN,
    SEMI,
    EOF,
    INTEGER,
    PLUS,
    MINUS,
    MULT,
    INTEGER_DIV,
    LPAREN,
    RPAREN,
    COMMA,
    COLON,
    PROGRAM,
    VAR,
    REAL,
    REAL_CONST,
    INTEGER_CONST,
    FLOAT_DIV,
) = (
    "BEGIN",
    "END",
    "DOT",
    "ID",
    "ASSIGN",
    "SEMI",
    "EOF",
    "INTEGER",
    "PLUS",
    "MINUS",
    "MULT",
    "INTEGER_DIV",
    "LPAREN",
    "RPAREN",
    "COMMA",
    "COLON",
    "PROGRAM",
    "VAR",
    "REAL",
    "REAL_CONST",
    "INTEGER_CONST",
    "FLOAT_DIV",
)
# Pascal Lexer v1

"""
BEGIN (to mark the beginning of a compound statement)
END (to mark the end of a compound statement)

DOT (a token for a dot character ‘.’ required by a Pascal program’s definition)
ASSIGN (a token for a two character sequence ‘:=’). In Pascal, an assignment operator
is different than in many other languages like C, Python, Java, Rust, or Go,
where you would use single character ‘=’ to indicate assignment

SEMI (a token for a semicolon character ‘;’ that is used to mark the end
of a statement inside a compound statement)
ID (A token for a valid identifier. Identifiers start with an alphabetical character
followed by any number of alphanumerical characters)
"""


class Token:
    def __init__(self, type: str, value: Any):
        self.type = type
        self.value = value

    def __str__(self) -> str:
        return f"Token({self.type}, {self.value})"

    def __repr__(self) -> str:
        return self.__str__()


RESERVED_KEYWORDS = {
    "PROGRAM": Token("PROGRAM", "PROGRAM"),
    "VAR": Token("VAR", "VAR"),
    "DIV": Token("INTEGER_DIV", "DIV"),
    "INTEGER": Token("INTEGER", "INTEGER"),
    "REAL": Token("REAL", "REAL"),
    "BEGIN": Token("BEGIN", "BEGIN"),
    "END": Token("END", "END"),
}


class Lexer:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.current_char = self.text[0] if self.text else None

    def error(self) -> None:
        """
        Raise an invalid syntax exception
        Raises:
            Exception: Syntax error exception
        """
        raise Exception("Invalid syntax")

    def advance(self) -> None:
        """
        Advance the position and keep iterating and updating the current char unless it's None
        """

        self.pos += 1

        if self.pos > len(self.text) - 1:
            self.current_char = None
            return
        self.current_char = self.text[self.pos]

    def skip_comments(self):
        while self.current_char is not None and self.current_char != "}":
            self.advance()
        if self.current_char == "}":
            self.advance()

    def skip_whitespace(self) -> None:
        """
        If the current char is a whitespace keep iterating
        """
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def number(self) -> Token:
        result = ""
        while self.current_char is not None and self.current_char.isdigit():
            result += self.current_char
            self.advance()

        if self.current_char == ".":
            result += "."
            self.advance()
            while self.current_char is not None and self.current_char.isdigit():
                result += self.current_char
                self.advance()
            return Token(REAL_CONST, float(result))
        return Token(INTEGER_CONST, int(result))

    def peek(self) -> str | None:
        """
        Peek the next character in the text.
        Basically, it's a way to look ahead at the next character without moving the position pointer.
        Returns:
            str | None: The next character in the text or None
        """
        peek_pos = self.pos + 1
        if peek_pos > len(self.text) - 1:
            return None
        return self.text[peek_pos]

    def _id(self) -> Token:
        """
        Handle identifiers and reserved keywords
        """
        result = ""
        while self.current_char is not None and self.current_char.isalnum():
            result += self.current_char
            self.advance()

        token = RESERVED_KEYWORDS.get(result, Token(ID, result))
        return token

    def get_next_token(self) -> Token:
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            if self.current_char == "{":
                self.advance()
                self.skip_comments()
                continue

            if self.current_char.isdigit():
                return self.number()

            if self.current_char == ":" and self.peek() == "=":
                self.advance()
                self.advance()
                return Token(ASSIGN, ":=")

            if self.current_char == ":":
                self.advance()
                return Token(COLON, ":")

            if self.current_char == ",":
                self.advance()
                return Token(COMMA, ",")

            if self.current_char == "/":
                self.advance()
                return Token(FLOAT_DIV, "/")

            if self.current_char == "+":
                self.advance()
                return Token(PLUS, "+")
            if self.current_char == "-":
                self.advance()
                return Token(MINUS, "-")
            if self.current_char == "*":
                self.advance()
                return Token(MULT, "*")
            if self.current_char.isalpha():
                return self._id()
            if self.current_char == ";":
                self.advance()
                return Token(SEMI, ";")
            if self.current_char == ".":
                self.advance()
                return Token(DOT, ".")
            if self.current_char == "(":
                self.advance()
                return Token(LPAREN, "(")
            if self.current_char == ")":
                self.advance()
                return Token(RPAREN, ")")
            self.error()

        return Token(EOF, None)
