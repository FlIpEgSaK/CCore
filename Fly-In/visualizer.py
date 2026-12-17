"""Build view-only delivery frames from validated Fly-In schedules."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from model import Connection, MapData, Zone, ZoneRole


class _FrameAppender(Protocol):
    """Describe the callback used to append a display-only frame."""

    def __call__(
        self,
        turn_number: int,
        title: str,
        *,
        service: bool = False,
        drone_links: dict[int, frozenset[str]] | None = None,
        link_counts: dict[frozenset[str], int] | None = None,
    ) -> None: ...


class VisualizerError(RuntimeError):
    """Report an invalid visualizer input."""


@dataclass(frozen=True)
class DeliveryScenario:
    """Describe the illustrative Portuguese setting for one supplied map."""

    locality: str
    region: str
    setting: str


@dataclass(frozen=True)
class DroneSnapshot:
    """Store one drone's display state at a simulation or service frame."""

    drone_id: int
    zone_name: str | None
    transit: tuple[str, str] | None
    status: str
    parcel_loaded: bool
    delivered: bool
    zone_occupancy: int
    zone_capacity: int | None
    link_name: str | None
    link_occupancy: int | None
    link_capacity: int | None


@dataclass(frozen=True)
class VisualFrame:
    """Represent a display frame without changing the schedule's turn count."""

    turn_number: int
    title: str
    is_visual_service: bool
    drones: tuple[DroneSnapshot, ...]


_SCENARIOS = {
    "01_linear_path.txt": DeliveryScenario(
        "Piódão", "Serra do Açor", "Aldeia de montanha"
    ),
    "02_simple_fork.txt": DeliveryScenario(
        "Óbidos", "Oeste", "Vila histórica e caminhos rurais"
    ),
    "03_basic_capacity.txt": DeliveryScenario(
        "Évora", "Alentejo", "Malha urbana e planície"
    ),
    "01_dead_end_trap.txt": DeliveryScenario(
        "Alvoco da Serra",
        "Serra da Estrela",
        "Aldeia serrana no vale do Alvoco",
    ),
    "02_circular_loop.txt": DeliveryScenario(
        "Aveiro", "Ria de Aveiro", "Zona costeira e canais"
    ),
    "03_priority_puzzle.txt": DeliveryScenario(
        "Porto",
        "Área Metropolitana",
        "Percursos urbanos e corredores prioritários",
    ),
    "01_maze_nightmare.txt": DeliveryScenario(
        "Gerês", "Minho", "Rede de aldeias e estradas de serra"
    ),
    "02_capacity_hell.txt": DeliveryScenario(
        "Lisboa",
        "Área Metropolitana",
        "Corredores urbanos e zonas de acesso condicionado",
    ),
    "03_ultimate_challenge.txt": DeliveryScenario(
        "Funchal",
        "Madeira",
        "Rede insular com ligações de capacidade limitada",
    ),
    "01_the_impossible_dream.txt": DeliveryScenario(
        "Figueiró dos Vinhos",
        "Pinhal Interior",
        "Vale do Alge e encostas arborizadas",
    ),
}

_DEFAULT_SCENARIO = DeliveryScenario(
    "Portugal",
    "Cenário demonstrativo",
    "Mapa esquemático baseado nas coordenadas do ficheiro",
)


def delivery_scenario(map_path: str | Path) -> DeliveryScenario:
    """Return a Portuguese illustrative setting selected by map filename."""
    return _SCENARIOS.get(Path(map_path).name, _DEFAULT_SCENARIO)


def format_capacity_info(map_data: MapData) -> str:
    """Format declared zone and shared-link capacities for the CLI report."""
    lines = ["Capacidades do mapa", "Zonas:"]
    for zone in map_data.zones:
        if zone.capacity is None:
            capacity = "ilimitada (extremo)"
        else:
            unit = "drone" if zone.capacity == 1 else "drones"
            capacity = f"{zone.capacity} {unit}"
        lines.append(f"  {zone.name}: {capacity}")

    lines.append("Ligações bidirecionais:")
    for connection in map_data.connections:
        unit = (
            "drone"
            if connection.max_link_capacity == 1
            else "drones"
        )
        lines.append(
            f"  {connection.name}: {connection.max_link_capacity} "
            f"{unit} por turno"
        )
    return "\n".join(lines)


