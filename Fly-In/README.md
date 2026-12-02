*This project has been created as part of the 42 curriculum by fida-sil.*

# Fly-In

## Description

Fly-In parses a typed graph of zones and bidirectional links, finds routes, and
builds a simultaneous-turn drone schedule. `main.py` prints one schedule line
per turn. `--visual` adds turn labels while preserving the normal schedule
tokens on stdout.

The architecture is intentionally layered:

- `model.py` stores immutable zones, connections, and map data.
- `parser.py` parses declarations and inline/full-line comments.
- `validator.py` validates whole-map structure.
- `scheduler.py` uses custom heapq Dijkstra-style routing and turn pipelining.
- `simulation_validator.py` independently replay-validates every schedule.

## Instructions

```sh
python3 main.py maps/easy/01_linear_path.txt
python3 main.py maps/easy/01_linear_path.txt --visual
make run MAP=maps/easy/01_linear_path.txt
make lint
make lint-strict
pytest -q
```

Invalid input, unsolvable maps, and validation failures are written to stderr
with `Error: ...` and a non-zero status.

## Algorithm

The scheduler uses custom heapq Dijkstra path finding with restricted zones
costing two turns and priority zones favored on ties. It pipelines drones
through capacity-aware chains, so capacity-one gates release their occupants
during the same turn as departure. Restricted flights are emitted as
`D<ID>-<from>-<destination>` and require the next-turn
`D<ID>-<destination>` arrival. Every schedule is replayed before output.

The challenger entry gates, bypass routing, convergence, and final capacity-one
gauntlet require 43 turns: 19 turns establish the first drone and 24 more
drones leave through the terminal single-file chain.

## Visual representation

`--visual` or `--color` prefixes terminal output with ANSI-colored turn labels.
It never changes or rewrites schedule tokens.

## Resources

- Classic graph shortest-path, heap priority queues, and time-expanded scheduling
  concepts.
- The 42 Fly-In Subject v2.0.
- AI assistance was used to draft, review, and refactor the parser, typed models,
  independent validator, scheduler, CLI, tests, and documentation.

## Example

Input:

```text
nb_drones: 2
start_hub: start 0 0
hub: middle 1 0
end_hub: goal 2 0
connection: start-middle
connection: middle-goal
```

Expected output:

```text
D1-middle
D1-goal D2-middle
D2-goal
```
