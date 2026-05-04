from typing import Any, Union


(INTEGER, PLUS, MINUS, EOF, MULT, DIV, LPAREN, RPAREN) = (
    "INTEGER",
    "PLUS",
    "MINUS",
    "EOF",
    "MULT",
    "DIV",
    "LPAREN",
    "RPAREN",
)


class Token:
    def __init__(self, type: str, value: Any):
        self.type = type
        self.value = value

    def __str__(self) -> str:
        return f"Token({self.type}, {self.value})"

    def __repr__(self) -> str:
        return self.__str__()


class Lexer:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.current_char = self.text[0] if self.text else None

    def error(self) -> None:
        raise Exception("Invalid syntax")

    def advance(self) -> None:

        self.pos += 1

        if self.pos > len(self.text) - 1:
            self.current_char = None
            return
        self.current_char = self.text[self.pos]

    def skip_whitespace(self) -> None:
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def integer(self) -> int:
        result = ""
        while self.current_char is not None and self.current_char.isdigit():
            result += self.current_char
            self.advance()
        return int(result)

    def get_next_token(self) -> Token:
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue
            if self.current_char.isdigit():
                return Token(INTEGER, self.integer())
            if self.current_char == "+":
                self.advance()
                return Token(PLUS, "+")
            if self.current_char == "-":
                self.advance()
                return Token(MINUS, "-")
            if self.current_char == "*":
                self.advance()
                return Token(MULT, "*")
            if self.current_char == "/":
                self.advance()
                return Token(DIV, "/")
            if self.current_char == "(":
                self.advance()
                return Token(LPAREN, "(")
            if self.current_char == ")":
                self.advance()
                return Token(RPAREN, ")")
            self.error()
        return Token(EOF, None)


class Parser:
    def __init__(self, text: str):
        self.lexer = Lexer(text)

    def eat(self, token_type: str) -> None:
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            self.lexer.error()

    def factor(self) -> int:

        if self.current_token.type == PLUS:
            self.eat(PLUS)
            return self.factor()
        if self.current_token.type == MINUS:
            self.eat(MINUS)
            return -self.factor()

        if self.current_token.type == LPAREN:
            self.eat(LPAREN)
            value = self.expr()
            self.eat(RPAREN)
            return value
        if self.current_token.type == INTEGER:
            value = self.current_token.value
            self.eat(INTEGER)
            return value
        self.lexer.error()

    def term(self) -> Union[int, float]:
        result: Union[int, float] = self.factor()
        while self.current_token.type in (MULT, DIV):
            op = self.current_token.type
            self.eat(op)
            right = self.factor()
            if op == MULT:
                result *= right
            else:
                result /= right
        return result

    def expr(self) -> Union[int, float]:
        result = self.term()
        while self.current_token.type in (PLUS, MINUS):
            op = self.current_token.type
            self.eat(op)
            right = self.term()
            if op == PLUS:
                result += right
            else:
                result -= right
        return result

    def parse(self) -> Union[int, float]:
        self.current_token = self.lexer.get_next_token()
        value = self.expr()
        if self.current_token.type != EOF:
            self.lexer.error()
        return value


def main():
    while True:
        try:
            text = input("calc> ")
            parser = Parser(text)
            result = parser.parse()
            print(f"Result: {result}")
        except Exception as e:
            print(e)
            continue
        else:
            break


if __name__ == "__main__":
    main()
