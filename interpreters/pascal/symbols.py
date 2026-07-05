from __future__ import annotations
from parser_constants import ProcedureCall

from collections import OrderedDict
from typing import NoReturn

from errors import ErrorCode, SemanticError
from lexer_constants import TokenType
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
    UnaryOp,
    Var,
    VarDeclaration,
)


class Symbol:
    def __init__(self, name: str, type: Symbol | None = None, scope_level: int = 0) -> None:
        self.name = name
        self.type = type
        self.scope_level = scope_level

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        return self.__str__()


class BuiltInTypeSymbol(Symbol):
    """Built-in types from the lexer: INTEGER and REAL."""

    def __init__(self, name: str) -> None:
        super().__init__(name)

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name='{self.name}')>"


class ProcedureSymbol(Symbol):
    def __init__(self, name: str, block_ast: Block, params: list[VarSymbol] | None = None, ) -> None:
        super().__init__(name)
        self.params: list[VarSymbol] = params if params is not None else []
        self.block_ast: Block | None = block_ast
    

    def __str__(self) -> str:
        return (
            f"<{self.__class__.__name__}(name={self.name}, parameters={self.params})>"
        )

    def __repr__(self) -> str:
        return self.__str__()


class VarSymbol(Symbol):
    def __init__(self, name: str, type: Symbol) -> None:
        super().__init__(name, type)

    def __str__(self) -> str:
        return f"<{self.__class__.__name__}(name='{self.name}', type='{self.type}')>"

    def __repr__(self) -> str:
        return self.__str__()


class SymbolTable:
    def __init__(
        self,
        parent: SymbolTable | None = None,
        scope_name: str = "",
        scope_level: int = 0,
    ) -> None:
        self.symbols: OrderedDict[str, Symbol] = OrderedDict()
        self.scope_name = scope_name
        self.scope_level = scope_level
        self.parent = parent
        if parent is None:
            self.init_builtins()

    def init_builtins(self) -> None:
        self.define(BuiltInTypeSymbol(TokenType.INTEGER.value))
        self.define(BuiltInTypeSymbol(TokenType.REAL.value))

    def define(self, symbol: Symbol) -> None:
        symbol.scope_level = self.scope_level 
        self.symbols[symbol.name] = symbol

    def lookup(self, name: str, current_scope_only: bool = False) -> Symbol | None:
        symbol = self.symbols.get(name)
        if symbol is not None:
            return symbol
        if current_scope_only:
            return None 
        if self.parent is not None:
            return self.parent.lookup(name)
        return None


