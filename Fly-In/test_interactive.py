"""Tests for the local browser application's map API."""

import json
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import urlopen

from interactive import discover_maps, make_request_handler


PROJECT_ROOT = Path(__file__).parent
MAP_DIRECTORY = PROJECT_ROOT / "maps"
WEB_DIRECTORY = PROJECT_ROOT / "web"


def test_map_catalog_includes_levels_and_portuguese_scenarios() -> None:
    """Expose the supplied maps with their level and selected city."""
    maps = discover_maps(MAP_DIRECTORY)

    assert len(maps) == 10
    linear = next(
        entry for entry in maps if entry["id"] == "easy/01_linear_path.txt"
    )
    challenger = next(
        entry
        for entry in maps
        if entry["id"] == "challenger/01_the_impossible_dream.txt"
    )
    assert linear["title"] == "Linear Path"
    assert linear["locality"] == "Piódão"
    assert challenger["level_label"] == "Extra Challenge"
    assert challenger["locality"] == "Figueiró dos Vinhos"


def test_local_api_returns_a_replay_validated_map_and_frames() -> None:
    """Serve the selected map, coordinates, capacities, and visual timeline."""
    handler = make_request_handler(MAP_DIRECTORY, WEB_DIRECTORY)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_port}"
    try:
        with urlopen(f"{base_url}/api/maps", timeout=5) as response:
            catalog = json.loads(response.read().decode("utf-8"))
        with urlopen(
            f"{base_url}/api/maps/{quote('easy/01_linear_path.txt', safe='')}",
            timeout=5,
        ) as response:
            payload = json.loads(response.read().decode("utf-8"))

        assert len(catalog["maps"]) == 10
        assert payload["scenario"]["locality"] == "Piódão"
        assert payload["turn_count"] == 4
        assert payload["zones"][0]["x"] == 0
        assert payload["zones"][-1]["capacity"] is None
        assert payload["frames"][-1]["drones"][0]["delivered"]
        assert payload["frames"][-1]["drones"][0]["parcel_loaded"] is False
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_local_api_rejects_paths_outside_the_map_catalog() -> None:
    """Do not allow URL paths to select files outside the maps directory."""
    handler = make_request_handler(MAP_DIRECTORY, WEB_DIRECTORY)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    server.daemon_threads = True
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = (
        f"http://127.0.0.1:{server.server_port}/api/maps/"
        f"{quote('../README.md', safe='')}"
    )
    try:
        try:
            urlopen(url, timeout=5)
        except HTTPError as error:
            assert error.code == 404
        else:
            raise AssertionError("an unlisted path should not be served")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
