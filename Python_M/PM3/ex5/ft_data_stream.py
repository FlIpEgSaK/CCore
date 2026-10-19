import random
import typing


PLAYERS = [
    "Alice",
    "Bob",
    "Charlie",
    "Dylan",
    "Eve",
]

ACTIONS = [
    "attacked",
    "defended",
    "healed",
    "looted",
    "crafted",
    "explored",
]


def gen_event() -> typing.Generator[tuple[str, str], None, None]:
    while True:
        player_index = random.randint(0, len(PLAYERS) - 1)
        action_index = random.randint(0, len(ACTIONS) - 1)

        yield (PLAYERS[player_index], ACTIONS[action_index])


def consume_event(
    events: list[tuple[str, str]],
) -> typing.Generator[tuple[str, str], None, None]:
    while len(events) > 0:
        index = random.randint(0, len(events) - 1)
        event = events[index]
        del events[index]

        yield event


print("=== Data Stream Wizard ===")

stream = gen_event()

print("Generating 1000 events:")
for i in range(1000):
    print(f"event {i} - {next(stream)}")

small_stream = gen_event()

event_list = [next(small_stream) for _ in range(10)]

print("Generated event list:")
print(event_list)

print("Consuming events randomly:")
for event in consume_event(event_list):
    print(event)

print("Remaining event list:")
print(event_list)