class SemanticAnalyzer(NodeVisitor):
    def __init__(self) -> None:
        self.current_scope: SymbolTable = SymbolTable(
            scope_name="builtins",
            scope_level=0,
        )

    def error(self, error_code: ErrorCode, token=None, message: str | None = None) -> NoReturn:
        raise SemanticError(
            error_code=error_code,
            token=token,
            message=message or error_code.value,
        )

    def _leave_scope(self) -> None:
        parent = self.current_scope.parent
        if parent is None:
            raise RuntimeError(f"Cannot leave scope {self.current_scope.scope_name}")
        self.current_scope = parent

    def visit_Block(self, node: Block) -> None:
        for declaration in node.declarations:
            self.visit(declaration)
        self.visit(node.compound_statement)

    def visit_Program(self, node: Program) -> None:
        print(f"ENTER scope: {node.name.value}")
        global_scope = SymbolTable(
            scope_name="global",
            scope_level=1,
            parent=self.current_scope,
        )
        self.current_scope = global_scope
        self.visit(node.block)
        self._leave_scope()
        print(f"LEAVE scope: {node.name.value}")

    def visit_BinOp(self, node: BinOp) -> None:
        self.visit(node.left)
        self.visit(node.right)

    def visit_Num(self, node: Num) -> None:
        pass

    def visit_UnaryOp(self, node: UnaryOp) -> None:
        self.visit(node.expr)

    def visit_Compound(self, node: Compound) -> None:
        for child in node.children:
            self.visit(child)

    def visit_NoOp(self, node: NoOp) -> None:
        pass

    def visit_VarDeclaration(self, node: VarDeclaration) -> None:
        type_name = node.type_node.value
        type_symbol = self.current_scope.lookup(type_name)
        if type_symbol is None:
            self.error(
                ErrorCode.INVALID_TYPE,
                token=node.type_node.token,
                message=f"{ErrorCode.INVALID_TYPE.value} -> {type_name}",
            )

        var_name = node.var_node.value
        if self.current_scope.lookup(var_name, current_scope_only=True) is not None:
            self.error(
                ErrorCode.DUPLICATE_ID,
                token=node.var_node.token,
                message=f"{ErrorCode.DUPLICATE_ID.value} -> {var_name}",
            )

        assert type_symbol is not None
        self.current_scope.define(VarSymbol(var_name, type_symbol))

    def visit_Assign(self, node: Assign) -> None:
        var_name = node.left.value
        var_symbol = self.current_scope.lookup(var_name)
        if var_symbol is None:
            self.error(
                ErrorCode.ID_NOT_FOUND,
                token=node.left.token,
                message=f"{ErrorCode.ID_NOT_FOUND.value} -> {var_name}",
            )
        
        assert var_symbol is not None
        node.left.symbol = var_symbol if isinstance(var_symbol, VarSymbol) else None
        self.visit(node.right)

    def visit_Var(self, node: Var) -> Symbol:
        var_name = node.value
        var_symbol = self.current_scope.lookup(var_name)
        if var_symbol is None:
            self.error(
                ErrorCode.ID_NOT_FOUND,
                token=node.token,
                message=f"{ErrorCode.ID_NOT_FOUND.value} -> {var_name}",
            )
        
        assert var_symbol is not None
        node.symbol = var_symbol if isinstance(var_symbol, VarSymbol) else None
        return var_symbol

    def visit_ProcedureDeclaration(self, node: ProcedureDeclaration) -> None:
        proc_name = node.name.value
        block = node.block
        proc_symbol = ProcedureSymbol(proc_name, block, [])
        self.current_scope.define(proc_symbol)
        

        print(f"ENTER scope: {proc_name}")
        procedure_scope = SymbolTable(
            scope_name=proc_name,
            scope_level=self.current_scope.scope_level + 1,
            parent=self.current_scope,
        )
        self.current_scope = procedure_scope

        # Insert parameters into the procedure scope
        for param in node.params:
            param_type = self.current_scope.lookup(param.type_node.value)
            if param_type is None:
                self.error(
                    ErrorCode.INVALID_TYPE,
                    token=param.type_node.token,
                    message=(
                        f"{ErrorCode.INVALID_TYPE.value} -> {param.type_node.value}"
                    ),
                )
            assert param_type is not None

            param_name = param.var_node.value
            if self.current_scope.lookup(param_name, current_scope_only=True) is not None:
                self.error(
                    ErrorCode.DUPLICATE_ID,
                    token=param.var_node.token,
                    message=f"{ErrorCode.DUPLICATE_ID.value} -> {param_name}",
                )

            var_symbol = VarSymbol(param_name, param_type)
            self.current_scope.define(var_symbol)
            proc_symbol.params.append(var_symbol)

        self.visit(node.block)
        self._leave_scope()
        print(f"LEAVE scope: {proc_name}")

    def visit_ProcedureCall(self, node: ProcedureCall) -> None:
        proc_symbol = self.current_scope.lookup(node.proc_name)

        if proc_symbol is None:
            self.error(
                ErrorCode.ID_NOT_FOUND,
                token=node.token,
                message=f"{ErrorCode.ID_NOT_FOUND.value} -> {node.proc_name}",
            )

        if not isinstance(proc_symbol, ProcedureSymbol):
            self.error(
                ErrorCode.INVALID_TYPE,
                token=node.token,
                message=f"{ErrorCode.INVALID_TYPE.value} -> {node.proc_name}",
            )

        if len(proc_symbol.params) != len(node.params):
            self.error(
                ErrorCode.INVALID_PARAMETERS,
                token=node.token,
                message=f"{ErrorCode.INVALID_PARAMETERS.value} -> {node.proc_name}",
            )

        node.proc_symbol = proc_symbol
        for param in node.params:
            self.visit(param)
        
      