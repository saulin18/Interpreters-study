from typing import Any, Union
from interpreters.calculators.simple_calculator_interpreterv2 import Lexer, Token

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


class AST:
    pass


class NodeVisitor:
    def visit(self, node: AST) -> Any:
        method_name = f"visit_{type(node).__name__}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node: AST) -> Any:
        raise Exception(f"No visit_{type(node).__name__} method")


class BinOp(AST):
    def __init__(self, left: AST, op: Token, right: AST):
        self.left = left
        self.op = op
        self.right = right


class Num(AST):
    def __init__(self, value: int, token: Token):
        self.value = value
        self.token = token


class UnaryOp(AST):
    def __init__(self, op: Token, expr: AST):
        self.op = op
        self.expr = expr


class Parser:
    def __init__(self, text: str):
        self.lexer = Lexer(text)

    def eat(self, token_type: str) -> None:
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            self.lexer.error()

    def factor(self) -> Union[int, Num, UnaryOp]:

        if self.current_token.type == PLUS:
            self.eat(PLUS)
            return UnaryOp(self.current_token, self.factor())
        if self.current_token.type == MINUS:
            self.eat(MINUS)
            return UnaryOp(self.current_token, self.factor())

        if self.current_token.type == LPAREN:
            self.eat(LPAREN)
            value = self.expr()
            self.eat(RPAREN)
            return value
        if self.current_token.type == INTEGER:
            value = self.current_token.value
            self.eat(INTEGER)
            return Num(value, self.current_token)
        self.lexer.error()

    def term(self) -> AST:
        node: AST = self.factor()

        while self.current_token.type in (MULT, DIV):
            op = self.current_token.type
            self.eat(op)
            node = BinOp(node, self.current_token, self.factor())
        return node

    def expr(self) -> AST:
        node: AST = self.term()
        while self.current_token.type in (PLUS, MINUS):
            op = self.current_token.type
            self.eat(op)
            node = BinOp(node, self.current_token, self.term())
        return node

    def parse(self) -> AST:
        self.current_token = self.lexer.get_next_token()
        node: AST = self.expr()
        if self.current_token.type != EOF:
            self.lexer.error()
        return node


class Interpreter(NodeVisitor):
    def __init__(self, text: str):
        self.parser = Parser(text)

    def visit_BinOp(self, node: BinOp) -> int:
        left = self.visit(node.left)
        right = self.visit(node.right)
        if node.op.type == PLUS:
            return left + right
        elif node.op.type == MINUS:
            return left - right
        elif node.op.type == MULT:
            return left * right
        elif node.op.type == DIV:
            return left / right
        else:
            raise Exception(f"Invalid operator: {node.op.type}")

    def visit_Num(self, node: Num) -> int:
        return node.value

    def visit_UnaryOp(self, node: UnaryOp) -> int:
        if node.op.type == PLUS:
            return +self.visit(node.expr)
        elif node.op.type == MINUS:
            return -self.visit(node.expr)

        raise Exception(f"Invalid operator: {node.op.type}")

    def interpret(self) -> int:
        node = self.parser.parse()
        return self.visit(node)


def main():
    while True:
        try:
            text = input("calc> ")
            interpreter = Interpreter(text)
            result = interpreter.interpret()
            print(f"Result: {result}")
        except Exception as e:
            print(e)
            continue
        else:
            break


if __name__ == "__main__":
    main()
