from __future__ import annotations
from parser_constants import ProcedureCall


from errors import ErrorCode, ParserError
from lexer import Lexer
from lexer_constants import Token, TokenType
from parser_constants import (
    AST,
    Assign,
    BinOp,
    Block,
    Compound,
    NoOp,
    Num,
    Param,
    ProcedureDeclaration,
    Program,
    Type,
    UnaryOp,
    Var,
    VarDeclaration,
)


class Parser:
    def __init__(self, text: str) -> None:
        self.lexer = Lexer(text)
        self.current_token = self.lexer.get_next_token()

    def error(self, error_code: ErrorCode, token: Token | None = None) -> None:
        raise ParserError(
            error_code=error_code,
            token=token or self.current_token,
            message=f"{error_code.value} -> {token or self.current_token}",
        )

    def eat(self, token_type: TokenType) -> None:
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            self.error(ErrorCode.UNEXPECTED_TOKEN, self.current_token)

    def program(self) -> Program:
        """program : PROGRAM variable SEMI block DOT"""
        self.eat(TokenType.PROGRAM)
        var_node = self.variable()
        self.eat(TokenType.SEMI)
        block_node = self.block()
        program_node = Program(var_node, block_node)
        self.eat(TokenType.DOT)
        return program_node

    def block(self) -> Block:
        """block : declarations compound_statement"""
        declaration_nodes = self.declarations()
        compound_statement_node = self.compound_statement()
        return Block(declaration_nodes, compound_statement_node)

    def declarations(self) -> list[AST]:
        """declarations : (VAR (variable_declaration SEMI)+)*
                        | (PROCEDURE ID (LPAREN formal_parameter_list RPAREN)? SEMI block SEMI)*
                        | empty
        """
        declarations: list[AST] = []

        while self.current_token.type == TokenType.VAR:
            self.eat(TokenType.VAR)
            while self.current_token.type == TokenType.ID:
                declarations.extend(self.variable_declaration())
                self.eat(TokenType.SEMI)

        # Procedure declarations
        while self.current_token.type == TokenType.PROCEDURE:
            self.eat(TokenType.PROCEDURE)
            proc_name = Var(self.current_token)
            self.eat(TokenType.ID)

            params: list[Param] = []
            if self.current_token.type == TokenType.LPAREN:
                self.eat(TokenType.LPAREN)
                params = self.formal_parameter_list()
                self.eat(TokenType.RPAREN)

            self.eat(TokenType.SEMI)
            block_node = self.block()
            declarations.append(ProcedureDeclaration(proc_name, params, block_node))
            self.eat(TokenType.SEMI)

        return declarations

    def formal_parameter_list(self) -> list[Param]:
        """formal_parameter_list : formal_parameters
                                 | formal_parameters SEMI formal_parameter_list
                                 | empty
        """
        if self.current_token.type != TokenType.ID:
            return []

        param_nodes = self.formal_parameters()
        while self.current_token.type == TokenType.SEMI:
            self.eat(TokenType.SEMI)
            param_nodes.extend(self.formal_parameters())
        return param_nodes

    def formal_parameters(self) -> list[Param]:
        """formal_parameters : ID (COMMA ID)* COLON type_spec"""
        param_tokens = [self.current_token]
        self.eat(TokenType.ID)

        while self.current_token.type == TokenType.COMMA:
            self.eat(TokenType.COMMA)
            param_tokens.append(self.current_token)
            self.eat(TokenType.ID)

        self.eat(TokenType.COLON)
        type_node = self.type_spec()
        return [Param(Var(token), type_node) for token in param_tokens]
    
    def proc_call_statement(self) -> ProcedureCall:
        """proc_call_statement : ID LPAREN (expr (COMMA expr)*)? RPAREN"""
        proc_name = self.current_token.value
        self.eat(TokenType.ID)
        self.eat(TokenType.LPAREN)
        params = self.expr_list()
        self.eat(TokenType.RPAREN)
        return ProcedureCall(proc_name, params, self.current_token)
    
    def expr_list(self) -> list[AST]:
        """expr_list : expr (COMMA expr)*"""
        nodes: list[AST] = [self.expr()]
        while self.current_token.type == TokenType.COMMA:
            self.eat(TokenType.COMMA)
            nodes.append(self.expr())
        return nodes

    def variable_declaration(self) -> list[AST]:
        """variable_declaration : ID (COMMA ID)* COLON type_spec"""
        var_nodes = [Var(self.current_token)]
        self.eat(TokenType.ID)

        while self.current_token.type == TokenType.COMMA:
            self.eat(TokenType.COMMA)
            var_nodes.append(Var(self.current_token))
            self.eat(TokenType.ID)

        self.eat(TokenType.COLON)
        type_node = self.type_spec()
        return [VarDeclaration(var_node, type_node) for var_node in var_nodes]

    def type_spec(self) -> Type:
        """type_spec : INTEGER | REAL"""
        token = self.current_token
        if token.type == TokenType.INTEGER:
            self.eat(TokenType.INTEGER)
        elif token.type == TokenType.REAL:
            self.eat(TokenType.REAL)
        else:
            self.error(ErrorCode.INVALID_TYPE, token)
        return Type(token)

    def compound_statement(self) -> Compound:
        """compound_statement : BEGIN statement_list END"""
        self.eat(TokenType.BEGIN)
        nodes = self.statement_list()
        self.eat(TokenType.END)
        root = Compound()
        for node in nodes:
            root.children.append(node)
        return root

    def statement_list(self) -> list[AST]:
        """statement_list : statement
                          | statement SEMI statement_list
        """
        node = self.statement()
        results: list[AST] = [node]
        while self.current_token.type == TokenType.SEMI:
            self.eat(TokenType.SEMI)
            results.append(self.statement())
        if self.current_token.type == TokenType.ID:
            self.error(ErrorCode.UNEXPECTED_TOKEN, self.current_token)
        return results

    def statement(self) -> AST:
        """statement : compound_statement
                     | assignment_statement
                     | empty
        """
        if self.current_token.type == TokenType.BEGIN:
            return self.compound_statement()
        if self.current_token.type == TokenType.ID:
            return self.assignment_statement()
        elif self.current_token.type == TokenType.ID and self.lexer.peek() == "(":
            return self.proc_call_statement()
        return self.empty()

    def assignment_statement(self) -> Assign:
        """assignment_statement : variable ASSIGN expr"""
        left = self.variable()
        assign_token = self.current_token
        self.eat(TokenType.ASSIGN)
        right = self.expr()
        return Assign(left, right, assign_token)

    def variable(self) -> Var:
        """variable : ID"""
        node = Var(self.current_token)
        self.eat(TokenType.ID)
        return node

    def empty(self) -> NoOp:
        """empty :"""
        return NoOp()

    def factor(self) -> AST:
        """factor : PLUS factor
                  | MINUS factor
                  | INTEGER_CONST
                  | REAL_CONST
                  | LPAREN expr RPAREN
                  | variable
        """
        token = self.current_token

        if token.type == TokenType.PLUS:
            self.eat(TokenType.PLUS)
            return UnaryOp(token, self.factor())
        if token.type == TokenType.MINUS:
            self.eat(TokenType.MINUS)
            return UnaryOp(token, self.factor())
        if token.type == TokenType.REAL_CONST:
            self.eat(TokenType.REAL_CONST)
            return Num(token.value, token)
        if token.type == TokenType.INTEGER_CONST:
            self.eat(TokenType.INTEGER_CONST)
            return Num(token.value, token)
        if token.type == TokenType.LPAREN:
            self.eat(TokenType.LPAREN)
            node = self.expr()
            self.eat(TokenType.RPAREN)
            return node

        return self.variable()

    def term(self) -> AST:
        """term : factor ((MUL | INTEGER_DIV | FLOAT_DIV) factor)*"""
        node = self.factor()
        while self.current_token.type in (
            TokenType.MUL,
            TokenType.INTEGER_DIV,
            TokenType.FLOAT_DIV,
        ):
            token = self.current_token
            self.eat(token.type)
            node = BinOp(node, token, self.factor())
        return node

    def expr(self) -> AST:
        """expr : term ((PLUS | MINUS) term)*"""
        node = self.term()
        while self.current_token.type in (TokenType.PLUS, TokenType.MINUS):
            token = self.current_token
            self.eat(token.type)
            node = BinOp(node, token, self.term())
        return node

    def parse(self) -> Program:
        node = self.program()
        if self.current_token.type != TokenType.EOF:
            self.error(ErrorCode.UNEXPECTED_TOKEN, self.current_token)
        return node
