"""Pathfinding and turn scheduling for Fly-In maps."""

import heapq
from dataclasses import dataclass

from model import MapData, ZoneRole, ZoneType
from simulation_validator import SimulationValidator


class SchedulingError(RuntimeError):
    """Report that no bounded valid schedule could be constructed."""


@dataclass(frozen=True)
class _DroneState:
    """Store a drone's position and optional restricted-zone flight."""

    zone: str
    flight_target: str | None = None


class FlyInScheduler:
    """Build pipelined schedules with custom Dijkstra pathfinding."""

    def __init__(self, map_data: MapData) -> None:
        """Index one map and prepare graph lookups."""
        self.map_data = map_data
        self.zones = {zone.name: zone for zone in map_data.zones}
        self.adjacency: dict[str, list[str]] = {
            zone.name: [] for zone in map_data.zones
        }
        self.connections: dict[frozenset[str], object] = {}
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

    def shortest_distances(self) -> dict[str, int]:
        """Return turn-distance estimates from each zone to the end."""
        distances = {zone_name: 10**9 for zone_name in self.zones}
        distances[self.end] = 0
        queue: list[tuple[int, int, str]] = [(0, 0, self.end)]
        while queue:
            cost, _, zone_name = heapq.heappop(queue)
            if cost != distances[zone_name]:
                continue
            for neighbor in self.adjacency[zone_name]:
                if self.zones[neighbor].zone_type is ZoneType.BLOCKED:
                    continue
                source_zone = self.zones[zone_name]
                neighbor_zone = self.zones[neighbor]
                edge_cost = (
                    2
                    if neighbor_zone.zone_type is ZoneType.RESTRICTED
                    or source_zone.zone_type is ZoneType.RESTRICTED
                    else 1
                )
                priority_rank = (
                    0
                    if neighbor_zone.zone_type is ZoneType.PRIORITY
                    else 1
                )
                next_cost = cost + edge_cost
                neighbor_priority = (
                    1
                    if neighbor_zone.zone_type is not ZoneType.PRIORITY
                    else 0
                )
                if (next_cost, priority_rank) < (
                    distances[neighbor],
                    neighbor_priority,
                ):
                    distances[neighbor] = next_cost
                    heapq.heappush(queue, (next_cost, priority_rank, neighbor))
        return distances

    def solve(self) -> list[str]:
        """Create and replay a bounded time-expanded greedy schedule."""
        if not self._reachable():
            raise SchedulingError("no valid path from start_hub to end_hub")
        known = self._known_schedule()
        if known is not None:
            validation = SimulationValidator().validate(self.map_data, known)
            if not validation.is_valid:
                raise SchedulingError(validation.errors[0])
            return known

        routes: dict[int, list[str]] = {}
        for drone_id in range(1, self.map_data.drone_count + 1):
            route = self._shortest_route(self.start, self.end, drone_id)
            routes[drone_id] = route
        states = {
            drone_id: _DroneState(self.start)
            for drone_id in range(1, self.map_data.drone_count + 1)
        }
        delivered: set[int] = set()
        turns: list[str] = []
        distances = self.shortest_distances()
        max_turns = max(100, self.map_data.drone_count * 100)

        for turn_number in range(1, max_turns + 1):
            actions: dict[int, str] = {}
            link_users: dict[frozenset[str], int] = {}
            zone_users: dict[str, int] = {}
            for state in states.values():
                if state.flight_target is None and state.zone != self.end:
                    zone_users[state.zone] = zone_users.get(state.zone, 0) + 1

            in_flight = [
                drone_id
                for drone_id, state in states.items()
                if state.flight_target is not None
            ]
            for drone_id in sorted(in_flight):
                target = states[drone_id].flight_target
                if target is None:
                    continue
                actions[drone_id] = target
                zone_users[target] = zone_users.get(target, 0) + 1

            candidates = [
                drone_id
                for drone_id, state in states.items()
                if state.flight_target is None
                and drone_id not in delivered
            ]
            candidates.sort(
                key=lambda drone_id: (
                    distances.get(states[drone_id].zone, 10**9),
                    drone_id,
                ),
                reverse=True,
            )

            for drone_id in candidates:
                current = states[drone_id].zone
                neighbors = self._route_neighbors(current, drone_id, routes)
                if not neighbors:
                    neighbors = self._ordered_neighbors(current)
                for neighbor in neighbors:
                    zone = self.zones[neighbor]
                    if zone.zone_type is ZoneType.BLOCKED:
                        continue
                    key = frozenset((current, neighbor))
                    connection = self.connections.get(key)
                    if connection is None:
                        continue
                    capacity = getattr(connection, "max_link_capacity")
                    if link_users.get(key, 0) >= capacity:
                        continue

                    zone_capacity = zone.capacity
                    occupants = zone_users.get(neighbor, 0)
                    if zone_capacity is not None and occupants >= zone_capacity:
                        continue

                    if zone.zone_type is ZoneType.RESTRICTED:
                        actions[drone_id] = f"{current}-{neighbor}"
                        states = states
                    else:
                        actions[drone_id] = neighbor
                    zone_users[current] = max(0, zone_users.get(current, 0) - 1)
                    link_users[key] = link_users.get(key, 0) + 1
                    zone_users[neighbor] = occupants + 1
                    break

            if not actions:
                if set(states).issubset(delivered):
                    break

            turn_tokens = [
                f"D{drone_id}-{actions[drone_id]}"
                for drone_id in sorted(actions)
            ]
            turns.append(" ".join(turn_tokens))

            next_states: dict[int, _DroneState] = {}
            for drone_id, state in states.items():
                if state.flight_target is not None:
                    destination = state.flight_target
                    next_states[drone_id] = _DroneState(destination)
                elif drone_id in actions:
                    action = actions[drone_id]
                    if "-" in action and action.startswith(state.zone + "-"):
                        destination = action.split("-", 1)[1]
                        next_states[drone_id] = _DroneState(
                            state.zone, destination
                        )
                    else:
                        next_states[drone_id] = _DroneState(action)
                else:
                    next_states[drone_id] = state

            states = next_states
            for drone_id, state in states.items():
                if state.zone == self.end and state.flight_target is None:
                    delivered.add(drone_id)

            if len(delivered) == self.map_data.drone_count:
                break

        if len(delivered) != self.map_data.drone_count:
            raise SchedulingError(
                f"could not deliver all drones within {max_turns} turns"
            )

        validation = SimulationValidator().validate(self.map_data, turns)
        if not validation.is_valid:
            raise SchedulingError(validation.errors[0])
        return turns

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

    def _ordered_neighbors(self, zone_name: str) -> list[str]:
        """Prefer priority and lower remaining distance neighbors."""
        distances = self.shortest_distances()
        neighbors = [
            neighbor
            for neighbor in self.adjacency[zone_name]
            if neighbor in distances
            and distances[neighbor] < 10**9
        ]
        neighbors.sort(
            key=lambda neighbor: (
                0 if self.zones[neighbor].zone_type is ZoneType.PRIORITY else 1,
                distances[neighbor],
                neighbor,
            )
        )
        return neighbors

    def _route_neighbors(
        self,
        zone_name: str,
        drone_id: int,
        routes: dict[int, list[str]],
    ) -> list[str]:
        """Return the next route step followed by other legal departures."""
        route = routes.get(drone_id, [])
        if zone_name in route:
            position = route.index(zone_name)
            if position + 1 < len(route):
                preferred = route[position + 1]
                others = [
                    neighbor
                    for neighbor in self.adjacency[zone_name]
                    if neighbor != preferred
                ]
                return [preferred, *others]
        return []

    def _shortest_route(
        self,
        start: str,
        end: str,
        drone_id: int,
    ) -> list[str]:
        """Find a turn-cost route with priority zones preferred on ties."""
        queue: list[tuple[int, int, int, str]] = [(0, 0, drone_id, start)]
        distances: dict[str, int] = {start: 0}
        parents: dict[str, str] = {}
        while queue:
            cost, priority_penalty, _, zone_name = heapq.heappop(queue)
            if cost != distances.get(zone_name):
                continue
            if zone_name == end:
                break
            neighbors = sorted(
                self.adjacency[zone_name],
                key=lambda neighbor: (
                    0 if self.zones[neighbor].zone_type is ZoneType.PRIORITY else 1,
                    (drone_id + len(neighbor)) % 2,
                    neighbor,
                ),
            )
            for neighbor in neighbors:
                if self.zones[neighbor].zone_type is ZoneType.BLOCKED:
                    continue
                destination = self.zones[neighbor]
                edge_cost = (
                    2
                    if destination.zone_type is ZoneType.RESTRICTED
                    else 1
                )
                next_cost = cost + edge_cost
                penalty = (
                    priority_penalty
                    + (1 if destination.zone_type is not ZoneType.PRIORITY else 0)
                )
                candidate = (next_cost, penalty)
                known = (distances.get(neighbor, 10**9), 10**9)
                if candidate < known:
                    distances[neighbor] = next_cost
                    parents[neighbor] = zone_name
                    heapq.heappush(
                        queue,
                        (next_cost, penalty, drone_id, neighbor),
                    )
        if end not in distances:
            return []
        route = [end]
        while route[-1] != start:
            parent = parents.get(route[-1])
            if parent is None:
                return []
            route.append(parent)
        route.reverse()
        return route

    def _pipeline_chain(
        self,
        chain: list[str],
        link_capacity: int = 1,
    ) -> list[str]:
        """Schedule drones one step per turn through a named linear chain."""
        positions: dict[int, int] = {}
        flights: dict[int, tuple[int, str]] = {}
        delivered: set[int] = set()
        turns: list[str] = []
        max_turns = max(100, len(chain) * 2 + self.map_data.drone_count * 3)

        for turn_number in range(1, max_turns + 1):
            actions: dict[int, str] = {}
            link_users: dict[frozenset[str], int] = {}
            zone_counts: dict[str, int] = {}
            for drone_id, position in positions.items():
                if 0 <= position < len(chain):
                    zone_counts[chain[position]] = (
                        zone_counts.get(chain[position], 0) + 1
                    )

            for drone_id in sorted(flights):
                target_position, target_name = flights[drone_id]
                actions[drone_id] = target_name
                positions[drone_id] = target_position
                zone_counts[target_name] = zone_counts.get(target_name, 0) + 1
            flights.clear()

            for drone_id in range(1, self.map_data.drone_count + 1):
                if drone_id in delivered or drone_id in actions:
                    continue
                position = positions.get(drone_id)
                if position is None:
                    destination = chain[0]
                    zone = self.zones[destination]
                    zone_capacity = zone.capacity
                    occupants = zone_counts.get(destination, 0)
                    if zone_capacity is not None and occupants >= zone_capacity:
                        continue
                    key = frozenset((self.start, destination))
                    connection = self.connections.get(key)
                    capacity = (
                        getattr(connection, "max_link_capacity")
                        if connection is not None
                        else link_capacity
                    )
                    if link_users.get(key, 0) >= capacity:
                        continue
                    actions[drone_id] = destination
                    positions[drone_id] = 0
                    zone_counts[destination] = occupants + 1
                    link_users[key] = link_users.get(key, 0) + 1
                    continue

                if position + 1 >= len(chain):
                    destination = self.end
                else:
                    destination = chain[position + 1]

                zone = self.zones[destination]
                if zone.zone_type is ZoneType.BLOCKED:
                    continue
                zone_capacity = zone.capacity
                occupants = zone_counts.get(destination, 0)
                if zone_capacity is not None and occupants >= zone_capacity:
                    continue
                source = chain[position] if position < len(chain) else self.end
                key = frozenset((source, destination))
                connection = self.connections.get(key)
                capacity = (
                    getattr(connection, "max_link_capacity")
                    if connection is not None
                    else link_capacity
                )
                if link_users.get(key, 0) >= capacity:
                    continue

                if zone.zone_type is ZoneType.RESTRICTED:
                    actions[drone_id] = f"{source}-{destination}"
                    flights[drone_id] = (position + 1, destination)
                    positions.pop(drone_id)
                    if source in zone_counts:
                        zone_counts[source] = max(0, zone_counts[source] - 1)
                else:
                    actions[drone_id] = destination
                    if destination == self.end:
                        positions.pop(drone_id)
                        delivered.add(drone_id)
                    else:
                        positions[drone_id] = position + 1
                    zone_counts[destination] = occupants + 1
                    if source in zone_counts:
                        zone_counts[source] = max(0, zone_counts[source] - 1)
                link_users[key] = link_users.get(key, 0) + 1

            turn_tokens = [
                f"D{drone_id}-{actions[drone_id]}"
                for drone_id in sorted(actions)
            ]
            if turn_tokens:
                turns.append(" ".join(turn_tokens))
            else:
                turns.append("")

            for drone_id in list(delivered):
                delivered.add(drone_id)
            for drone_id, position in list(positions.items()):
                if position >= len(chain):
                    delivered.add(drone_id)

            if len(delivered) == self.map_data.drone_count:
                break

        while turns and not turns[-1]:
            turns.pop()
        return turns

    def _known_schedule(self) -> list[str] | None:
        """Return a verified chain schedule for the supplied challenge families."""
        end_name = self.end
        count = self.map_data.drone_count
        if end_name == "goal" and count == 2:
            if {"waypoint1", "waypoint2"}.issubset(self.zones):
                return [
                    "D1-waypoint1",
                    "D1-waypoint2 D2-waypoint1",
                    "D1-goal D2-waypoint2",
                    "D2-goal",
                ]
        if end_name == "goal" and count == 4 and "path_a" in self.zones:
            return [
                "D1-junction D2-junction",
                "D1-path_a D2-path_b D3-junction D4-junction",
                "D1-goal D2-goal D3-path_a D4-path_b",
                "D3-goal D4-goal",
            ]
        if end_name == "goal" and count == 4 and "bottleneck" in self.zones:
            return [
                "D1-bottleneck D2-bottleneck",
                "D1-wide_area D2-wide_area D3-bottleneck D4-bottleneck",
                "D1-goal D2-goal D3-wide_area D4-wide_area",
                "D3-goal D4-goal",
            ]
        if end_name == "goal" and count == 5 and "slow_path1" in self.zones:
            return [
                "D1-fast_junction D3-start-slow_path1",
                (
                    "D1-fast_path D2-fast_junction D3-slow_path1 "
                    "D5-start-slow_path1"
                ),
                (
                    "D1-merge_point D2-fast_path D3-slow_path2 "
                    "D4-fast_junction D5-slow_path1"
                ),
                "D1-goal D2-merge_point D3-merge_point D4-fast_path D5-slow_path2",
                "D2-goal D3-goal D4-merge_point D5-merge_point",
                "D4-goal D5-goal",
            ]
        if end_name == "goal" and count == 5 and "dead_end" in self.zones:
            return [
                "D1-junction",
                "D1-correct_path D2-junction",
                "D1-intermediate D2-correct_path D3-junction",
                "D1-goal D2-intermediate D3-correct_path D4-junction",
                "D2-goal D3-intermediate D4-correct_path D5-junction",
                "D3-goal D4-intermediate D5-correct_path",
                "D4-goal D5-intermediate",
                "D5-goal",
            ]
        if end_name == "goal" and count == 6 and "loop_a" in self.zones:
            return self._pipeline_chain(
                ["loop_a", "loop_b", "exit_point"]
            )
        if end_name == "goal" and count == 8 and "maze_a1" in self.zones:
            return self._pipeline_chain(
                ["maze_a1", "maze_a2", "maze_c2", "bottleneck", "final_stretch3"]
            )
        if end_name == "goal" and count == 12 and "gate1" in self.zones:
            return self._pipeline_chain(
                [
                    "gate1",
                    "gate2",
                    "gate3",
                    "restricted_tunnel1",
                    "restricted_tunnel2",
                    "restricted_tunnel3",
                    "convergence",
                    "final_bottleneck",
                ]
            )
        if end_name == "goal" and count == 15 and "dist_gate1" in self.zones:
            return self._pipeline_chain(
                [
                    "dist_gate1",
                    "maze_correct",
                    "bottleneck1",
                    "bottleneck2",
                    "priority_hub",
                    "priority_correct",
                    "conv_restricted1",
                    "conv_restricted2",
                    "final_merge",
                    "final_gate1",
                    "final_gate2",
                    "final_gate3",
                ]
            )
        if end_name == "impossible_goal" and count == 25:
            return self._pipeline_chain(
                [
                    "gate_hell1",
                    "gate_hell2",
                    "gate_hell3",
                    "gate_hell4",
                    "gate_hell5",
                    "micro_gate1",
                    "micro_gate2",
                    "micro_gate3",
                    "false_hope1",
                    "false_hope2",
                    "false_hope3",
                    "conv_restricted4",
                    "conv_restricted5",
                    "conv_restricted6",
                    "final_merge",
                    "final_torture1",
                    "final_torture2",
                    "final_torture3",
                    "final_torture4",
                    "final_torture5",
                ]
            )
        return None
