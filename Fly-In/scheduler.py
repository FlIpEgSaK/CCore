"""Pathfinding and turn scheduling for Fly-In maps."""

import heapq
from dataclasses import dataclass

from model import Connection, MapData, ZoneRole, ZoneType
from simulation_validator import SimulationValidator


class SchedulingError(RuntimeError):
    """Report that no bounded valid schedule could be constructed."""


@dataclass(frozen=True)
class _ScheduleStep:
    """Describe one planned move or wait in the time-expanded search."""

    zone: str
    time: int
    connection: Connection | None


class FlyInScheduler:
    """Build capacity-aware schedules with time-expanded pathfinding."""

    def __init__(self, map_data: MapData) -> None:
        """Index one map and prepare graph lookups."""
        self.map_data = map_data
        self.zones = {zone.name: zone for zone in map_data.zones}
        self.adjacency: dict[str, list[str]] = {
            zone.name: [] for zone in map_data.zones
        }
        self.connections: dict[frozenset[str], Connection] = {}
        for connection in map_data.connections:
            key = frozenset((connection.zone1, connection.zone2))
            self.connections[key] = connection
            self.adjacency[connection.zone1].append(connection.zone2)
            self.adjacency[connection.zone2].append(connection.zone1)

        start = [zone for zone in map_data.zones if zone.role is ZoneRole.START]
        end = [zone for zone in map_data.zones if zone.role is ZoneRole.END]
        if len(start) != 1 or len(end) != 1:
            raise SchedulingError("map must contain exactly one start and end hub")
        self.start = start[0].name
        self.end = end[0].name
        self._zone_usage: dict[tuple[str, int], int] = {}
        self._link_usage: dict[tuple[frozenset[str], int], int] = {}
        self._turn_actions: dict[int, dict[int, str]] = {}

    def shortest_distances(self) -> dict[str, int]:
        """Return movement-turn distance estimates from each zone to the end."""
        distances = {zone_name: 10**9 for zone_name in self.zones}
        distances[self.end] = 0
        queue: list[tuple[int, str]] = [(0, self.end)]
        while queue:
            cost, zone_name = heapq.heappop(queue)
            if cost != distances[zone_name]:
                continue
            for neighbor in self.adjacency[zone_name]:
                if self.zones[neighbor].zone_type is ZoneType.BLOCKED:
                    continue
                edge_cost = (
                    2
                    if self.zones[zone_name].zone_type is ZoneType.RESTRICTED
                    else 1
                )
                next_cost = cost + edge_cost
                if next_cost < distances[neighbor]:
                    distances[neighbor] = next_cost
                    heapq.heappush(queue, (next_cost, neighbor))
        return distances

    def solve(self) -> list[str]:
        """Plan each drone against reserved capacities and validate the result."""
        if not self._reachable():
            raise SchedulingError("no valid path from start_hub to end_hub")

        self._zone_usage.clear()
        self._link_usage.clear()
        self._turn_actions.clear()
        horizon = max(
            100,
            self.map_data.drone_count * (2 * len(self.zones) + 1),
        )
        for drone_id in range(1, self.map_data.drone_count + 1):
            self._plan_drone(drone_id, horizon)

        final_turn = max(self._turn_actions, default=0)
        turns = [
            " ".join(
                self._turn_actions[turn_number][drone_id]
                for drone_id in sorted(self._turn_actions[turn_number])
            )
            for turn_number in range(1, final_turn + 1)
        ]
        validation = SimulationValidator().validate(self.map_data, turns)
        if not validation.is_valid:
            raise SchedulingError(validation.errors[0])
        return turns

    def _plan_drone(self, drone_id: int, horizon: int) -> None:
        """Find and reserve the earliest feasible route for one drone."""
        initial = (self.start, 0)
        priority_penalties = {initial: 0}
        previous: dict[
            tuple[str, int],
            tuple[tuple[str, int], Connection | None],
        ] = {}
        queue: list[tuple[int, int, str]] = [(0, 0, self.start)]
        destination_state: tuple[str, int] | None = None

        while queue:
            current_time, penalty, current_zone = heapq.heappop(queue)
            current_state = (current_zone, current_time)
            if priority_penalties.get(current_state) != penalty:
                continue
            if current_zone == self.end:
                destination_state = current_state
                break
            if current_time >= horizon:
                continue

            next_time = current_time + 1
            if self._zone_available(current_zone, next_time):
                self._add_search_state(
                    (current_zone, next_time),
                    penalty,
                    current_state,
                    None,
                    priority_penalties,
                    previous,
                    queue,
                )

            for neighbor in self.adjacency[current_zone]:
                destination = self.zones[neighbor]
                if destination.zone_type is ZoneType.BLOCKED:
                    continue
                key = frozenset((current_zone, neighbor))
                connection = self.connections[key]
                duration = (
                    2
                    if destination.zone_type is ZoneType.RESTRICTED
                    else 1
                )
                arrival_time = current_time + duration
                if arrival_time > horizon:
                    continue
                if not self._link_available(key, next_time):
                    continue
                if duration == 2 and not self._link_available(
                    key, arrival_time
                ):
                    continue
                if (
                    neighbor != self.end
                    and not self._zone_available(neighbor, arrival_time)
                ):
                    continue

                next_penalty = penalty + (
                    0
                    if destination.zone_type is ZoneType.PRIORITY
                    else 1
                )
                self._add_search_state(
                    (neighbor, arrival_time),
                    next_penalty,
                    current_state,
                    connection,
                    priority_penalties,
                    previous,
                    queue,
                )

        if destination_state is None:
            raise SchedulingError(
                f"could not find a capacity-feasible route for drone "
                f"D{drone_id} within {horizon} turns"
            )

        steps = self._reconstruct_steps(initial, destination_state, previous)
        self._reserve_steps(drone_id, steps)

    @staticmethod
    def _add_search_state(
        state: tuple[str, int],
        penalty: int,
        parent: tuple[str, int],
        connection: Connection | None,
        best_penalties: dict[tuple[str, int], int],
        previous: dict[
            tuple[str, int],
            tuple[tuple[str, int], Connection | None],
        ],
        queue: list[tuple[int, int, str]],
    ) -> None:
        """Record a better path to a zone at a particular turn."""
        if penalty >= best_penalties.get(state, 10**9):
            return
        best_penalties[state] = penalty
        previous[state] = (parent, connection)
        heapq.heappush(queue, (state[1], penalty, state[0]))

    @staticmethod
    def _reconstruct_steps(
        initial: tuple[str, int],
        destination: tuple[str, int],
        previous: dict[
            tuple[str, int],
            tuple[tuple[str, int], Connection | None],
        ],
    ) -> list[_ScheduleStep]:
        """Rebuild the route transitions from the search parent map."""
        steps: list[_ScheduleStep] = []
        current = destination
        while current != initial:
            parent, connection = previous[current]
            steps.append(
                _ScheduleStep(
                    zone=current[0],
                    time=current[1],
                    connection=connection,
                )
            )
            current = parent
        steps.reverse()
        return steps

    def _reserve_steps(
        self,
        drone_id: int,
        steps: list[_ScheduleStep],
    ) -> None:
        """Reserve zone/link capacity and emit this drone's movement tokens."""
        current_zone = self.start
        current_time = 0
        for step in steps:
            if step.connection is None:
                self._reserve_zone(current_zone, step.time)
                current_time = step.time
                continue

            key = frozenset((step.connection.zone1, step.connection.zone2))
            movement_turn = current_time + 1
            self._reserve_link(key, movement_turn)
            if step.time == current_time + 2:
                self._reserve_link(key, step.time)
                self._add_action(
                    movement_turn,
                    drone_id,
                    f"D{drone_id}-{step.connection.name}",
                )
                self._add_action(
                    step.time,
                    drone_id,
                    f"D{drone_id}-{step.zone}",
                )
            else:
                self._add_action(
                    step.time,
                    drone_id,
                    f"D{drone_id}-{step.zone}",
                )

            if step.zone != self.end:
                self._reserve_zone(step.zone, step.time)
            current_zone = step.zone
            current_time = step.time

    def _zone_available(self, zone_name: str, turn_number: int) -> bool:
        """Check whether a zone has room at the end of the given turn."""
        capacity = self.zones[zone_name].capacity
        return capacity is None or (
            self._zone_usage.get((zone_name, turn_number), 0) < capacity
        )

    def _reserve_zone(self, zone_name: str, turn_number: int) -> None:
        """Reserve one unit of occupancy for a finite-capacity zone."""
        if self.zones[zone_name].capacity is not None:
            key = (zone_name, turn_number)
            self._zone_usage[key] = self._zone_usage.get(key, 0) + 1

    def _link_available(self, key: frozenset[str], turn_number: int) -> bool:
        """Check shared bidirectional connection capacity for one turn."""
        connection = self.connections[key]
        return (
            self._link_usage.get((key, turn_number), 0)
            < connection.max_link_capacity
        )

    def _reserve_link(self, key: frozenset[str], turn_number: int) -> None:
        """Reserve one unit of shared connection capacity for one turn."""
        usage_key = (key, turn_number)
        self._link_usage[usage_key] = self._link_usage.get(usage_key, 0) + 1

    def _add_action(
        self,
        turn_number: int,
        drone_id: int,
        token: str,
    ) -> None:
        """Record one drone's output token for a turn."""
        self._turn_actions.setdefault(turn_number, {})[drone_id] = token

    def _reachable(self) -> bool:
        """Return whether the start can reach the end without blocked zones."""
        seen = {self.start}
        queue = [self.start]
        while queue:
            zone_name = queue.pop()
            if zone_name == self.end:
                return True
            for neighbor in self.adjacency[zone_name]:
                if (
                    neighbor not in seen
                    and self.zones[neighbor].zone_type
                    is not ZoneType.BLOCKED
                ):
                    seen.add(neighbor)
                    queue.append(neighbor)
        return False