def format_watch_lines(
    map_data: MapData,
    turns: list[str],
    zone_name: str,
    connection_name: str,
) -> list[str]:
    """Format one zone's and one connection's usage for every turn."""
    # 1. encontrar a zona e a ligação
    zone = next(
        (z for z in map_data.zones if z.name == zone_name), None
    )
    wanted = frozenset(connection_name.split("-"))
    link = next(
        (
            c for c in map_data.connections
            if frozenset((c.zone1, c.zone2)) == wanted
        ),
        None,
    )
    if zone is None or link is None:
        raise VisualizerError("unknown zone or connection.")

    # 2. limite da zona (None = ilimitada)
    limit = "unlimited" if zone.capacity is None else str(zone.capacity)

    lines: list[str] = []
    counter = 0
    for frame in build_visual_frames(map_data, turns):
        # 3. ignorar frames que não são turnos reais
        if frame.is_visual_service or frame.turn_number == 0:
            continue
        # 4. contar
        in_zone = sum(1 for d in frame.drones if d.zone_name == zone.name)
        on_link = sum(1 for d in frame.drones if d.link_name == link.name)
        counter 
        lines.append(
            f"Turn {frame.turn_number}: Zone {zone.name}: "
            f"{in_zone}/{limit} drones, Connection {link.name}: "
            f"{on_link}/{link.max_link_capacity} capacity used"
        )
    return lines


