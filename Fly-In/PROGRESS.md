# Fly-In progress

## Status and scope

Phase 0 now has a map-loading command line in `main.py`. Phase 1 (the map
models and parser) and Phase 2 (the independent simulation validator) are
implemented. Phase 3, including Dijkstra pathfinding and a solver, has **not**
been started.

The project instruction file mentioned earlier was not present. The current
implementation follows the map format, decisions, and constraints in the
project instructions supplied in the conversation.

## Classes and functions

### Map models in `model.py`

- `ZoneType` gives each zone one of the supported movement types: normal,
  blocked, restricted, or priority. Parser tests check that all four values are
  accepted for ordinary hubs.
- `ZoneRole` distinguishes the start, an ordinary hub, and the end. Parser
  tests cover all three roles; validator tests check endpoint rules.
- `Zone` stores a name, coordinates, role, metadata, and the source line where
  it appeared. Parser tests inspect its parsed fields; `test_validator.py`
  constructs zones directly to test validation.
- `Zone.capacity` returns `None` for a start or end, which means unlimited
  effective capacity. For ordinary hubs it returns the finite `max_drones`
  value, which defaults to 1. Parser and simulation capacity tests cover both
  cases.
- `Connection` stores both endpoint names in their original map-file order,
  the shared bidirectional capacity (default 1), and its source line.
  Parser tests check its defaults and ordering; simulation tests check shared
  capacity.
- `Connection.name` joins the endpoints in their original order with `-`.
  Parser tests assert that ordering is preserved.
- `MapData` groups the drone count, zones, connections, and source-line
  information used by whole-map validation. Parser and validator tests create
  and exercise it.

### Parsing and structural validation

- `MapFormatError` in `parser.py` represents an input or map-file error. Tests
  assert it is raised with a line number and readable cause.
- `MapParser` recognizes map declarations, converts them to model objects,
  checks declaration order, and reports syntax errors. The parser tests cover
  valid input and every specified malformed-input class.
- `MapParser.parse_file` reads UTF-8 map files. It converts file-system and
  decoding errors into a line-numbered `MapFormatError`. Tests cover missing
  files, directories, invalid UTF-8, and empty files.
- `MapParser.parse` processes comments and declarations in order. It requires
  the drone count first, checks that links refer only to earlier zones, and
  delegates whole-map checks when input ends. Parser tests cover ordering,
  malformed declarations, and exact error lines.
- `MapParser._parse_zone` converts a zone declaration, applies defaults, and
  rejects unsupported zone types. Parser tests check metadata, all zone types,
  names, and capacities.
- `MapParser._parse_connection` converts a link while preserving written
  endpoint order and applying the default capacity. Parser and simulation
  tests exercise both.
- `MapParser._parse_options` reads whitespace-separated `key=value` metadata
  and rejects malformed, repeated, empty, or unknown options. The malformed
  declaration tests cover these cases.
- `MapParser._parse_integer` converts coordinate metadata values and reports
  invalid integer options. Parser tests cover bad capacities; the parser's
  coordinate pattern rejects non-integer coordinates with their source line.
- `MapValidator` checks whole-map constraints that need all declarations.
  `MapParser` uses it before returning parsed data.
- `MapValidator.validate` checks positive drone/capacity values, unique zone
  names and links, one start and end, valid endpoints, and no self-links.
  It reports the source line of the offending declaration, or the end-of-file
  line when a required endpoint is missing. Parser and structural-validator
  tests cover these checks.

### Command line

- `main.main` accepts one map path, prints a usage or line-numbered error and
  returns a non-zero status on failure, or prints a summary on success.
  `test_main.py` checks success, usage, and file-error output. The Makefile
  supports `make run MAP=maps/easy/01_linear_path.txt`.

### Independent simulation validator

- `ValidationResult` is an immutable result with the validity flag, number of
  input turns, and first error (if any). Simulation tests assert both success
  and failure results.
- `_TurnAction` records a validated destination, the link being used, and
  whether the drone starts a restricted flight. `SimulationValidator.validate`
  creates these actions while parsing each turn; valid and invalid simulation
  tests exercise their effects.
- `SimulationValidator` replays turns using only `MapData`; it is separate
  from any solver. Its tests cover movement, delivery, zone and link capacity,
  and restricted-flight rules.
- `SimulationValidator.parse_turns` normalizes whitespace within each output
  line and ignores empty lines, including an empty output.
  `test_parse_turns_ignores_blank_lines_and_extra_whitespace` checks it.
- `SimulationValidator.validate` checks each turn as a simultaneous set of
  actions. It checks the drone and destination, connection, blocked and
  restricted zones, forced flight arrivals, shared link capacity, and
  post-turn zone occupancy. It stops at the first violation and requires all
  drones to be delivered. The simulation tests below cover its behavior.
- `SimulationValidator._invalid` builds a failure result containing one error.
  Every invalid simulation test checks the resulting error and its turn/drone.

### Test functions and how to run them

Run all tests with `pytest -q` from the project root.

In `test_parser.py`:

- `test_parses_all_available_maps` parses every `.txt` map under `maps/` and
  requires at least one map.
