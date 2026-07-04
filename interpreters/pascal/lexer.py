from errors import ErrorCode, LexerError
from lexer_constants import RESERVED_KEYWORDS, Token, TokenType


class Lexer:
    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0
        self.lineno = 1
        self.column = 1
        self.current_char: str | None = self.text[0] if self.text else None

    def error(self) -> None:
        raise LexerError(
            error_code=ErrorCode.UNEXPECTED_TOKEN,
            message=(
                f"Lexer error on '{self.current_char}' "
                f"line: {self.lineno} column: {self.column}"
            ),
        )

    def advance(self) -> None:
        if self.current_char == "\n":
            self.lineno += 1
            self.column = 0

        self.pos += 1
        if self.pos > len(self.text) - 1:
            self.current_char = None
            return

        self.current_char = self.text[self.pos]
        self.column += 1

    def skip_comments(self) -> None:
        while self.current_char is not None and self.current_char != "}":
            self.advance()
        if self.current_char == "}":
            self.advance()
        else:
            self.error()

    def skip_whitespace(self) -> None:
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def number(self) -> Token:
        lineno = self.lineno
        column = self.column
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
            return Token(TokenType.REAL_CONST, float(result), lineno, column)

        return Token(TokenType.INTEGER_CONST, int(result), lineno, column)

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
        lineno = self.lineno
        column = self.column
        result = ""

        while self.current_char is not None and self.current_char.isalnum():
            result += self.current_char
            self.advance()

        token_type = RESERVED_KEYWORDS.get(result, TokenType.ID)
        value = result if token_type == TokenType.ID else token_type.value
        return Token(token_type, value, lineno, column)

    def get_next_token(self) -> Token:
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            if self.current_char == "{":
                self.advance()
                self.skip_comments()
                continue

            if self.current_char.isalpha():
                return self._id()

            if self.current_char.isdigit():
                return self.number()

            if self.current_char == ":" and self.peek() == "=":
                lineno = self.lineno
                column = self.column
                self.advance()
                self.advance()
                return Token(TokenType.ASSIGN, ":=", lineno, column)

            try:
                # get enum member by value, e.g.
                # TokenType(';') --> TokenType.SEMI
                token_type = TokenType(self.current_char)
            except ValueError:
                self.error()
            else:
                # create a token with a single-character lexeme as its value
                token = Token(
                    type=token_type,
                    value=token_type.value,
                    lineno=self.lineno,
                    column=self.column,
                )
                self.advance()
                return token

        return Token(TokenType.EOF, None, self.lineno, self.column)
