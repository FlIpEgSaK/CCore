import random


ACHIEVEMENTS = [
    'First Kill',
    'Bloodthirsty',
    'Miraculous',
    'Relentless',
    'Nuke',
    'Savior',
    'Scavanger',
    'Strategist',
    'High IQ',
    'Unstoppable',
    'Collector Supreme',
    'Untouchable',
    'Sharp Mind',
    'Hidden Path Finder',
]


def gen_player_achievements() -> set[str]:
    achievements: set[str] = set()
    amount = random.randint(4, 8)

    while len(achievements) < amount:
        index = random.randint(0, len(ACHIEVEMENTS) - 1)
        achievements.add(ACHIEVEMENTS[index])

    return achievements


alice = gen_player_achievements()
Marley = gen_player_achievements()
Kirk = gen_player_achievements()
Derek = gen_player_achievements()

all_achievements = set(ACHIEVEMENTS)

all_distinct = alice.union(Marley).union(Kirk).union(Derek)
common = alice.intersection(Marley).intersection(Kirk).intersection(Derek)

print("=== Achievement Tracker System ===")
print(f"Player Alice: {alice}\n")
print(f"Player Bob: {Marley}\n")
print(f"Player Charlie: {Kirk}\n")
print(f"Player Dylan: {Derek}\n")

print(f"\n[ALL DISTINCT ACHIEVEMENTS]\n|=>> {all_distinct} <<=|")
print(f"\nPlayer's Common achievements: {common}\n\n")

others = Marley.union(Kirk).union(Derek)
print(f"Only Alice has: {alice.difference(others)}\n")

others = alice.union(Kirk).union(Derek)
print(f"Only Bob has: {Marley.difference(others)}\n")

others = alice.union(Marley).union(Derek)
print(f"Only Charlie has: {Kirk.difference(others)}\n")

others = alice.union(Marley).union(Kirk)
print(f"Only Dylan has: {Derek.difference(others)}\n")

print(f"Alice is missing: {all_achievements.difference(alice)}\n")
print(f"Bob is missing: {all_achievements.difference(Marley)}\n")
print(f"Charlie is missing: {all_achievements.difference(Kirk)}\n")
print(f"Dylan is missing: {all_achievements.difference(Derek)}\n")

print("Keep Grinding!")
