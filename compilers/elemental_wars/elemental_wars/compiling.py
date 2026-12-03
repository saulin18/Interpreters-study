from lexer import tokenize
from nodes import check_semantics, draw
from parsing import parse


def compile_file(path, show_tokens=False, show_ast=False):
    with open(path, encoding="utf-8") as file:
        code = file.read()
    tokens = tokenize(code)
    if show_tokens:
        for token in tokens:
            print(token)
    program = parse(tokens)
    if show_ast:
        for card in program.cards:
            print(f"\n{card.name}.power")
            print("\n".join(draw(card.power)))
    errors = check_semantics(program)
    return program, errors
