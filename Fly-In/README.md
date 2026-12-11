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

## Algorithm

The scheduler searches a time-expanded graph whose states are `(zone, turn)`.
It plans each drone against reservations for finite-capacity zones and shared
bidirectional links; priority zones break equal-arrival-time route ties.
Departing drones free their source-zone capacity in the same turn. Entering a
restricted zone takes two turns and reserves its connection on both the
departure and arrival turns. Restricted flights are emitted as
`D<ID>-<from>-<destination>`, followed by `D<ID>-<destination>` on the next
turn. Every complete schedule is independently replay-validated before output.

The nine required maps are checked against the subject's maximum-turn targets:
6, 8, 6, 12, 15, 12, 30, 35, and 45 turns in map order. The 25-drone Impossible
Dream map is optional; the map collection documents a 45-turn reference
record. Its support is retained as an additional stress test, not a required
subject benchmark.

| Required map | Limit | Verified turns |
| --- | ---: | ---: |
| Linear path | 6 | 4 |
| Simple fork | 8 | 4 |
| Basic capacity | 6 | 4 |
| Dead end trap | 12 | 8 |
| Circular loop | 15 | 15 |
| Priority puzzle | 12 | 7 |
| Maze nightmare | 30 | 13 |
| Capacity hell | 35 | 16 |
| Ultimate challenge | 45 | 26 |

The optional Impossible Dream is currently solved in 43 turns. The reservation
planner finds feasible schedules but does not prove a globally minimal
makespan.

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

The 640-by-360 scene uses an isometric projection of the subject map's exact
zone coordinates and connections. Street corridors follow those links, with
buildings arranged alongside them; hovering over a waypoint reveals its name,
capacity, and original coordinates. Static labels are kept to smaller maps so
busy routes stay readable. Scenery gains detail with map difficulty:
more compact buildings, Portuguese shopfronts, parks, residents, trees, and
local animals, with taller city buildings in Lisbon and Porto. Faint local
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

- Classic graph shortest-path, heap priority queues, and time-expanded scheduling
  concepts.
- The supplied 42 Fly-In subject.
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
