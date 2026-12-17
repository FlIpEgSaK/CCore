"""Independently replay and validate drone simulation output."""

import re
from dataclasses import dataclass

from model import Connection, MapData, Zone, ZoneRole, ZoneType


@dataclass(frozen=True)
class ValidationResult:
    """Report whether a simulation is valid and its first error, if any."""

    is_valid: bool
    turn_count: int
    errors: tuple[str, ...]


@dataclass(frozen=True)
class _TurnAction:
    """Describe one drone's validated destination during a turn."""

    destination: str
    connection: Connection
    starts_flight: bool
    uses_link_capacity: bool


class SimulationValidator:
    """Check simulation tokens against the map and evolving drone positions."""

    _DRONE_ID_PATTERN = re.compile(r"^D([0-9]+)$")

    @staticmethod
    def parse_turns(output: str) -> list[str]:
        """Split simulation text into non-empty turns with normalized spaces."""
        normalized_turns = [" ".join(line.split()) for line in output.splitlines()]
        return [turn for turn in normalized_turns if turn]

    def validate(
        self, map_data: MapData, turns: list[str]
    ) -> ValidationResult:
        """Replay the turns and return the first rule violation, if any."""
        start_zones = [
            zone for zone in map_data.zones if zone.role is ZoneRole.START
        ]
        end_zones = [
            zone for zone in map_data.zones if zone.role is ZoneRole.END
        ]
        if len(start_zones) != 1 or len(end_zones) != 1:
            return ValidationResult(
                False,
                len(turns),
                ("Turn 0: map must have exactly one start_hub and end_hub.",),
            )
        if map_data.drone_count <= 0:
            return ValidationResult(
                False,
                len(turns),
                ("Turn 0: map must contain at least one drone.",),
            )

        start_name = start_zones[0].name
        end_name = end_zones[0].name
        zones_by_name: dict[str, Zone] = {
            zone.name: zone for zone in map_data.zones
        }
        connections_by_endpoints: dict[frozenset[str], Connection] = {
            frozenset((connection.zone1, connection.zone2)): connection
            for connection in map_data.connections
        }
        positions: dict[int, str] = {
            drone_id: start_name
            for drone_id in range(1, map_data.drone_count + 1)
        }
        flights: dict[int, tuple[str, Connection]] = {}
        delivered: set[int] = set()

        for turn_number, turn in enumerate(turns, start=1):
            actions: dict[int, _TurnAction] = {}
            link_users: dict[frozenset[str], list[int]] = {}

            for token in turn.split():
                parts = token.split("-")
                drone_match = self._DRONE_ID_PATTERN.fullmatch(parts[0])
                if drone_match is None:
                    return self._invalid(
                        len(turns),
                        f"Turn {turn_number}: malformed drone token {token!r}.",
                    )

                drone_id = int(drone_match.group(1))
                if not 1 <= drone_id <= map_data.drone_count:
                    return self._invalid(
                        len(turns),
                        f"Turn {turn_number}: unknown drone D{drone_id}.",
                    )
                if drone_id in delivered:
                    return self._invalid(
                        len(turns),
                        f"Turn {turn_number}: drone D{drone_id} was already delivered.",
                    )
                if drone_id in actions:
                    return self._invalid(
                        len(turns),
                        f"Turn {turn_number}: drone D{drone_id} appears more "
                        "than once.",
                    )
                if len(parts) not in (2, 3) or any(not part for part in parts):
                    return self._invalid(
                        len(turns),
                        f"Turn {turn_number}: malformed token for drone "
                        f"D{drone_id}: {token!r}.",
                    )

                if drone_id in flights:
                    target, connection = flights[drone_id]
                    if len(parts) != 2 or parts[1] != target:
                        return self._invalid(
                            len(turns),
                            f"Turn {turn_number}: drone D{drone_id} must finish "
                            f"its restricted move by arriving at {target!r}.",
                        )
                    action = _TurnAction(target, connection, False, False)
                elif len(parts) == 2:
                    destination = parts[1]
                    zone = zones_by_name.get(destination)
                    if zone is None:
                        return self._invalid(
                            len(turns),
                            f"Turn {turn_number}: drone D{drone_id} moves to "
                            f"unknown zone {destination!r}.",
                        )
                    if zone.zone_type is ZoneType.BLOCKED:
                        return self._invalid(
                            len(turns),
                            f"Turn {turn_number}: drone D{drone_id} cannot enter "
                            f"blocked zone {destination!r}.",
                        )
                    current_zone = positions[drone_id]
                    candidate_connection = connections_by_endpoints.get(
                        frozenset((current_zone, destination))
                    )
                    if candidate_connection is None:
                        return self._invalid(
                            len(turns),
                            f"Turn {turn_number}: drone D{drone_id} has no "
                            f"connection from {current_zone!r} to {destination!r}.",
                        )
                    if zone.zone_type is ZoneType.RESTRICTED:
                        return self._invalid(
                            len(turns),
                            f"Turn {turn_number}: drone D{drone_id} must start "
                            f"a restricted flight to {destination!r}.",
                        )
                    action = _TurnAction(
                        destination,
                        candidate_connection,
                        False,
                        True,
                    )
                else:
                    zone1, zone2 = parts[1], parts[2]
                    candidate_connection = connections_by_endpoints.get(
                        frozenset((zone1, zone2))
                    )
                    if candidate_connection is None:
                        return self._invalid(
                            len(turns),
                            f"Turn {turn_number}: drone D{drone_id} has no "
                            f"connection between {zone1!r} and {zone2!r}.",
                        )
                    if (zone1, zone2) != (
                        candidate_connection.zone1,
                        candidate_connection.zone2,
                    ):
                        return self._invalid(
                            len(turns),
                            f"Turn {turn_number}: drone D{drone_id} used the "
                            "wrong zone order for connection "
                            f"{candidate_connection.name!r}.",
                        )
                    current_zone = positions[drone_id]
                    if current_zone == candidate_connection.zone1:
                        destination = candidate_connection.zone2
                    elif current_zone == candidate_connection.zone2:
                        destination = candidate_connection.zone1
                    else:
                        return self._invalid(
                            len(turns),
                            f"Turn {turn_number}: drone D{drone_id} is not at "
                            "either end of connection "
                            f"{candidate_connection.name!r}.",
                        )
                    destination_zone = zones_by_name.get(destination)
                    if destination_zone is None:
                        return self._invalid(
                            len(turns),
                            f"Turn {turn_number}: connection "
                            f"{candidate_connection.name!r} leads to unknown "
                            f"zone {destination!r} for drone D{drone_id}.",
                        )
                    if destination_zone.zone_type is ZoneType.BLOCKED:
                        return self._invalid(
                            len(turns),
                            f"Turn {turn_number}: drone D{drone_id} cannot enter "
                            f"blocked zone {destination!r}.",
                        )
                    if destination_zone.zone_type is not ZoneType.RESTRICTED:
                        return self._invalid(
                            len(turns),
                            f"Turn {turn_number}: drone D{drone_id} can use a "
                            "three-part token only to enter a restricted zone.",
                        )
                    action = _TurnAction(
                        destination,
                        candidate_connection,
                        True,
                        True,
                    )

                actions[drone_id] = action
                if action.uses_link_capacity:
                    endpoints = frozenset(
                        (action.connection.zone1, action.connection.zone2)
                    )
                    link_users.setdefault(endpoints, []).append(drone_id)

            for drone_id in sorted(flights):
                if drone_id not in actions:
                    target, _ = flights[drone_id]
                    return self._invalid(
                        len(turns),
                        f"Turn {turn_number}: drone D{drone_id} must finish "
                        f"its restricted move by arriving at {target!r}.",
                    )

            for endpoints, users in link_users.items():
                connection = connections_by_endpoints[endpoints]
                link_capacity = connection.max_link_capacity
                if len(users) > link_capacity:
                    drone_id = users[link_capacity]
                    return self._invalid(
                        len(turns),
                        f"Turn {turn_number}: drone D{drone_id} exceeds shared "
                        f"capacity {link_capacity} on connection "
                        f"{connection.name!r}.",
                    )

            next_positions = positions.copy()
            next_flights = flights.copy()
            for drone_id, action in actions.items():
                if drone_id in flights:
                    next_flights.pop(drone_id)
                    next_positions[drone_id] = action.destination
                elif action.starts_flight:
                    next_positions.pop(drone_id)
                    next_flights[drone_id] = (
                        action.destination,
                        action.connection,
                    )
                else:
                    next_positions[drone_id] = action.destination

            zone_occupants: dict[str, list[int]] = {}
            for drone_id, zone_name in next_positions.items():
                if zone_name == end_name:
                    delivered.add(drone_id)
                    continue
                zone_occupants.setdefault(zone_name, []).append(drone_id)

            for zone_name, occupants in zone_occupants.items():
                zone_capacity = zones_by_name[zone_name].capacity
                if (
                    zone_capacity is not None
                    and len(occupants) > zone_capacity
                ):
                    moving_drones = [
                        drone_id
                        for drone_id, action in actions.items()
                        if action.destination == zone_name and not action.starts_flight
                    ]
                    offending_drone = (
                        moving_drones[-1]
                        if moving_drones
                        else occupants[zone_capacity]
                    )
                    return self._invalid(
                        len(turns),
                        f"Turn {turn_number}: drone D{offending_drone} exceeds "
                        f"capacity {zone_capacity} of zone {zone_name!r}.",
                    )

            positions = {
                drone_id: zone_name
                for drone_id, zone_name in next_positions.items()
                if zone_name != end_name
            }
            flights = next_flights

        if flights:
            drone_id = min(flights)
            target, _ = flights[drone_id]
            return self._invalid(
                len(turns),
                f"Turn {len(turns) + 1}: drone D{drone_id} must finish its "
                f"restricted move by arriving at {target!r}.",
            )
        if positions:
            drone_id = min(positions)
            return self._invalid(
                len(turns),
                f"Turn {len(turns)}: drone D{drone_id} was not delivered by "
                "the end.",
            )
        return ValidationResult(True, len(turns), ())

    @staticmethod
    def _invalid(turn_count: int, error: str) -> ValidationResult:
        """Build a failure result containing the first violation only."""
        return ValidationResult(False, turn_count, (error,))
