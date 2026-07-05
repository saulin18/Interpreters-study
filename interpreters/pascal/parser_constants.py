from __future__ import annotations

from typing import Any


from pascal.symbols import ProcedureSymbol, VarSymbol

from errors import ErrorCode, ParserError
from lexer_constants import Token


class AST:
    pass


class NodeVisitor:
    def visit(self, node: AST) -> Any:
        method_name = f"visit_{type(node).__name__}"
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node: AST) -> Any:
        raise ParserError(
            error_code=ErrorCode.INVALID_STATEMENT,
            message=f"No visit_{type(node).__name__} method",
        )


class BinOp(AST):
    def __init__(self, left: AST, op: Token, right: AST):
        self.left = left
        self.op = op
        self.right = right
        
    
class Var(AST):
    def __init__(self, token: Token, symbol: VarSymbol | None = None):
        self.token = token
        self.value: str = token.value
        self.symbol: VarSymbol | None = symbol


class Num(AST):
    def __init__(self, value: int | float, token: Token):
        self.value = value
        self.token = token


class UnaryOp(AST):
    def __init__(self, op: Token, expr: AST):
        self.op = op
        self.expr = expr


class Compound(AST):
    def __init__(self) -> None:
        self.children: list[AST] = []
        
    
class Block(AST):
    def __init__(self, declarations: list[AST], compound_statement: Compound):
        self.declarations: list[AST] = declarations
        self.compound_statement: Compound = compound_statement
        

class Type(AST):
    def __init__(self, token: Token):
        self.token = token
        self.value = token.value

class VarDeclaration(AST):
    def __init__(self, var_node: Var, type_node: Type):
        self.var_node = var_node
        self.type_node = type_node

    
class Assign(AST):
    def __init__(self, left: Var, right: AST, token: Token, symbol: VarSymbol | None = None):
        self.left = left
        self.right = right
        self.token = token
        self.symbol: VarSymbol | None = symbol
        
class Param(AST):
    def __init__(self, var_node: Var, type_node: Type):
        self.var_node = var_node
        self.type_node = type_node


class Program(AST):
    def __init__(self, name: Var, block: Block):
        self.name = name
        self.block = block
        
class ProcedureDeclaration(AST):
    def __init__(self, name: Var, params: list[Param], block: Block):
        self.name = name
        self.params = params
        self.block = block

class ProcedureCall(AST):
    def __init__(
        self,
        proc_name: str,
        params: list[AST],
        token: Token,
        proc_symbol: ProcedureSymbol | None = None,
    ) -> None:
        self.proc_name = proc_name
        self.params = params
        self.token = token
        self.proc_symbol: ProcedureSymbol | None = proc_symbol


class NoOp(AST):
    pass

