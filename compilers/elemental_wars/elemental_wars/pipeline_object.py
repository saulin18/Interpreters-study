"""Elemental Wars end to end. Each element and each card is an object, and each fighter points to its card."""
import argparse

from compiling import compile_file
from errors import ElementalError
from ring import BONUS, announce


class Element:
    def __init__(self, name, weak, strong):
        self.name = name
        self.weak = weak
        self.strong = strong


class Card:
    def __init__(self, name, initial_power, elements):
        self.name = name
        self.initial_power = initial_power
        self.elements = elements


class Fighter:
    def __init__(self, card):
        self.card = card
        self.power = card.initial_power

    def advantage_over(self, other):
        score = 0
        for mine in self.card.elements:
            for theirs in other.card.elements:
                if theirs.name in mine.strong:
                    score += 1
                if theirs.name in mine.weak:
                    score -= 1
        return score


def build(program):
    elements = {}
    for element in program.elements:
        elements[element.name] = Element(
            element.name,
            [reference.name for reference in element.weak],
            [reference.name for reference in element.strong],
        )
    cards = {}
    for card in program.cards:
        cards[card.name] = Card(
            card.name,
            card.power.evaluate(),
            [elements[reference.name] for reference in card.elements],
        )
    return cards


def fight(first, second):
    score = first.advantage_over(second) - second.advantage_over(first)
    first.power += score * BONUS
    second.power -= score * BONUS
    announce(first.card.name, first.power, second.card.name, second.power)


def main():
    arguments = argparse.ArgumentParser(description="Elemental Wars, each card is an object")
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
        first = Fighter(cards[options.first])
        second = Fighter(cards[options.second])
        fight(first, second)
    except ElementalError as error:
        print(error)


if __name__ == "__main__":
    main()
