# Token types
# EOF (end of file)
from typing import Any


EOF, INTEGER, PLUS = "EOF", "INTEGER", "PLUS"


class Token:
    def __init__(self, type: str, value: Any):
        self.type = type
        self.value = value

    def __str__(self) -> str:
        return f"Token({self.type}, {self.value})"

    def __repr__(self) -> str:
        return self.__str__()


class Interpreter:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.current_token = None

    def error(self) -> None:
        raise Exception("Invalid syntax")

    def get_next_token(self) -> Token:
        text = self.text
        if self.pos > len(text) - 1:
            return Token(EOF, None)
        current_char = text[self.pos]
        if current_char.isdigit():
            token = Token(INTEGER, int(current_char))
            self.pos += 1
            return token
        if current_char == "+":
            token = Token(PLUS, current_char)
            self.pos += 1
            return token
        self.error()

    def eat(self, token_type: str) -> None:
        if self.current_token.type == token_type:
            self.current_token = self.get_next_token()
        else:
            self.error()

    def expr(self) -> int:
        self.current_token = self.get_next_token()
        left = self.current_token
        self.eat(INTEGER)
        op = self.current_token
        self.eat(PLUS)
        right = self.current_token
        self.eat(INTEGER)
        return left.value + right.value

    def parse(self) -> int:
        result = self.expr()
        return result


def main():
    while True:
        try:
            text = input(" ")
            interpreter = Interpreter(text)
            result = interpreter.parse()
            print(f"Result: {result}")
        except Exception as e:
            print(e)
            continue
        else:
            break


if __name__ == "__main__":
    main()
    """
    This is a simple calculator interpreter that 
    can evaluate simple arithmetic expressions.
    Missing: Empty space handling, more token types, errors, etc...
    """
