import random

players = [
    "Carolina",
    "filipe",
    "Tiago",
    "garcia",
    "André",
    "enzo",
    "Filipa",
]

print("\033[31mo-o Data Alchemist o-o\033[0m\n")

print(f"\033[34mInitial list of players\033[0m: {players}\n")

cap_players = [name.capitalize() for name in players]

originally_cap = [
    name for name in players
    if name[0] >= "A" and name[0] <= "Z"
]

scores = {
    name: random.randint(0, 100)
    for name in cap_players
}

average = sum(scores.values()) / len(scores)

high_score = {
    name: score
    for name, score in scores.items()
    if score > average
}

print(f"\033[32mAll Capitalized\033[0m: {cap_players}\n")
print(f"\033[33mOriginal Capitalized\033[0m: {originally_cap}\n")
print(f"\033[31mScore dictionary\033[0m: {scores}\n")
print(f"\033[30mAverage Scoring is\033[0m: {round(average, 2)}\n")
print(f"\033[35;1mPodium\033[0m: {high_score}\n")
print("\033[36mThis is it. :)\033[0m")
