import argparse

from compiling import compile_file
from errors import ElementalError


def main():
    arguments = argparse.ArgumentParser(description="Elemental Wars: compile a file and show its errors")
    arguments.add_argument("file")
    arguments.add_argument("--tokens", action="store_true", help="show the tokens")
    arguments.add_argument("--ast", action="store_true", help="show the power of each card as a tree")
    options = arguments.parse_args()

    try:
        _, errors = compile_file(options.file, options.tokens, options.ast)
        for error in errors:
            print(error)
        if not errors:
            print("no errors")
    except ElementalError as error:
        print(error)


if __name__ == "__main__":
    main()
