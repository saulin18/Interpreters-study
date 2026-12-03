import random

BONUS = 20
ENDINGS = [
    "{winner} kicked {loser}'s butt",
    "{loser} is crying",
    "{winner} is taking a nap over {loser}'s body",
    "{loser} ran away from {winner}",
    "{winner} defeated {loser}",
]


def announce(first_name, first_power, second_name, second_power):
    print(f"{first_name} has {first_power:g} power")
    print(f"{second_name} has {second_power:g} power")
    if first_power == second_power:
        print("It's a draw")
        return
    winner, loser = (first_name, second_name) if first_power > second_power else (second_name, first_name)
    print(random.choice(ENDINGS).format(winner=winner, loser=loser))
