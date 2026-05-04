from __future__ import annotations

from typing import Any, List, Union
from interpreters.pascal.lexer import Lexer, Token
from interpreters.pascal.lexer import (
    ASSIGN,
    INTEGER,
    PLUS,
    MINUS,
    EOF,
    MULT,
    INTEGER_DIV,
    LPAREN,
    RPAREN,
    DOT,
    BEGIN,
    END,
    ID,
    SEMI,
    VAR,
    COMMA,
    COLON,
    REAL,
    PROGRAM,
    REAL_CONST,
    INTEGER_CONST,
    FLOAT_DIV,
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


class Compound(AST):
    def __init__(self):
        self.children = []


class Assign(AST):
    def __init__(self, left: Var, right: AST, token: Token):
        self.left = left
        self.right = right
        self.token = token
        
class Program(AST):
    def __init__(self, name: Token, block: AST):
        self.name = name
        self.block = block
        
class Block(AST):
    def __init__(self, declarations: List[AST], compound_statement: AST):
        self.declarations = declarations
        self.compound_statement = compound_statement
        
class VarDeclaration(AST):
    def __init__(self, var_node: Token, type_node: Token):
        self.var_node = var_node
        self.type_node = type_node
        
class Type(AST):
    def __init__(self, token: Token):
        self.token = token
        self.value = token.value

class NoOp(AST):
    pass


class Var(AST):
    def __init__(self, token: Token):
        self.token = token
        self.value = token.value


class Parser:
    def __init__(self, text: str):
        self.lexer = Lexer(text)
        self.current_token = self.lexer.get_next_token()

    def eat(self, token_type: str) -> None:
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            self.lexer.error()

    def program(self) -> AST:
        """program : compound_statement DOT""
        Parse the program and return the AST
        Returns:
            AST: The AST of the program
        """
        self.eat(PROGRAM)
        var_node = self.variable()
        self.eat(DOT)
        block_node = self.block()
        program_node = Program(var_node.token, block_node)
        return program_node
    
    def block(self) -> AST:
        declaration_nodes = self.declarations()
        compound_statement_node = self.compound_statement()
        node = Block(declaration_nodes, compound_statement_node)
        return node
    
    def declarations(self) -> List[AST]:
        declarations = []
        if self.current_token.type == VAR:
            self.eat(VAR)
            while self.current_token.type == ID:
                var_decl = self.variable_declaration()
                declarations.extend(var_decl)
                self.eat(SEMI)

        return declarations
    
    def variable_declaration(self) -> List[AST]:
       
        var_nodes = [Var(self.current_token)] 
        self.eat(ID)
        
        while self.current_token.type == COMMA:
            self.eat(COMMA)
            var_nodes.append(Var(self.current_token))
            self.eat(ID)
            
        self.eat(COLON)
        type_node = self.type_spec()
        var_declarations = [VarDeclaration(var_node, type_node) for var_node in var_nodes]
        return var_declarations
    
    def type_spec(self) -> AST:
        token = self.current_token
        if self.current_token.type == INTEGER:
            self.eat(INTEGER)
        elif self.current_token.type == REAL:
            self.eat(REAL)
        return Type(token)

    def compound_statement(self) -> AST:
        """compound_statement : BEGIN statement_list END""
        Parse the compound statement and return the AST.
        Returns:
            AST: The AST of the compound statement
        """
        self.eat(BEGIN)
        nodes = self.statement_list()
        self.eat(END)
        root = Compound()
        for node in nodes:
            root.children.append(node)
        return root

    def statement_list(self) -> List[AST]:
        """statement_list : statement
        | statement SEMI statement_list""
        Parse the statement list and return the AST.
        Returns:
            List[AST]: The AST of the statement list
        """
        node = self.statement()
        results = [node]
        while self.current_token.type == SEMI:
            self.eat(SEMI)
            results.append(self.statement())
        if self.current_token.type == ID:
            self.lexer.error()
        return results

    def statement(self) -> AST:
        """statement : compound_statement
        | assignment_statement"""
        if self.current_token.type == BEGIN:
            return self.compound_statement()
        elif self.current_token.type == ID:
            return self.assignment_statement()

        return self.empty()

    def assignment_statement(self) -> AST:
        """assignment_statement : variable ASSIGN expr"""
        left = self.variable()
        assign_token = self.current_token
        self.eat(ASSIGN)
        right = self.expr()
        return Assign(left, right, assign_token)

    def variable(self) -> AST:
        """variable : ID"""
        node = Var(self.current_token)
        self.eat(ID)
        return node

    def empty(self) -> AST:
        """empty :"""
        return NoOp()

    def factor(self) -> Union[int, Num, UnaryOp]:

        if self.current_token.type == PLUS:
            token = self.current_token
            self.eat(PLUS)
            return UnaryOp(token, self.factor())
        if self.current_token.type == MINUS:
            token = self.current_token
            self.eat(MINUS)
            return UnaryOp(token, self.factor())
        
        if self.current_token.type == REAL_CONST:
            
            num_node = Num(self.current_token.value, self.current_token)
            self.eat(REAL_CONST)
            return num_node

        if self.current_token.type == LPAREN:
            self.eat(LPAREN)
            value = self.expr()
            self.eat(RPAREN)
            return value
        if self.current_token.type == INTEGER_CONST:
            num_node = Num(self.current_token.value, self.current_token)
            self.eat(INTEGER_CONST)
            return num_node

        return self.variable()

    def term(self) -> AST:
        node = self.factor()

        while self.current_token.type in (MULT, INTEGER_DIV, FLOAT_DIV):
            token = self.current_token
            self.eat(token.type)
            node = BinOp(node, token, self.factor())

        return node

    def expr(self) -> AST:
        node = self.term()
        while self.current_token.type in (PLUS, MINUS):
            token = self.current_token
            self.eat(token.type)
            node = BinOp(node, token, self.term())
           
        return node

    def parse(self) -> AST:
        node = self.program()
        if self.current_token.type != EOF:
            self.lexer.error()
        return node
    

