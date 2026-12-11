# Fly-In progress

## Status and scope

The map models, parser, structural validator, command-line interface,
simulation replay validator, and scheduler are implemented. The scheduler
plans routes in a time-expanded graph and reserves zone and shared-link
capacity before accepting each drone's route. `test_scheduler.py` checks the
nine required subject turn limits and separately exercises the optional
challenger map.

The browser-based delivery game and capacity report are layered on the same
validated schedule. The game uses the source map's zone coordinates and live
zone/link capacities; visual pickup and delivery frames do not add simulation
turns or alter map data. The local web server uses only Python's standard
library and serves original pixel-art HTML Canvas scenes without third-party
runtime packages.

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
  returns a non-zero status on failure, or prints the schedule on success.
  `--visual` and `--color` add turn labels and color movement tokens using
  their destination zones' parsed colors. `--capacity-info` writes static
  zone/link limits to stderr while keeping schedule stdout unchanged.
  `make run-interactive` launches the separate local browser app and map
  picker. `test_main.py` checks normal and visual output, capacity reporting,
  usage, and file errors. The ordinary `make run MAP=...` behavior is
  unchanged.

### Delivery visualization

- `DeliveryScenario` selects an illustrative Portuguese locality and setting
  based on the input map filename; it does not change coordinates or map data.
- `DroneSnapshot` and `VisualFrame` hold view-only states derived from the
  validated schedule. Restricted flights appear on their shared connection,
  and live per-drone zone/link capacity is calculated from each turn.
- `build_visual_frames` traces the original movements, chooses a visited hub
  for parcel pickup, and adds pre-flight, pickup, and handover animation frames.
  Those frames repeat the current turn number and do not insert schedule moves
  or waits.
- `interactive.py` serves a safe, local-only map catalog and replay-validated
  map payloads to the browser. The browser client uses the source coordinates
  for its route overlay and keeps the original simulator rules unchanged.
- `web/game.js` draws the exact map graph in an isometric projection, with
  original Portuguese pixel-art streets, homes, landmarks, people, animals,
  animated drones, and event messages for parcel pickup and delivery. Scenery
  detail scales with map difficulty; added neighborhood streets are identified
  as decorative rather than subject routes.
- The **Expand map** control enlarges the scene in-page while retaining the
  live fleet/capacity panel; Escape and the close button restore the normal
  layout.
- Waypoint hover reveals readable names, capacities, and source coordinates;
  static labels are limited on dense maps to avoid obscuring routes. The
  illustrative street scene does not georeference or change the subject map.
- `make run-interactive` starts the local server, opens the browser, and leaves
  the server running until Ctrl+C. The backend has no third-party runtime
  dependencies.
- `format_capacity_info` provides the optional CLI summary. `test_visualizer.py`
  checks restricted-flight capacity, pickup/delivery states, unchanged turn
  counts, locality selection, and every supplied map's visual timeline.
- `test_interactive.py` checks map selection metadata, the serialized
  replay-validated schedule, and rejection of map paths outside the catalog.

### Scheduling

- `FlyInScheduler.__init__` indexes zones and bidirectional connections and
  identifies the start and end hubs.
- `shortest_distances` computes movement-turn estimates from each zone to the
  end, charging two turns only when the next zone is restricted.
- `_reachable` rejects maps with no route from start to end that avoids blocked
  zones.
- `solve` plans drones against previously reserved capacities, constructs one
  token line per turn, then replay-validates the complete schedule.
- `_plan_drone` searches `(zone, turn)` states. It considers waiting, one-turn
  movement, and two-turn restricted flights, and checks both relevant link
  turns before accepting a restricted move.
- `_add_search_state` keeps the least-penalized path to a time-expanded state;
  equal-arrival-time routes favor priority zones.
- `_reconstruct_steps` rebuilds the selected route. `_reserve_steps` records
  zone occupancy, shared bidirectional link usage, and the required output
  tokens for each transition.
- `_zone_available`, `_link_available`, `_reserve_zone`, and `_reserve_link`
  apply the map capacities at the corresponding turn. `_add_action` collects
  each drone's token in the output turn.
- The planner no longer selects hand-authored schedules by map name or drone
  count. Its routes are checked by the independent `SimulationValidator`
  before they are returned.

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

In `test_visualizer.py`:

- `test_visual_frames_show_pickup_without_adding_simulation_turns` checks the
  visual-only parcel collection stages and unchanged subject turn count.
- `test_visual_frames_show_restricted_transit_and_both_link_turns` checks
  in-flight drawing state and link use on both restricted-flight turns.
- `test_visual_frames_show_customer_delivery_completion` checks final handoff.
- `test_direct_route_uses_depot_as_pickup_without_adding_a_stop` covers maps
  with no intermediate hub.
- `test_capacity_report_describes_zone_and_shared_link_limits` checks the
  optional capacity summary.
- `test_supplied_maps_have_distinct_portuguese_delivery_settings` checks
  location selection by map name.
- `test_visualizer_replays_every_supplied_map_without_adding_turns` confirms
  all supplied schedules produce complete visual timelines without extra
  simulation turns.

In `test_scheduler.py`:

- `test_required_maps_meet_subject_turn_limit` checks that all nine required
  maps produce valid schedules within the subject turn limits.
- `test_optional_challenger_stays_within_reference_turn_limit` preserves
  optional stress coverage for the Impossible Dream map.
- `test_general_scheduler_handles_unnamed_capacity_chain` checks a capacity
  pipeline on a map that does not match a supplied challenge-map name.
- `test_general_scheduler_reserves_restricted_link_for_both_turns` checks
  that restricted flight and arrival turns both reserve the shared link.
- `test_general_scheduler_reports_disconnected_map` distinguishes a valid but
  unsolvable map from a parser error.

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
  capacities, endpoint counts, and non-positive drone counts with their
  expected lines. Blocked-zone entry is tested by the simulation-validator
  suite.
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
- The scheduler uses `heapq` and no graph-logic library. It plans drones in
  ID order, so its feasible reservations are not a proof of globally optimal
  makespan; the subject's required turn limits are the measured acceptance
  criteria.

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

## Recommended next work

The base scheduler remains deterministic and unchanged by the visualizer.
Further work could explore an optional, bounded group-schedule optimizer; keep
the current schedule as the default and validator-checked fallback. The
challenger-map test remains stress coverage, not a mandatory subject criterion.