- `test_accepts_digit_first_dotted_and_unicode_zone_names` checks `1zone`,
  `zone.a`, and `sé_1`.
- `test_preserves_metadata_comments_defaults_and_connection_order` checks
  comments, metadata, finite defaults, endpoint capacity, and link order.
- `test_parses_supported_zone_types` checks all four zone categories and the
  default ordinary-zone capacity.
- `test_reports_map_errors_with_source_line` checks order errors, duplicate
  declarations and links, self-links, unknown or early zones, invalid
  capacities, endpoint counts, blocked endpoints, and non-positive drone
  counts with their expected lines.
- `test_reports_missing_endpoints_at_end_of_file` checks the EOF line used for
  a missing endpoint.
- `test_rejects_malformed_declarations` checks malformed syntax and metadata.
- `test_parse_file_reports_file_errors` checks missing, directory, binary, and
  empty files.

In `test_validator.py`:

- `test_accepts_a_structurally_valid_map` checks a valid model has no errors.
- `test_reports_invalid_counts_zones_and_connections` checks multiple
  line-numbered structural errors in one pass.

In `test_main.py`:

- `test_main_prints_map_summary` checks the successful map summary.
- `test_main_reports_usage_without_a_map` checks argument validation and no
  traceback output.
- `test_main_reports_file_errors_without_traceback` checks a missing path is
  reported without a traceback.

In `test_simulation_validator.py`:

- `_parse_map`, `_linear_map`, and `_restricted_map` build reusable map inputs
  for validator tests.
- `test_accepts_handmade_valid_simulations` checks complete outputs for the
  supplied linear, fork, and priority/restricted maps.
- `test_reports_unknown_drone` checks drone IDs outside the map's range.
- `test_reports_move_without_connection` checks that moves follow declared
  links.
- `test_reports_unknown_destination_zone` checks that a move cannot target a
  zone absent from the map.
- `test_reports_entry_into_blocked_zone` checks blocked destinations.
- `test_reports_zone_capacity_overflow` checks capacity after same-turn
  arrivals and departures.
- `test_reports_shared_link_capacity_overflow` checks a full connection.
- `test_requires_restricted_flight_to_finish_on_next_turn` checks that a flight
  cannot be left unfinished.
- `test_rejects_a_drone_moving_elsewhere_while_in_flight` checks that the
  forced next action is the restricted-zone arrival.
- `test_reports_undelivered_drone_at_end_of_output` checks incomplete output.
- `test_requires_map_order_for_restricted_flight_token` checks the required
  written connection order in a flight token.
- `test_counts_both_directions_of_a_swap_against_link_capacity` checks a
  two-drone swap on a capacity-one link.
- `test_restricted_link_capacity_counts_departure_and_arrival_turns` checks
  that a restricted flight uses link capacity on both turns.
- `test_requires_flight_token_to_enter_restricted_zone` checks the two-turn
  restricted-movement token shape.
- `test_parse_turns_ignores_blank_lines_and_extra_whitespace` checks output
  normalization.

## Assumptions recorded for peer review

- `None` from `Zone.capacity` represents unlimited start/end capacity. It is
  only an effective capacity; `max_drones` itself remains an integer field
  with default 1. A supplied endpoint `max_drones` value does not limit those
  endpoints.
- Connection capacities are one shared limit for traffic in both directions.
- A normal link movement uses link capacity in its one movement turn. A
  restricted link uses capacity both on its in-flight turn and on its arrival
  turn, as explicitly requested.
- A restricted token preserves the link's declared endpoint order, not the
  drone's travel direction. To infer travel direction, the validator compares
  the link's two endpoints with the drone's current zone; the other endpoint
  must be restricted. On the following turn the drone must use the
  restricted-zone arrival token.
- Zone occupancy is checked after all actions in the turn are applied. A drone
  leaving a zone frees its space during that same turn, and an in-flight drone
  occupies no zone.
- Blank output lines are ignored by `parse_turns`; each remaining non-blank
  line is one turn. A drone in flight at end-of-output is reported as missing
  its required next-turn arrival.
- No pathfinding algorithm is implemented in this phase. The later solver
  must use a hand-written Dijkstra algorithm with `heapq`; no graph library is
  used here.

## What I understood

- The parser handles textual shape and source order; structural validation
  checks properties that need the complete map.
- A typed model makes roles, movement types, capacities, and source locations
  explicit instead of repeatedly interpreting raw strings.
- Immutable data objects keep parsed declarations stable while independent
  validators inspect them.
- `None` can explicitly represent an unlimited effective capacity without
  confusing it with a missing finite-capacity value.
- A simulation validator is a replay/checker, not a planner: it starts from
  the specified initial state, applies each complete turn, and reports the
  first rule violation.
- Simultaneous movement means capacity is evaluated for the whole turn: zone
  departures free slots immediately, while opposite-direction link movements
  still share and consume one link limit.
- Restricted movement needs state across turns. A drone leaves zone occupancy
  while in flight, uses link capacity on both flight and arrival turns, and
  must appear with its arrival token next.

## Next phase

Phase 3 is pathfinding and scheduling. It has not been started; do not begin it
until requested.