def build_visual_frames(
    map_data: MapData,
    turns: list[str],
) -> tuple[VisualFrame, ...]:
    """Build delivery snapshots while keeping service animations out of turns."""
    zones = {zone.name: zone for zone in map_data.zones}
    connections = {
        frozenset((connection.zone1, connection.zone2)): connection
        for connection in map_data.connections
    }
    start_zones = [
        zone for zone in map_data.zones if zone.role is ZoneRole.START
    ]
    if len(start_zones) != 1:
        raise VisualizerError("visualizer requires exactly one start hub")
    start = start_zones[0].name
    pickup_stops = _pickup_stops(map_data, turns, zones, connections, start)
    end_zones = {
        zone.name for zone in map_data.zones if zone.role is ZoneRole.END
    }

    positions: dict[int, str | None] = {
        drone_id: start
        for drone_id in range(1, map_data.drone_count + 1)
    }
    flights: dict[int, tuple[str, str, Connection]] = {}
    statuses = {
        drone_id: "Inspeção pré-voo"
        for drone_id in range(1, map_data.drone_count + 1)
    }
    parcels_loaded = {
        drone_id: False
        for drone_id in range(1, map_data.drone_count + 1)
    }
    delivered = {
        drone_id: False
        for drone_id in range(1, map_data.drone_count + 1)
    }
    frames: list[VisualFrame] = []

    def add_frame(
        turn_number: int,
        title: str,
        *,
        service: bool = False,
        drone_links: dict[int, frozenset[str]] | None = None,
        link_counts: dict[frozenset[str], int] | None = None,
    ) -> None:
        zone_counts: dict[str, int] = {}
        for zone_name in positions.values():
            if zone_name is not None:
                zone_counts[zone_name] = zone_counts.get(zone_name, 0) + 1

        link_counts = link_counts or {}
        drone_links = drone_links or {}
        snapshots: list[DroneSnapshot] = []
        for drone_id in range(1, map_data.drone_count + 1):
            zone_name = positions[drone_id]
            zone = zones[zone_name] if zone_name is not None else None
            transit = None
            if drone_id in flights:
                origin, destination, _ = flights[drone_id]
                transit = (origin, destination)

            link_key = drone_links.get(drone_id)
            connection = (
                connections[link_key]
                if link_key is not None
                else None
            )
            snapshots.append(
                DroneSnapshot(
                    drone_id=drone_id,
                    zone_name=zone_name,
                    transit=transit,
                    status=statuses[drone_id],
                    parcel_loaded=parcels_loaded[drone_id],
                    delivered=delivered[drone_id],
                    zone_occupancy=(
                        zone_counts.get(zone_name, 0)
                        if zone_name is not None
                        else 0
                    ),
                    zone_capacity=zone.capacity if zone is not None else None,
                    link_name=connection.name if connection is not None else None,
                    link_occupancy=(
                        link_counts.get(link_key, 0)
                        if link_key is not None
                        else None
                    ),
                    link_capacity=(
                        connection.max_link_capacity
                        if connection is not None
                        else None
                    ),
                )
            )
        frames.append(
            VisualFrame(
                turn_number=turn_number,
                title=title,
                is_visual_service=service,
                drones=tuple(snapshots),
            )
        )

    add_frame(0, "Frota na estação de drones")
    for status, title in (
        ("A verificar o compartimento", "Pré-voo: verificação"),
        ("Pronto para partir", "Pré-voo: compartimento fechado"),
    ):
        for drone_id in statuses:
            statuses[drone_id] = status
        add_frame(0, title, service=True)

    pickup_at_start = [
        drone_id
        for drone_id, stop in pickup_stops.items()
        if stop == start
    ]
    if pickup_at_start:
        _add_pickup_animation(
            pickup_at_start,
            0,
            statuses,
            parcels_loaded,
            add_frame,
        )

    for turn_number, turn in enumerate(turns, start=1):
        drone_links: dict[int, frozenset[str]] = {}
        link_counts: dict[frozenset[str], int] = {}
        just_arrived: set[int] = set()
        acted: set[int] = set()

        for token in turn.split():
            parts = token.split("-")
            try:
                drone_id = int(parts[0][1:])
            except (ValueError, IndexError) as error:
                raise VisualizerError(
                    f"Turn {turn_number}: malformed drone token {token!r}."
                ) from error
            if drone_id not in positions or len(parts) not in (2, 3):
                raise VisualizerError(
                    f"Turn {turn_number}: malformed drone token {token!r}."
                )
            if drone_id in acted:
                raise VisualizerError(
                    f"Turn {turn_number}: drone D{drone_id} appears twice."
                )
            acted.add(drone_id)
            link_key: frozenset[str] | None = None

            if drone_id in flights:
                _, destination, _ = flights.pop(drone_id)
                if len(parts) != 2 or parts[1] != destination:
                    raise VisualizerError(
                        f"Turn {turn_number}: drone D{drone_id} has an "
                        "unexpected restricted-flight arrival."
                    )
                positions[drone_id] = destination
                statuses[drone_id] = f"Aterrou em {destination}"
                just_arrived.add(drone_id)
            elif len(parts) == 3:
                link_key = frozenset((parts[1], parts[2]))
                candidate_connection = connections.get(link_key)
                current_zone = positions[drone_id]
                if candidate_connection is None or current_zone is None:
                    raise VisualizerError(
                        f"Turn {turn_number}: drone D{drone_id} uses an "
                        "unknown connection."
                    )
                connection = candidate_connection
                if current_zone == connection.zone1:
                    destination = connection.zone2
                elif current_zone == connection.zone2:
                    destination = connection.zone1
                else:
                    raise VisualizerError(
                        f"Turn {turn_number}: drone D{drone_id} is not at "
                        f"connection {connection.name!r}."
                    )
                flights[drone_id] = (
                    current_zone,
                    destination,
                    connection,
                )
                positions[drone_id] = None
                statuses[drone_id] = f"Em voo para {destination}"
            else:
                destination = parts[1]
                current_zone = positions[drone_id]
                if current_zone is None:
                    raise VisualizerError(
                        f"Turn {turn_number}: drone D{drone_id} has no "
                        "current zone."
                    )
                link_key = frozenset((current_zone, destination))
                candidate_connection = connections.get(link_key)
                if candidate_connection is None:
                    raise VisualizerError(
                        f"Turn {turn_number}: drone D{drone_id} uses an "
                        "unknown connection."
                    )
                connection = candidate_connection
                positions[drone_id] = destination
                statuses[drone_id] = f"Aterrou em {destination}"
                just_arrived.add(drone_id)

            if link_key is not None:
                drone_links[drone_id] = link_key
                link_counts[link_key] = link_counts.get(link_key, 0) + 1

        for drone_id in positions:
            if drone_id not in acted and not delivered[drone_id]:
                zone_name = positions[drone_id]
                if zone_name is not None:
                    statuses[drone_id] = f"À espera em {zone_name}"

        newly_delivered: list[int] = []
        for drone_id, zone_name in positions.items():
            if zone_name in end_zones and not delivered[drone_id]:
                statuses[drone_id] = "No cliente: a preparar entrega"
                newly_delivered.append(drone_id)

        add_frame(
            turn_number,
            f"Turno de simulação {turn_number}",
            drone_links=drone_links,
            link_counts=link_counts,
        )

        pickup_arrivals = [
            drone_id
            for drone_id in just_arrived
            if positions[drone_id] == pickup_stops[drone_id]
            and not parcels_loaded[drone_id]
        ]
        if pickup_arrivals:
            _add_pickup_animation(
                pickup_arrivals,
                turn_number,
                statuses,
                parcels_loaded,
                add_frame,
            )

        if newly_delivered:
            for drone_id in newly_delivered:
                statuses[drone_id] = "A abrir o compartimento no cliente"
            add_frame(
                turn_number,
                "Entrega visual: abertura do compartimento",
                service=True,
            )
            for drone_id in newly_delivered:
                parcels_loaded[drone_id] = False
                delivered[drone_id] = True
                statuses[drone_id] = "Encomenda entregue"
            add_frame(
                turn_number,
                "Entrega visual: encomenda entregue",
                service=True,
            )

    return tuple(frames)


