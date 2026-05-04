from interpreters.pascal.lexer import FLOAT_DIV, INTEGER_DIV, MINUS, MULT, PLUS
from interpreters.pascal.parser import (
    BinOp,
    NodeVisitor,
    Parser,
    Num,
    UnaryOp,
    Compound,
    NoOp,
    Assign,
    Var,
    Program,
    Block,
    VarDeclaration,
    Type,
)



class Interpreter(NodeVisitor):
    def __init__(self, text: str):
        self.parser = Parser(text)
        self.GLOBAL_SCOPE = {}

    def visit_BinOp(self, node: BinOp) -> int:
        left = self.visit(node.left)
        right = self.visit(node.right)
        if node.op.type == PLUS:
            return left + right
        elif node.op.type == MINUS:
            return left - right
        elif node.op.type == MULT:
            return left * right
        elif node.op.type == INTEGER_DIV:
            return left // right
        elif node.op.type == FLOAT_DIV:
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

    def visit_Compound(self, node: Compound) -> None:
        for child in node.children:
            self.visit(child)

    def visit_NoOp(self, node: NoOp) -> None:
        pass

    def visit_Assign(self, node: Assign) -> None:
        var_name = node.left.value
        self.GLOBAL_SCOPE[var_name] = self.visit(node.right)

    def visit_Var(self, node: Var):
        var_name = node.value
        value = self.GLOBAL_SCOPE.get(var_name)
        if value is None:
            raise Exception(f"Variable {var_name} is not defined")
        return value

    def visit_Program(self, node: Program):
        self.visit(node.block)
        return self.GLOBAL_SCOPE

    def visit_Block(self, node: Block):
        for declaration in node.declarations:
            self.visit(declaration)
        self.visit(node.compound_statement)

    def visit_VarDeclaration(self, node: VarDeclaration):
        pass

    def visit_Type(self, node: Type):
        pass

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
