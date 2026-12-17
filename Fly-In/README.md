*This project has been created as part of the 42 curriculum by fida-sil.*

# Fly-In

## Description

Fly-In parses a typed graph of zones and bidirectional links, finds routes, and
builds a simultaneous-turn drone schedule. `main.py` prints one schedule line
per turn. Terminal visual mode adds turn labels and destination-zone colors.
`make run-interactive` opens a local browser game with map selection and
pixel-art Portuguese scenery; it animates the same validated schedule without
changing route or simulation rules.

The architecture is intentionally layered:

- `model.py` stores immutable zones, connections, and map data.
- `parser.py` parses declarations and inline/full-line comments.
- `validator.py` validates whole-map structure.
- `scheduler.py` uses custom heapq time-expanded capacity-aware scheduling.
- `simulation_validator.py` independently replay-validates every schedule.

## Instructions

```sh
python3 main.py maps/easy/01_linear_path.txt
python3 main.py maps/easy/01_linear_path.txt --visual
python3 main.py maps/easy/01_linear_path.txt --capacity-info
make run MAP=maps/easy/01_linear_path.txt
make run-interactive
make lint
make lint-strict
pytest -q
```

Invalid input, unsolvable maps, and validation failures are written to stderr
with `Error: ...` and a non-zero status. The browser game uses only Python's
standard library on the backend and locally served HTML, CSS, and JavaScript;
it needs no Python GUI toolkit or third-party runtime package. Run it from the
project folder on Python 3.10+ with a desktop browser available:

```sh
make run-interactive
```

The app opens the browser automatically and binds its server to `127.0.0.1`
only. Keep the terminal process running while playing; press Ctrl+C there to
stop it. If the browser does not open automatically, the app prints its local
URL. `--capacity-info` writes the normal CLI's zone and shared-link limits to
stderr; the schedule remains unchanged on stdout.

## Algorithm explanation

The scheduler searches a time-expanded graph whose states are `(zone, turn)`.
It plans each drone against reservations for finite-capacity zones and shared
bidirectional links; priority zones break equal-arrival-time route ties.
Departing drones free their source-zone capacity in the same turn. Entering a
restricted zone takes two turns: the first token starts the flight and consumes
the connection's capacity, while the required arrival token on the next turn
occupies the restricted zone but does not consume that connection again. Every
complete schedule is independently replay-validated before output.

For each drone, the scheduler searches time-expanded `(zone, turn)` states,
including wait transitions, one-turn moves, and two-turn restricted flights.
With `V` zones, `E` connections, `D` drones, and a search horizon `H`, the
per-drone search is bounded by `O((V + E)H log(VH))`; the current sequential
reservation strategy runs one such search for each drone. This is a practical
capacity-aware heuristic, not a proof of global optimality for arbitrary maps.

The evaluation sheet requires each of the nine required maps to finish within
25% of its stated optimum, rounded up to a whole turn. The table shows the
optimum, the maximum permitted turn count, and the current verified result:

| Required map | Optimum | Maximum (ceil 1.25x) | Verified |
| --- | ---: | ---: | ---: |
| Linear path | 4 | 5 | 4 |
| Simple fork | 4 | 5 | 4 |
| Basic capacity | 4 | 5 | 4 |
| Dead end trap | 8 | 10 | 8 |
| Circular loop | 10 | 13 | 10 |
| Priority puzzle | 6 | 8 | 6 |
| Maze nightmare | 13 | 17 | 13 |
| Capacity hell | 16 | 20 | 16 |
| Ultimate challenge | 26 | 33 | 26 |

The optional 25-drone Impossible Dream challenger is solved in its reference
optimum of 43 turns. The exact-optimum bonus is also reached on all nine
required maps.

## Visual representation

`--visual` or `--color` adds ANSI turn labels and colors each movement token
using its destination zone's parsed color. It never changes or rewrites
schedule tokens. Common map color names are mapped to terminal colors; unknown
names use cyan as a readable fallback.

The browser game has route-class and map selectors, start/pause, step and reset
controls, adjustable flight pace, an animated pixel-art scene, and a live
fleet/capacity panel. Each drone is drawn as an original delivery quadcopter
with a parcel box. The panel shows cargo state, status, and that drone's
current zone occupancy or shared-link use against capacity. Pickup and
delivery transitions display readable event notices. **Expand map** opens a
larger in-page view while keeping the fleet/capacity panel visible; press
Escape or the close button to return.

When several stationary drones share a checkpoint, the scene draws one drone
there and a roster listing the drones present. A scene roster is placed only
where it clears every subject route and waypoint; when no such space is
available, the full roster appears in the capacity panel instead. Drones moving
that turn remain individually animated and leave the checkpoint roster.

The 640-by-360 scene uses an isometric projection of the subject map's exact
zone coordinates and connections. Street corridors follow those links, with
buildings arranged alongside them; hovering over a waypoint reveals its name,
capacity, and original coordinates. Static labels are kept to smaller maps so
busy routes stay readable. Scenery gains detail with map difficulty:
more compact buildings, textured ground and roofs, Portuguese shopfronts,
parks, residents, trees, and local animals, with taller city buildings in
Lisbon and Porto. The mountain route is set in Alvoco da Serra, and the optional
challenger uses Figueiró dos Vinhos. Faint local
streets are decorative; the bright route corridors alone represent the
subject's connections. This original scenery is illustrative rather than
georeferenced: it does not claim to reproduce real street layouts, and it does
not alter source coordinates, routes, schedules, or simulation rules.

For each drone, the start hub is the depot, its first visited intermediate hub
is used as a parcel pickup point, and the end hub is the customer. If a custom
route has no intermediate hub, the depot is used for pickup. Pre-flight,
pickup, and handover animations are visual-only frames: they add no scheduler
turns, waits, zones, or capacity changes. The interactive browser app is
separate from the normal CLI and its `--visual` mode. The optional
`--capacity-info` report remains available for the command-line solver.

## Resources

- [Python `heapq` documentation](https://docs.python.org/3/library/heapq.html):
  used for the scheduler's priority queues.
- [Python `dataclasses` documentation](https://docs.python.org/3/library/dataclasses.html):
  used for immutable map, validation, and visual-frame records.
- The supplied 42 Fly-In subject and map collection: used for the parser format,
  movement/capacity rules, and required benchmark cases.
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
