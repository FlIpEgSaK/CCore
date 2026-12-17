# Fly-In: Complete Workflow and Function Study Guide

This guide follows the current project from input to output and explains how
its production functions and classes connect. It is intended for study and
oral defense. It describes the implementation in this repository; it does not
claim that the heuristic proves globally optimal schedules for every possible
map.

## Contents

1. [Project in one view](#1-project-in-one-view)
2. [Important rules and terms](#2-important-rules-and-terms)
3. [End-to-end execution flows](#3-end-to-end-execution-flows)
4. [Python models and functions](#4-python-models-and-functions)
5. [Browser JavaScript function catalogue](#5-browser-javascript-function-catalogue)
6. [Tests and what they prove](#6-tests-and-what-they-prove)
7. [Evaluation-sheet results](#7-evaluation-sheet-results)
8. [Oral-defense recap](#8-oral-defense-recap)

---

## 1. Project in one view

Fly-In reads a text map describing drones, zones, and bidirectional
connections. It converts the text into typed data, checks the map, plans
drone movements over turns while respecting capacities, independently
replays the plan, and prints it. A separate local browser app presents the
same validated schedule as an animated delivery story.

The graph vocabulary:

| Project term | Graph meaning | Example |
|---|---|---|
| Zone | Vertex / location | `start`, `hub`, `goal` |
| Connection | Undirected edge / pathway | `start-middle` |
| Drone | Agent moving between vertices | `D1` |
| Turn | One simultaneous movement step | One output line |

### Main files and responsibilities

| File | Main responsibility |
|---|---|
| `main.py` | Command-line arguments, orchestration, terminal output |
| `model.py` | Immutable typed map records and zone enums |
| `parser.py` | Text/file parsing; delegates whole-map checks |
| `validator.py` | Structural checks on a complete map |
| `scheduler.py` | Capacity-aware time-expanded path search and schedule construction |
| `simulation_validator.py` | Independent turn-by-turn schedule replay |
| `visualizer.py` | Capacity report and view-only delivery frames |
| `interactive.py` | Local HTTP app, map catalog, JSON payload generation |
| `web/index.html` | Browser controls and display elements |
| `web/game.css` | Layout, responsive behavior, and visual styling |
| `web/game.js` | Canvas scene, map UI, animation, roster, and live fleet panel |
| `test_*.py` | Automated checks for parser, validation, scheduling, CLI, and visuals |

### Object relationships

```text
MapParser
  ├─ creates Zone, Connection, and MapData records
  └─ calls MapValidator.validate(MapData)

FlyInScheduler(MapData)
  ├─ builds adjacency / connection lookups
  ├─ reserves zone and link capacity by turn
  └─ calls SimulationValidator.validate(MapData, schedule)

main.main(...)
  ├─ calls MapParser.parse_file(...)
  ├─ calls FlyInScheduler.solve()
  ├─ independently calls SimulationValidator.validate(...)
  ├─ optionally calls format_capacity_info(...)
  └─ prints the schedule or an error

interactive.run_interactive(...)
  └─ HTTP handler
      ├─ serves index.html, game.css, game.js
      ├─ returns the safe map catalog
      └─ selected-map API
          └─ _load_map_payload(...)
              ├─ parser → scheduler → replay validator
              ├─ build_visual_frames(...)
              └─ build_map_payload(...) → JSON → browser

web/game.js
  ├─ requests the catalog and selected map
  ├─ projects the supplied coordinates
  ├─ draws illustrative scenery plus the original graph
  └─ animates snapshots from the validated frame payload
```

---

## 2. Important rules and terms

### Zone roles are not zone types

- `ZoneRole` answers **where the zone belongs**: start, ordinary hub, or end.
- `ZoneType` answers **how movement behaves there**: normal, restricted,
  priority, or blocked.

### The four zone types

| Type | Movement rule |
|---|---|
| `normal` | Enter in one turn. |
| `restricted` | Enter in two turns: start a flight, then perform a required arrival on the next turn. |
| `priority` | Enter in one turn; the planner prefers it when arrival-time choices tie. It is not a zero-turn move. |
| `blocked` | Cannot be entered. |

The scheduler's priority penalty is a tie-break preference, not movement
duration. Priority destinations add penalty `0`; other reachable destination
types add penalty `1`.

### Zone capacity versus connection capacity

- An ordinary hub's `max_drones` limits how many drones occupy that hub after
  all actions for a turn have been applied. Its default is `1`.
- The start and end have `Zone.capacity is None`, meaning unlimited effective
  endpoint occupancy.
- A connection's `max_link_capacity` limits traversals of that one
  bidirectional connection during a turn. Traffic in either direction shares
  the same capacity. Its default is `1`.
- A turn is processed as a simultaneous batch. A drone leaving a capacity-1
  hub frees its place in that turn, so another drone can arrive in that same
  turn.

### Restricted-flight tokens and link usage

An ordinary move emits a destination token, such as `D1-middle`.

If a map declares `connection: start-slow` and `slow` is restricted, a flight
from `start` into `slow` uses:

```text
Turn 1: D1-start-slow
Turn 2: D1-slow
```

The three-part departure token uses the connection endpoint order written in
the map, even if the drone is travelling in the opposite direction. The
arrival token is mandatory. The departure starts a traversal and consumes
link capacity; the arrival completes the existing traversal and counts as
occupancy of the restricted zone. It does **not** consume link capacity a
second time.

### Validation stages are distinct

1. **Parsing:** does each text declaration have valid syntax and values?
2. **Structural validation:** does the complete map have unique names,
   endpoints, and valid connections/capacities?
3. **Scheduling:** can this planner find a capacity-feasible set of moves?
4. **Replay validation:** does the emitted schedule actually follow the rules?
5. **Output:** only after validation does the CLI print success output.

---

## 3. End-to-end execution flows

### CLI: `make run MAP=...`

The Makefile launches `python3 main.py $(MAP)`.

1. `main.main(argv)` parses the file argument and optional flags.
2. `MapParser.parse_file(path)` reads UTF-8 text and calls `parse(text)`.
3. `MapParser.parse(text)` strips comments/blank lines, recognizes
   declarations, and creates the model objects.
4. `MapValidator.validate(map_data)` checks map-wide structure.
5. `FlyInScheduler.solve()` first checks reachability, plans drones in ID
   order against reservations, builds one string per turn, then replay
   validates its schedule.
6. `main.main()` independently replay validates again at the CLI boundary.
7. On success, schedule lines go to stdout. Optional static capacity
   information goes to stderr. On failure, a readable error goes to stderr
   and the process returns non-zero.

`--visual`/`--color` adds ANSI decoration to the schedule tokens. It does not
change the scheduled moves. `--capacity-info` reports declared zone and link
limits; it is not a per-turn occupancy trace.

### Browser: `make run-interactive`

1. `interactive.main()` parses launcher flags and calls `run_interactive()`.
2. `run_interactive()` binds a `ThreadingHTTPServer` to `127.0.0.1`, prints
   the URL, and optionally opens the browser.
3. The handler serves the static browser assets and `/api/maps`.
4. The browser requests `/api/maps`, populates route classes and map choices,
   then requests `/api/maps/<known-map-id>`.
5. `_load_map_payload()` parses, schedules, and replay validates the selected
   map, then asks `build_visual_frames()` for display snapshots.
6. `build_map_payload()` serializes original zones/connections and snapshots
   as JSON. `web/game.js` projects the same source coordinates and displays
   the validated movement frames.
7. Pressing Escape or the map close button returns from the expanded scene;
   Ctrl+C stops the local server.

Browser scenery, pickup animations, and delivery handoff animations are
illustrative. They do not add simulator turns or modify source routes.

---

## 4. Python models and functions

### `model.py`: shared typed vocabulary

| Symbol | Job | Used by / connected to |
|---|---|---|
| `ZoneType` | Enum for `NORMAL`, `RESTRICTED`, `PRIORITY`, `BLOCKED`. | Parser converts metadata to it; scheduler and replay validator branch on it; visualizer/browser serialize its value. |
| `ZoneRole` | Enum for `START`, `HUB`, `END`. | Parser sets roles; validators require one start/end; scheduler identifies endpoints; visualizer selects pickup hubs. |
| `Zone` | Frozen dataclass for name, coordinates, role/type, color, declared capacity, and source line. | Created by `MapParser`; held in `MapData`; consumed by validation, scheduling, and visualization. |
| `Zone.capacity` | Returns `None` for start/end; otherwise returns `max_drones`. | Scheduler and replay validator use it for effective occupancy limits; browser payload and capacity report display it. |
| `Connection` | Frozen dataclass for two endpoints, shared capacity, and source line. | Created by parser; indexed by scheduler/validator; used to serialize route segments and link limits. |
| `Connection.name` | Formats endpoints in their original declared order as `zone1-zone2`. | Scheduler emits restricted-flight token text; validator checks token order; capacity report displays it. |
| `MapData` | Frozen aggregate of drone count, zones, connections, and source-line metadata. | Input to structural validator, scheduler, simulator validator, visualizer, CLI, and API builder. |

The data classes are immutable (`frozen=True`): downstream layers can read
the parsed map without changing its declarations.

### `parser.py`: text to typed map

| Symbol | Job | Connections |
|---|---|---|
| `MapFormatError` | Exception for malformed/unreadable map input. | Raised by parser; caught by CLI and HTTP handler for clear errors. |
| `MapParser` | Owns the grammar patterns and map-text conversion. | Called by CLI and interactive API; outputs `MapData`. |
| `MapParser.parse_file(path)` | Reads UTF-8; translates OS/decoding failures to a line-oriented `MapFormatError`; delegates text to `parse`. | CLI and `_load_map_payload()`. |
| `MapParser.parse(text)` | Strips comments and blank lines; enforces drone-count ordering; matches declarations; builds `MapData`; calls `MapValidator`; returns valid structure or raises. | Calls `_parse_zone`, `_parse_connection`, `MapValidator.validate`. |
| `MapParser._parse_zone(match, line_number)` | Reads role, name, integer coordinates, optional metadata, type, and capacity; creates `Zone`. | Called by `parse`; calls `_parse_options` and `_parse_integer`. |
| `MapParser._parse_connection(match, line_number)` | Reads endpoints and optional `max_link_capacity`; creates `Connection` while preserving written endpoint order. | Called by `parse`; calls `_parse_options` and `_parse_integer`. |
| `MapParser._parse_options(option_text, allowed_options, line_number)` | Parses whitespace-separated `key=value`; rejects malformed, repeated, empty, or unknown keys. | Used for zone and link metadata. |
| `MapParser._parse_integer(value, field, line_number, require_positive)` | Converts option text to integer and normally requires a positive value. | Used for capacities; coordinates are converted from regex-captured integer strings in `_parse_zone`. |

The parser checks syntax and declaration ordering; the structural validator
checks relationships that need the full map.

### `validator.py`: whole-map structural checks

| Symbol | Job | Connections |
|---|---|---|
| `MapValidator` | Checks rules requiring the complete map. | Instantiated by `MapParser.parse`; returns messages instead of printing. |
| `MapValidator.validate(map_data)` | Checks positive drone/capacity values, duplicate zone names, exactly one start/end, known connection endpoints, non-self links, and duplicate undirected connections. | Parser raises `MapFormatError` from the first returned error. Tests instantiate it directly too. |

Structural validity does not prove a route exists. The scheduler separately
checks reachability.

### `scheduler.py`: capacity-aware turn planner

| Symbol | Job | Connections |
|---|---|---|
| `SchedulingError` | Signals that a schedule cannot be produced within the configured horizon or map requirements. | Raised by scheduler; caught by CLI/API. |
| `_ScheduleStep` | Frozen internal record of resulting zone, turn, and optional traversed connection. `connection=None` represents waiting. | Created during path reconstruction; consumed by `_reserve_steps`. |
| `FlyInScheduler.__init__(map_data)` | Builds name-to-zone, adjacency, and unordered endpoint-pair connection lookups; identifies endpoints; initializes reservation/action tables. | Called by CLI and interactive payload loader. |
| `solve()` | Checks reachability; clears reservations; computes a bounded horizon; plans each drone in ascending ID order; assembles sorted turn tokens; replay validates result. | Calls `_reachable`, `_plan_drone`, and `SimulationValidator.validate`. Returns `list[str]`. |
| `_plan_drone(drone_id, horizon)` | Searches time-expanded `(zone, turn)` states using a heap. Considers waits, one-turn moves, and two-turn restricted flights; rejects blocked destinations and unavailable reservations; reconstructs and reserves the earliest feasible route for this drone. | Called once per drone from `solve`; calls capacity helpers, `_add_search_state`, `_reconstruct_steps`, `_reserve_steps`. |
| `_add_search_state(...)` | Keeps a lower-penalty predecessor for a state and pushes it onto the heap. Heap priority is earlier time, then priority penalty, then zone name. | Called by `_plan_drone`. |
| `_reconstruct_steps(initial, destination, previous)` | Follows predecessor states backwards and reverses the collected steps. | Called by `_plan_drone`; output goes into `_reserve_steps`. |
| `_reserve_steps(drone_id, steps)` | Reserves finite zone occupancy and link use by turn; emits normal tokens and two-part restricted-flight departure/arrival tokens. | Called after a feasible path is found. |
| `_zone_available(zone_name, turn_number)` | Tests whether a finite-capacity zone has a remaining slot at the end of a particular turn; `None` capacity is unlimited. | Called by search before wait/arrival transitions. |
| `_reserve_zone(zone_name, turn_number)` | Adds one use to the finite zone reservation counter. | Called by `_reserve_steps`. |
| `_link_available(key, turn_number)` | Checks the connection's shared bidirectional capacity for that turn. | Called by `_plan_drone` for the turn a traversal starts. |
| `_reserve_link(key, turn_number)` | Adds a traversal to a link/turn counter. | Called by `_reserve_steps`; restricted arrivals do not reserve again. |
| `_add_action(turn_number, drone_id, token)` | Stores a drone's output token in the per-turn action table. | Called by `_reserve_steps`; `solve()` turns the table into schedule lines. |
| `_reachable()` | Graph traversal from start to end while excluding blocked neighbors. | Called first by `solve`; fails fast on disconnected/unusable maps. |

#### Search design and limitation

The search state includes time because arriving at the same zone on different
turns has different capacity availability. The heap is ordered
lexicographically by `(turn, priority penalty, zone)`. Each drone is planned
against reservations made for earlier IDs. This gives a practical
capacity-aware heuristic; it is not a proof of globally minimal makespan on
arbitrary maps.

For a restricted movement, the scheduler checks/reserves the shared link on
the departure turn only. It also checks the restricted destination's zone
capacity at the later arrival turn.

### `simulation_validator.py`: independent schedule replay

| Symbol | Job | Connections |
|---|---|---|
| `ValidationResult` | Frozen result with validity flag, input turn count, and errors tuple. | Returned by simulator validator; checked by scheduler and CLI. |
| `_TurnAction` | Frozen parsed action: destination, connection, restricted-flight-start flag, and whether this action consumes link capacity. | Created per drone token inside `validate`. |
| `SimulationValidator` | Replays schedule independently from scheduler reservations. | Called by scheduler and CLI. |
| `_DRONE_ID_PATTERN` | Class regex requiring a token prefix like `D1`. | Used in `validate`. |
| `parse_turns(output)` | Static helper that normalizes whitespace and removes blank lines. | Available for callers converting raw output to turn strings. |
| `validate(map_data, turns)` | Initializes drone positions; validates every token/state; checks shared link use; applies all actions simultaneously; checks post-turn zone occupancy; requires all drones delivered and no flight unfinished. Returns first error. | Called by `solve`, `main`, and tests. |
| `_invalid(turn_count, error)` | Static constructor for a failed `ValidationResult`. | Used throughout `validate` for early exits. |

Each token is checked for its individual drone and movement legality. Then
shared constraints are checked across the whole turn: aggregate link capacity
and post-move zone occupancy.

### `visualizer.py`: display-only state and CLI report

| Symbol | Job | Connections |
|---|---|---|
| `_FrameAppender` | Protocol describing the nested callback signature used to append a frame. | Implemented by `add_frame` inside `build_visual_frames`. |
| `VisualizerError` | Signals invalid input detected while constructing display frames. | Caught by interactive HTTP handler. |
| `DeliveryScenario` | Frozen locality/region/setting labels for illustrative scenery. | Selected by `delivery_scenario`; serialized into browser payload. |
| `DroneSnapshot` | Frozen per-drone view state: location/transit, status, parcel, delivery, zone and link capacity data. | Stored in every `VisualFrame`; serialized by interactive API. |
| `VisualFrame` | Frozen display frame with turn number, title, visual-service marker, and drone snapshots. | Produced by `build_visual_frames`; consumed by browser. |
| `_SCENARIOS` / `_DEFAULT_SCENARIO` | Lookup from map filename to illustrated setting and fallback for unknown names. | Read by `delivery_scenario`. Does not alter map data. |
| `delivery_scenario(map_path)` | Selects illustration labels by filename. | Called by map catalog and payload builder. |
| `format_capacity_info(map_data)` | Formats declared zone capacities and shared link capacities as readable text. | Called by CLI `--capacity-info`; report goes to stderr. |
| `build_visual_frames(map_data, turns)` | Replays schedule into `VisualFrame` snapshots; tracks positions, flights, parcel state, delivery, and link/zone occupancy. Adds pre-flight/pickup/handover service frames without extra simulation turns. | Calls `_pickup_stops`, nested `add_frame`, and `_add_pickup_animation`; called by API loader. |
| Nested `add_frame(...)` | Counts occupants and snapshots all drones' current state into immutable `DroneSnapshot` and `VisualFrame` values. Can label visual-service frames separately. | Closure inside `build_visual_frames`; passed to `_add_pickup_animation`. |
| `_add_pickup_animation(...)` | Adds landing/opening, parcel-loaded, and compartment-closed visual states. | Mutates view-only status/parcel dictionaries and invokes `add_frame`. |
| `_pickup_stops(...)` | Reconstructs visited routes from tokens and selects each drone's first intermediate hub; falls back to start if none. | Called by `build_visual_frames`; adds no scheduler action. |

### `interactive.py`: local HTTP and JSON bridge

| Symbol | Job | Connections |
|---|---|---|
| `PROJECT_ROOT`, `MAP_ROOT`, `WEB_ROOT` | Resolve project, map, and static web directories relative to this module. | Used by catalog, handler, and launcher. |
| `JsonObject` | Type alias for JSON object dictionaries. | Used by payload and handler annotations. |
| `_LEVEL_LABELS` | Human-friendly labels for map-folder levels. | Used by catalog/payload and browser selectors. |
| `_map_title(path)` | Turns underscore-separated filename stem into a readable title. | Used in catalog and payload. |
| `discover_maps(maps_root)` | Recursively lists `.txt` maps, confirms resolved paths remain under map root, and produces IDs/level/scenario metadata. | Called once when constructing the request handler; browser reads its catalog. |
| `build_map_payload(...)` | Serializes scenario, map zones, connections, turn count, and all frames into JSON-compatible values. | Called by `_load_map_payload`; response consumed by `web/game.js`. |
| `_load_map_payload(map_id, map_path)` | Runs parse → schedule → replay validation → frame generation → payload serialization for one selected map. | Called by handler's selected-map API route. |
| `make_request_handler(maps_root, web_root)` | Builds an allow-listed map-ID table and static asset table; returns a nested HTTP handler class. | Called by `run_interactive` and API tests. |
| Nested `_send_bytes(body, content_type, status)` | Writes an HTTP response with headers and raw bytes. | Used by nested JSON and static responses. |
| Nested `_send_json(payload, status)` | Encodes JSON as UTF-8 and delegates to `_send_bytes`. | Used by nested `do_GET`. |
| Nested `do_GET()` | Routes catalog requests, known map IDs, and static asset paths; returns 404/422/500 responses with logging for I/O failures. | Browser HTTP entry point; selected maps invoke `_load_map_payload`. |
| `run_interactive(port, open_browser)` | Starts loopback-only `ThreadingHTTPServer`, prints URL, optionally opens browser, serves until Ctrl+C, closes socket. | Called by launcher `main`. |
| `main(argv)` | Parses `--port` and `--no-browser`, catches startup OS errors, returns process status. | Makefile `run-interactive` launches this module. |

The map ID is matched against the catalog built from files under the map root;
the browser cannot choose an arbitrary filesystem path.

### `main.py`: command-line details

| Symbol | Job | Connections |
|---|---|---|
| `_ANSI_COLOR_CODES` | Names-to-ANSI escape code lookup. | Read by `_visual_token`. |
| `_visual_token(token, zone_colors)` | Finds a token's destination name and wraps the token in parsed destination color, with cyan fallback. | Called by `main` only for `--visual`/`--color`. |
| `main(argv)` | CLI controller: parses flags, invokes parser/scheduler/replay validator, optionally reports capacity, then prints plain or colored schedule. | Called by `if __name__ == "__main__"`; process exits using its returned status. |

---

## 5. Browser JavaScript function catalogue

The browser logic lives in `web/game.js`. `state` holds selected map,
current frame, playback status, projected coordinates, scenery layout, and
roster layout. `ui` caches DOM elements from `web/index.html`; CSS rules in
`web/game.css` style those elements.

### Setup, map selection, projection, and scene layout

| Function | Job | Main connections |
|---|---|---|
| `setError(message)` | Shows/hides the error banner. | Used when map loading or initialization fails. |
| `resizeCanvasDisplay()` | Scales the fixed 640×360 canvas to fit its wrapper. | Called on resize, via `ResizeObserver`, and after expansion. |
| `requestJson(url)` | Fetches JSON, parses it, throws on HTTP error. | Used by `initialize` and `loadSelectedMap`. |
| `populateLevels()` | Builds route-class options from catalog levels. | Called by `initialize`. |
| `populateMaps()` | Filters maps to selected class and builds map options. | Called by `initialize` and level-change callback. |
| `updateButtons()` | Enables/disables controls and sets play/pause/replay label. | Called after selection, frame changes, reset, and playback changes. |
| `setMapExpanded(expanded)` | Toggles expanded-layout CSS class and accessible button labels. | Called by expand button/Escape; resizes after layout changes. |
| `loadSelectedMap()` | Requests selected map payload, builds coordinate projection and scene layout, updates labels/messages, renders initial frame. | Calls `requestJson`, `buildProjection`, `makeSceneLayout`, `renderFrame`. |
| `buildProjection(zones)` | Isometrically transforms source x/y coordinates, normalizes into canvas bounds, returns zone-name→point Map. | Called during selected-map loading. |
| `projectZone(zone)` | Looks up a zone's projected canvas point. | Used by roads, labels, drone animation, hover, and roster placement. |
| `rect(ctx, x, y, width, height, color)` | Pixel-aligned filled rectangle primitive. | Used by almost every drawing routine. |
| `polygon(ctx, points, color)` | Fills a polygon on canvas. | Used by ground, buildings, landmarks, parks, animals. |
| `routeSegments(mapData)` | Converts subject connections into projected line segments. | Used by `makeSceneLayout`; these are the real route corridors. |
| `distanceToSegment(point, from, to)` | Computes minimum Euclidean distance to a clamped point on a segment. | Used by `distanceFromRoutes`. |
| `distanceFromRoutes(point, segments)` | Returns distance to the nearest supplied route segment. | Used to keep scenery and title away from routes. |
| `addSceneBuildings(candidates, limit, style, occupied, buildings, segments)` | Greedily picks spaced building points away from route corridors, then creates varied building records. | Called twice by `makeSceneLayout`. |
| `overlapsPark(point, park, margin)` | Tests whether a point falls inside a park rectangle plus margin. | Used when laying out parks and scenery. |
| `makeParks(style, segments)` | Chooses spaced park locations farther from routes; number/style follows difficulty. | Called by `makeSceneLayout`. |
| `makeSceneLayout(mapData)` | Chooses locality style and difficulty; creates projected routes, parks, buildings, landmark, trees, people, animals. | Called by `loadSelectedMap`; result is consumed by scene drawing. |

### Pixel-art scene drawing

| Function | Job | Main connections |
|---|---|---|
| `drawGround(ctx, style)` | Draws base terrain, pixel texture, and locality-dependent water/mountain/stone. | Called by `drawPixelScene`; uses `rect`, `polygon`, `localityIsMountain`. |
| `drawSecondaryStreets(ctx, style)` | Draws faint decorative neighborhood streets, not subject routes. | Called by `drawPixelScene`; deliberately stylistically distinct from route corridors. |
| `drawPark(ctx, park, style, index)` | Paints grass path, bench/sign, trees, and optional playground detail. | Called by `drawPixelScene`; calls `drawTree`. |
| `localityIsMountain(style)` | Identifies goat/sheep scenery styles. | Used by ground rendering. |
| `drawIsometricBuilding(ctx, building, style)` | Draws isometric faces, texture, windows, shop signs, and optional high-rise spire. | Called by `drawPixelScene`; uses canvas primitives. |
| `drawTree(ctx, point, style, index)` | Draws pixel-art trunk, shadow, and foliage. | Called by scene and park renderers. |
| `drawPerson(ctx, point, index)` | Draws a small resident with seeded clothing/skin palette. | Called by `drawPixelScene`. |
| `drawAnimal(ctx, point, kind, index)` | Draws locality-selected animal, with bird and land-animal branches. | Called by `drawPixelScene`. |
| `drawLandmark(ctx, point, style)` | Draws a locality landmark variant such as castle, temple, bridge, tower, boat, mountain/waterfall, cathedral, or chapel. | Called by `drawPixelScene`. |
| `drawSceneTitle(ctx, locality, style, segments)` | Places locality/region title in the top area that is farther from routes. | Called last by `drawPixelScene`. |
| `drawPixelScene(ctx, locality, layout)` | Composes ground, decorative streets, parks, bright subject route corridors, buildings, people, animals, landmark, and title. | Called by `drawWorld`; reads `state.mapData` for graph density. |

### Graph and drone rendering

| Function | Job | Main connections |
|---|---|---|
| `zoneColor(zone)` | Selects node color based on role/type/metadata. | Used by `drawNetwork` and zone labels. |
| `drawZoneLabel(ctx, zone, point, occupiedLabels)` | Chooses a non-overlapping label position and draws readable zone name. | Called by `drawNetwork`; avoids other labels. |
| `drawNetwork(ctx)` | Draws route capacity badges on smaller maps, all nodes, occupancy/hover/pickup marks, and eligible labels. | Called after scenery, before drones, by `drawWorld`. |
| `dronePoint(drone, progress)` | Interpolates drone position through normal movement or restricted transit. | Used by `drawWorld` for moving drones. |
| `droneIsMoving(drone)` | Compares current and previous snapshots to identify movement/in-flight state. | Used by roster grouping and drawing. |
| `segmentIntersectsRect(from, to, target, padding)` | Slab-style segment/rectangle intersection check with a clearance margin. | Used to reject roster positions that cover a route. |
| `rosterOverlaps(roster, other, padding)` | Tests overlap between two roster rectangles. | Used by `findRosterPlacement`. |
| `findRosterPlacement(zone, width, height, occupiedRosters)` | Searches nearby then scene-grid candidates; rejects boxes over nodes, routes, or rosters; returns null if unsafe. | Called by `calculateRosterLayout`. |
| `calculateRosterLayout(frame)` | Groups stationary drones by zone, tracks moving drones' start zones, places route-safe rosters, prepares fallback groups. | Called by `renderFleet`; consumed by `drawWorld`. |
| `drawDroneRoster(ctx, zone, drones, roster)` | Paints one checkpoint roster and the colored drone ID tokens inside it. | Called by `drawWorld` only for a safe on-canvas placement. |
| `drawDrone(ctx, x, y, drone, timestamp, showLabel)` | Draws animated quadcopter, rotors, parcel color, and optional ID label. | Called by `drawWorld` for parked representatives and individual movers. |
| `drawWorld(timestamp, progress)` | Clears canvas and composes scene → network → rosters/parked drones → moving drones. | Called by `renderFrame`; this preserves visible moving sprites. |

### Fleet panel, messages, playback, and events

| Function | Job | Main connections |
|---|---|---|
| `formatCapacity(drone)` | Chooses LINK occupancy if snapshot has link capacity; otherwise formats zone occupancy/capacity. | Called by `renderFleet`. |
| `renderFleet(frame)` | Updates delivered/airborne/cargo totals, calculates rosters, sends unsafe-to-place rosters to side panel, builds one live card per drone. | Called once when frame index changes in `renderFrame`. |
| `setDeliveryNotice(kind, title, detail)` | Updates accessible delivery message, icon, and styling kind. | Called on reset/load and by `updateDeliveryNotice`. |
| `updateDeliveryNotice(frame)` | Compares frame to previous frame and detects parcel pickup/delivery transitions. | Called by `renderFrame`; invokes `setDeliveryNotice`. |
| `renderFrame(progress, timestamp)` | Updates caption, turn count, messages, fleet, buttons when frame changes, then redraws canvas. | Called by animation, stepping, reset, and map load. |
| `handleCanvasPointerMove(event)` | Finds nearest node; updates tooltip with role, source coordinate, capacity, and hover highlight. | Canvas `pointermove` handler; redraws only when hovered zone changes. |
| `clearCanvasHover()` | Hides tooltip and removes hover highlight. | Canvas `pointerleave` handler. |
| `animationTick(timestamp)` | Calculates interpolation progress, renders, advances frame at interval end, stops on final frame. | Requested recursively with `requestAnimationFrame` by `startPlayback`. |
| `startPlayback()` | Toggles pause/start; restarts from first frame after completion. | Start button callback; calls `animationTick` and updates UI. |
| `stepFrame()` | Advances one frame when playback is stopped. | Next button callback; calls `renderFrame`. |
| `resetPlayback()` | Stops playback, returns to frame zero, resets delivery message and buttons. | Reset button callback; calls `renderFrame`. |
| `initialize()` | Fetches catalog, fills selectors, binds all controls/events, initializes speed and selected map; reports startup errors. | Called once at end of script; calls `requestJson`, population, selection, and rendering functions. |

### How the route-safe roster works

`calculateRosterLayout()` groups only drones parked at a zone. `findRosterPlacement()`
tests candidate boxes against all projected nodes, every original subject route
segment (with padding), and already-placed rosters. If no candidate is safe,
the group is placed in the capacity panel by `renderFleet()`. `drawWorld()`
renders one representative sprite for a parked group and still renders every
moving drone individually. None of this changes the frame data or scheduler.

---

## 6. Tests and what they prove

Tests check behavior for supplied cases; they do not prove correctness for all
possible maps.

| Test file | Coverage |
|---|---|
| `test_parser.py` | All map files parse; name formats; comments/defaults/order; zone types; line-numbered errors; malformed options/files. |
| `test_validator.py` | Valid map acceptance and structural errors including duplicates, endpoint count, invalid capacities, unknown/self connections. |
| `test_scheduler.py` | Nine required map turn targets and exact optima; 43-turn challenger; generic capacity chain; restricted-flight capacity; disconnected graph. |
| `test_simulation_validator.py` | Handwritten valid schedules and invalid tokens/moves; blocked zones; simultaneous zone/link capacities; huge capacities; restricted flight; delivery completion. |
| `test_main.py` | Schedule output, terminal colors, capacity info on stderr, usage and file errors. |
| `test_visualizer.py` | Pickup and delivery service frames, unchanged turn count, restricted movement occupancy, scenario labels, capacity report, all supplied maps. |
| `test_interactive.py` | Catalog metadata, selected-map JSON and validated frames, and rejection of paths outside the map catalog. |

### Named test helpers and notable cases

- Parser: `test_parses_all_available_maps`,
  `test_accepts_digit_first_dotted_and_unicode_zone_names`,
  `test_preserves_metadata_comments_defaults_and_connection_order`,
  `test_parses_supported_zone_types`, `test_reports_map_errors_with_source_line`,
  `test_reports_missing_endpoints_at_end_of_file`,
  `test_rejects_malformed_declarations`, and
  `test_parse_file_reports_file_errors`.
- Structural validator: `test_accepts_a_structurally_valid_map` and
  `test_reports_invalid_counts_zones_and_connections`.
- Scheduler: `test_required_maps_meet_subject_turn_limit`,
  `test_required_maps_match_exact_optimum_bonus`,
  `test_optional_challenger_stays_within_reference_turn_limit`,
  `test_general_scheduler_handles_unnamed_capacity_chain`,
  `test_general_scheduler_counts_restricted_link_when_flight_starts`, and
  `test_general_scheduler_reports_disconnected_map`.
- Replay: covers unknown/duplicate drones, unknown destinations, missing
  connections, blocked entry, zone overflow, shared link overflow including
  opposite directions, very large capacities, forced restricted arrival,
  endpoint-order token syntax, and unfinished delivery.
- Browser/API: confirms catalog data, serialized routes/frames, and that
  outside-catalog map paths are rejected.

Current checked status in this workspace: `pytest -q` reports 85 passing tests;
`make lint` runs Flake8 and MyPy and passes. Re-run these before submission
because code may change after this guide is written.

---

## 7. Evaluation-sheet results

The current evaluation sheet says each of the nine required maps must finish
within `ceil(1.25 × optimum)` turns. The implementation currently reaches each
listed exact optimum:

| Required map | Optimum/current turns | Maximum at 25% margin |
|---|---:|---:|
| Linear path | 4 | 5 |
| Simple fork | 4 | 5 |
| Basic capacity | 4 | 5 |
| Dead end trap | 8 | 10 |
| Circular loop | 10 | 13 |
| Priority puzzle | 6 | 8 |
| Maze nightmare | 13 | 17 |
| Capacity hell | 16 | 20 |
| Ultimate challenge | 26 | 33 |

The challenger is optional in the evaluation sheet; the current result is
43 turns, its stated reference optimum. Exact optimum on all nine required
maps is the separate exact-optimum bonus.

Be precise: achieving the supplied counts is evidence about these supplied
maps. The current scheduler plans drones sequentially by ID and does not
prove a globally optimal makespan for every arbitrary input graph.

---

## 8. Oral-defense recap

### Short project explanation

> Fly-In parses a typed map into immutable zones and bidirectional connections,
> validates the map structure, and plans drone movements in a time-expanded
> graph while reserving zone and shared-link capacity. It independently replays
> the completed schedule before printing one line per turn. The optional local
> browser app serializes that same validated schedule into visual frames and
> draws illustrative scenery without changing map coordinates or simulation
> rules.

### Common questions to rehearse

1. **What is a zone versus a connection?** A zone is a graph vertex; a
   connection is a bidirectional edge.
2. **Why do endpoints have `capacity=None`?** `None` represents unlimited
   effective endpoint capacity; it is not zero or “unknown.”
3. **What is the difference between zone and link capacity?** Zone capacity
   counts post-turn occupancy; link capacity counts traversals during that
   turn, in either direction.
4. **How is a restricted move written?** Connection endpoints in declared map
   order start the flight; next turn must name the restricted destination.
   The departure consumes link capacity; arrival consumes zone capacity.
5. **How does the scheduler plan routes?** `_plan_drone()` searches
   `(zone, turn)` states with a heap, considering movement duration and the
   reservations made by earlier drones.
6. **Does a valid schedule mean globally optimal?** No. Replay validation
   proves rule compliance for that schedule; supplied benchmark results are
   separate evidence.
7. **Does browser scenery change the project map?** No. The graph overlay uses
   source coordinates and connections; buildings, parks, and neighborhood
   streets are decorative.
8. **Does a pickup animation add a simulation turn?** No. Service frames carry
   the current turn number and do not add movements or waits.

### Useful commands

```sh
make run MAP=maps/easy/01_linear_path.txt
python3 main.py maps/easy/01_linear_path.txt --visual
python3 main.py maps/easy/01_linear_path.txt --capacity-info
make run-interactive
pytest -q
make lint
```

The evaluation also includes a live-coding exercise. Be ready to locate
parsing/output code, add a small capacity-usage display for a zone and a
connection, and demonstrate it with a test case; the evaluator may ask you to
implement that during the defense.
