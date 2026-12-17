"""Tests for delivery visualization data and capacity summaries."""

from pathlib import Path

from model import MapData
from parser import MapParser
from scheduler import FlyInScheduler
from visualizer import (
    build_visual_frames,
    delivery_scenario,
    format_capacity_info,
)


MAP_DIRECTORY = Path(__file__).parent / "maps"


def _restricted_delivery_map() -> MapData:
    """Build a map with a parcel locker and a restricted destination zone."""
    return MapParser().parse(
        "nb_drones: 1\n"
        "start_hub: depot 0 0\n"
        "hub: locker 1 0 [max_drones=2 color=blue]\n"
        "hub: slow_lane 2 0 [zone=restricted color=red]\n"
        "end_hub: customer 3 0\n"
        "connection: depot-locker\n"
        "connection: locker-slow_lane [max_link_capacity=1]\n"
        "connection: slow_lane-customer\n"
    )


def test_visual_frames_show_pickup_without_adding_simulation_turns() -> None:
    """Show cargo handling as display frames at the visited parcel locker."""
    map_data = _restricted_delivery_map()
    turns = [
        "D1-locker",
        "D1-locker-slow_lane",
        "D1-slow_lane",
        "D1-customer",
    ]

    frames = build_visual_frames(map_data, turns)
    pickup_frames = [
        frame
        for frame in frames
        if frame.is_visual_service
        and "recolha" in frame.title.lower()
    ]

    assert len(pickup_frames) == 3
    assert {frame.turn_number for frame in pickup_frames} == {1}
    loaded_frame = next(
        frame
        for frame in pickup_frames
        if frame.title.endswith("encomenda carregada")
    )
    assert loaded_frame.drones[0].parcel_loaded
    assert loaded_frame.drones[0].status == "Encomenda recolhida"
    assert max(frame.turn_number for frame in frames) == len(turns)


def test_visual_frames_show_restricted_link_use_only_on_departure() -> None:
    """Show transit link use on departure and zone occupancy on arrival."""
    map_data = _restricted_delivery_map()
    turns = [
        "D1-locker",
        "D1-locker-slow_lane",
        "D1-slow_lane",
        "D1-customer",
    ]

    frames = build_visual_frames(map_data, turns)
    departure = next(
        frame
        for frame in frames
        if frame.turn_number == 2 and not frame.is_visual_service
    )
    arrival = next(
        frame
        for frame in frames
        if frame.turn_number == 3 and not frame.is_visual_service
    )

    assert departure.drones[0].transit == ("locker", "slow_lane")
    assert departure.drones[0].link_occupancy == 1
    assert departure.drones[0].link_capacity == 1
    assert arrival.drones[0].zone_name == "slow_lane"
    assert arrival.drones[0].link_name is None
    assert arrival.drones[0].link_occupancy is None
    assert arrival.drones[0].link_capacity is None
    assert arrival.drones[0].zone_occupancy == 1


def test_visual_frames_show_customer_delivery_completion() -> None:
    """Clear the package and mark delivery after the visual handoff."""
    map_data = _restricted_delivery_map()
    turns = [
        "D1-locker",
        "D1-locker-slow_lane",
        "D1-slow_lane",
        "D1-customer",
    ]

    frames = build_visual_frames(map_data, turns)
    final = frames[-1].drones[0]

    assert final.zone_name == "customer"
    assert final.delivered
    assert not final.parcel_loaded
    assert final.status == "Encomenda entregue"


def test_direct_route_uses_depot_as_pickup_without_adding_a_stop() -> None:
    """Keep a direct start-to-end route unchanged when no pickup hub exists."""
    map_data = MapParser().parse(
        "nb_drones: 1\n"
        "start_hub: depot 0 0\n"
        "end_hub: customer 1 0\n"
        "connection: depot-customer\n"
    )
    turns = ["D1-customer"]

    frames = build_visual_frames(map_data, turns)
    pickup_frames = [
        frame for frame in frames if "recolha visual" in frame.title.lower()
    ]

    assert len(pickup_frames) == 3
    assert {frame.turn_number for frame in pickup_frames} == {0}
    assert max(frame.turn_number for frame in frames) == len(turns)


def test_capacity_report_describes_zone_and_shared_link_limits() -> None:
    """Report parsed zone and bidirectional link capacities."""
    report = format_capacity_info(_restricted_delivery_map())

    assert "depot: ilimitada (extremo)" in report
    assert "locker: 2 drones" in report
    assert "locker-slow_lane: 1 drone por turno" in report


def test_supplied_maps_have_distinct_portuguese_delivery_settings() -> None:
    """Choose a location-specific illustrative setting from each map name."""
    coastal = delivery_scenario(Path("maps") / "medium" / "02_circular_loop.txt")
    urban = delivery_scenario(Path("maps") / "hard" / "02_capacity_hell.txt")
    mountain = delivery_scenario(Path("maps") / "medium" / "01_dead_end_trap.txt")
    challenger = delivery_scenario(
        Path("maps") / "challenger" / "01_the_impossible_dream.txt"
    )

    assert coastal.locality == "Aveiro"
    assert coastal.region == "Ria de Aveiro"
    assert urban.locality == "Lisboa"
    assert mountain.locality == "Alvoco da Serra"
    assert mountain.region == "Serra da Estrela"
    assert challenger.locality == "Figueiró dos Vinhos"
    assert coastal != urban


def test_visualizer_replays_every_supplied_map_without_adding_turns() -> None:
    """Build complete visual states for all maps without editing their routes."""
    for map_path in sorted(MAP_DIRECTORY.rglob("*.txt")):
        map_data = MapParser().parse_file(map_path)
        turns = FlyInScheduler(map_data).solve()
        frames = build_visual_frames(map_data, turns)
        final = frames[-1]

        assert max(frame.turn_number for frame in frames) == len(turns)
        assert all(drone.delivered for drone in final.drones)
        assert all(not drone.parcel_loaded for drone in final.drones)
