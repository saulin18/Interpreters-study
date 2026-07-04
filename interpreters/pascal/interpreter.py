from typing import Any

from errors import ErrorCode, SemanticError
from lexer_constants import TokenType
from parser import Parser
from parser_constants import (
    Assign,
    BinOp,
    Block,
    Compound,
    NodeVisitor,
    NoOp,
    Num,
    ProcedureDeclaration,
    Program,
    Type,
    UnaryOp,
    Var,
    VarDeclaration,
)


class Interpreter(NodeVisitor):
    def __init__(self, text: str) -> None:
        self.parser = Parser(text)
        self.GLOBAL_SCOPE: dict[str, Any] = {}

    def visit_BinOp(self, node: BinOp) -> int | float:
        left = self.visit(node.left)
        right = self.visit(node.right)
        if node.op.type == TokenType.PLUS:
            return left + right
        if node.op.type == TokenType.MINUS:
            return left - right
        if node.op.type == TokenType.MUL:
            return left * right
        if node.op.type == TokenType.INTEGER_DIV:
            return left // right
        if node.op.type == TokenType.FLOAT_DIV:
            return left / right
        raise SemanticError(
            error_code=ErrorCode.INVALID_OPERATION,
            token=node.op,
            message=f"{ErrorCode.INVALID_OPERATION.value} -> {node.op.type}",
        )

    def visit_Num(self, node: Num) -> int | float:
        return node.value

    def visit_UnaryOp(self, node: UnaryOp) -> int | float:
        if node.op.type == TokenType.PLUS:
            return +self.visit(node.expr)
        if node.op.type == TokenType.MINUS:
            return -self.visit(node.expr)
        raise SemanticError(
            error_code=ErrorCode.INVALID_OPERATION,
            token=node.op,
            message=f"{ErrorCode.INVALID_OPERATION.value} -> {node.op.type}",
        )

    def visit_Compound(self, node: Compound) -> None:
        for child in node.children:
            self.visit(child)

    def visit_NoOp(self, node: NoOp) -> None:
        pass

    def visit_Assign(self, node: Assign) -> None:
        var_name = node.left.value
        self.GLOBAL_SCOPE[var_name] = self.visit(node.right)

    def visit_Var(self, node: Var) -> Any:
        var_name = node.value
        value = self.GLOBAL_SCOPE.get(var_name)
        if value is None:
            raise SemanticError(
                error_code=ErrorCode.ID_NOT_FOUND,
                token=node.token,
                message=f"{ErrorCode.ID_NOT_FOUND.value} -> {var_name}",
            )
        return value

    def visit_Program(self, node: Program) -> dict[str, Any]:
        self.visit(node.block)
        return self.GLOBAL_SCOPE

    def visit_Block(self, node: Block) -> None:
        for declaration in node.declarations:
            self.visit(declaration)
        self.visit(node.compound_statement)

    def visit_VarDeclaration(self, node: VarDeclaration) -> None:
        pass

    def visit_ProcedureDeclaration(self, node: ProcedureDeclaration) -> None:
        pass

    def visit_Type(self, node: Type) -> None:
        pass

    def interpret(self) -> dict[str, Any]:
        node = self.parser.parse()
        return self.visit(node)


def main() -> None:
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
