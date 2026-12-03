"""Elemental Wars end to end. Each element and each card is a class, created with type."""
import argparse

from compiling import compile_file
from errors import ElementalError
from ring import BONUS, announce


class Element:
    name: str
    weak: list[str]
    strong: list[str]


class Fighter:
    name: str
    initial_power: float
    elements: list[type[Element]]

    def __init__(self):
        self.power = self.initial_power

    def advantage_over(self, other):
        score = 0
        for mine in self.elements:
            for theirs in other.elements:
                if theirs.name in mine.strong:
                    score += 1
                if theirs.name in mine.weak:
                    score -= 1
        return score


def build(program):
    elements = {}
    for element in program.elements:
        elements[element.name] = type(element.name, (Element,), {
            "name": element.name,
            "weak": [reference.name for reference in element.weak],
            "strong": [reference.name for reference in element.strong],
        })
    cards = {}
    for card in program.cards:
        cards[card.name] = type(card.name, (Fighter,), {
            "name": card.name,
            "initial_power": card.power.evaluate(),
            "elements": [elements[reference.name] for reference in card.elements],
        })
    return cards


def fight(first, second):
    score = first.advantage_over(second) - second.advantage_over(first)
    first.power += score * BONUS
    second.power -= score * BONUS
    announce(first.name, first.power, second.name, second.power)


def main():
    arguments = argparse.ArgumentParser(description="Elemental Wars, each card is a class")
    arguments.add_argument("file")
    arguments.add_argument("first")
    arguments.add_argument("second")
    options = arguments.parse_args()

    try:
        program, errors = compile_file(options.file)
        for error in errors:
            print(error)
        if errors:
            return
        cards = build(program)
        for name in (options.first, options.second):
            if name not in cards:
                print(f"there is no card named {name}")
                return
        first = cards[options.first]()
        second = cards[options.second]()
        fight(first, second)
    except ElementalError as error:
        print(error)


if __name__ == "__main__":
    main()