def _add_pickup_animation(
    drone_ids: list[int],
    turn_number: int,
    statuses: dict[int, str],
    parcels_loaded: dict[int, bool],
    add_frame: _FrameAppender,
) -> None:
    """Append visual-only landing, loading, and cargo-bay closure frames."""
    for drone_id in drone_ids:
        statuses[drone_id] = "A aterrar no ponto de recolha"
    add_frame(
        turn_number,
        "Recolha visual: aterragem e abertura do compartimento",
        service=True,
    )
    for drone_id in drone_ids:
        parcels_loaded[drone_id] = True
        statuses[drone_id] = "Encomenda recolhida"
    add_frame(
        turn_number,
        "Recolha visual: encomenda carregada",
        service=True,
    )
    for drone_id in drone_ids:
        statuses[drone_id] = "Compartimento fechado"
    add_frame(
        turn_number,
        "Recolha visual: compartimento fechado",
        service=True,
    )


def _pickup_stops(
    map_data: MapData,
    turns: list[str],
    zones: dict[str, Zone],
    connections: dict[frozenset[str], Connection],
    start: str,
) -> dict[int, str]:
    """Select a visited intermediate hub for each parcel pickup."""
    routes = {
        drone_id: [start]
        for drone_id in range(1, map_data.drone_count + 1)
    }
    positions: dict[int, str | None] = {
        drone_id: start for drone_id in routes
    }
    flights: dict[int, str] = {}

    for turn_number, turn in enumerate(turns, start=1):
        for token in turn.split():
            parts = token.split("-")
            try:
                drone_id = int(parts[0][1:])
            except (ValueError, IndexError) as error:
                raise VisualizerError(
                    f"Turn {turn_number}: malformed drone token {token!r}."
                ) from error
            if drone_id not in routes or len(parts) not in (2, 3):
                raise VisualizerError(
                    f"Turn {turn_number}: malformed drone token {token!r}."
                )
            if drone_id in flights:
                destination = flights.pop(drone_id)
                if len(parts) != 2 or parts[1] != destination:
                    raise VisualizerError(
                        f"Turn {turn_number}: drone D{drone_id} has an "
                        "unexpected restricted-flight arrival."
                    )
            elif len(parts) == 3:
                current_zone = positions[drone_id]
                connection = connections.get(frozenset(parts[1:]))
                if connection is None or current_zone is None:
                    raise VisualizerError(
                        f"Turn {turn_number}: drone D{drone_id} uses an "
                        "unknown connection."
                    )
                if current_zone == connection.zone1:
                    destination = connection.zone2
                elif current_zone == connection.zone2:
                    destination = connection.zone1
                else:
                    raise VisualizerError(
                        f"Turn {turn_number}: drone D{drone_id} is not at "
                        f"connection {connection.name!r}."
                    )
                flights[drone_id] = destination
                positions[drone_id] = None
                continue
            else:
                destination = parts[1]
                current_zone = positions[drone_id]
                if (
                    current_zone is None
                    or frozenset((current_zone, destination))
                    not in connections
                ):
                    raise VisualizerError(
                        f"Turn {turn_number}: drone D{drone_id} uses an "
                        "unknown connection."
                    )

            if destination not in zones:
                raise VisualizerError(
                    f"Turn {turn_number}: unknown zone {destination!r}."
                )
            positions[drone_id] = destination
            routes[drone_id].append(destination)

    return {
        drone_id: next(
            (
                zone_name
                for zone_name in route
                if zone_name != start
                and zones[zone_name].role is ZoneRole.HUB
            ),
            start,
        )
        for drone_id, route in routes.items()
    }
