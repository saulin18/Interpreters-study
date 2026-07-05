from pascal.symbols import SemanticAnalyzer
from pascal.symbols import VarSymbol
from parser_constants import AST
from call_stack import ARType
from call_stack import ActivationRecord
from parser_constants import ProcedureCall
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
from call_stack import CallStack


class Interpreter(NodeVisitor):
    def __init__(self, text: str) -> None:
        self.parser = Parser(text)
        self.call_stack = CallStack()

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
        var_symbol = node.left.symbol
        assert var_symbol is not None
        ar = self._get_activation_record(var_symbol)
        if ar is None:
            raise SemanticError(
                error_code=ErrorCode.UNEXPECTED_ERROR,
                token=node.left.token,
                message=f"{ErrorCode.UNEXPECTED_ERROR.value} -> {var_name} - Call stack is empty",
            )
        ar[var_name] = self.visit(node.right)

    def visit_Var(self, node: Var) -> Any:
        var_name = node.value
        var_symbol = node.symbol
        assert var_symbol is not None
        ar = self._get_activation_record(var_symbol)
        if ar is None:
            raise SemanticError(
                error_code=ErrorCode.UNEXPECTED_ERROR,
                token=node.token,
                message=f"{ErrorCode.UNEXPECTED_ERROR.value} -> {var_name} - Call stack is empty",
            )
        value = ar.get(var_name)
        if value is None:
            raise SemanticError(
                error_code=ErrorCode.ID_NOT_FOUND,
                token=node.token,
                message=f"{ErrorCode.ID_NOT_FOUND.value} -> {var_name}",
            )
        return value

    def visit_Program(self, node: Program):
        program_name = node.name.value

        ar = ActivationRecord(
            name=program_name,
            type=ARType.PROGRAM,
            nesting_level=1,
        )
        self.call_stack.push(ar)

        self.visit(node.block)

        self.call_stack.pop()

    def visit_Block(self, node: Block) -> None:
        for declaration in node.declarations:
            self.visit(declaration)
        self.visit(node.compound_statement)

    def visit_VarDeclaration(self, node: VarDeclaration) -> None:
        ar = self.call_stack.peek()
        assert ar is not None
        # Default value
        ar[node.var_node.value] = 0

    def visit_ProcedureDeclaration(self, node: ProcedureDeclaration) -> None:
        pass

    def visit_Type(self, node: Type) -> None:
        pass

    def visit_ProcedureCall(self, node: ProcedureCall) -> None:
        proc_name = node.proc_name

        proc_symbol = node.proc_symbol
        assert proc_symbol is not None

        ar = ActivationRecord(
            proc_name,
            ARType.PROCEDURE,
            proc_symbol.scope_level + 1,
            self.call_stack.peek(),
        )

        formal_params = proc_symbol.params
        # Actual params when the procedure is called
        actual_params = node.params

        for param_symbol, argument_node in zip(formal_params, actual_params):
            ar[param_symbol.name] = self.visit(argument_node)

        self.call_stack.push(ar)
        assert proc_symbol.block_ast is not None
        self.visit(proc_symbol.block_ast)

        self.call_stack.pop()

    def interpret(self) -> dict[str, Any]:
        node = self.parser.parse()
        SemanticAnalyzer().visit(node)
        return self.visit(node)
    
    def _get_activation_record(self, symbol: VarSymbol) -> ActivationRecord:
        ar = self.call_stack.peek()
        assert ar is not None
        
        offset = ar.nesting_level - symbol.scope_level
        
        for _ in range(offset):
            assert ar.static_link is not None
            ar = ar.static_link
            
        return ar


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
