"""Serve the local browser-based Fly-In delivery game."""

from __future__ import annotations

import argparse
import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Type
from urllib.parse import unquote, urlsplit

from model import MapData
from parser import MapFormatError, MapParser
from scheduler import FlyInScheduler, SchedulingError
from simulation_validator import SimulationValidator
from visualizer import (
    VisualFrame,
    VisualizerError,
    build_visual_frames,
    delivery_scenario,
)


PROJECT_ROOT = Path(__file__).resolve().parent
MAP_ROOT = PROJECT_ROOT / "maps"
WEB_ROOT = PROJECT_ROOT / "web"
JsonObject = dict[str, object]

_LEVEL_LABELS = {
    "easy": "Village Routes",
    "medium": "Coastal & Historic Routes",
    "hard": "City & Mountain Challenges",
    "challenger": "Extra Challenge",
}


def _map_title(path: Path) -> str:
    """Make a readable map title from the supplied filename."""
    words = path.stem.split("_", maxsplit=1)
    title = words[-1] if len(words) == 2 else path.stem
    return title.replace("_", " ").title()


def discover_maps(maps_root: Path = MAP_ROOT) -> list[JsonObject]:
    """Return selectable maps without opening paths supplied by the browser."""
    root = maps_root.resolve()
    if not root.is_dir():
        raise OSError(f"Map directory does not exist: {root}")

    entries: list[JsonObject] = []
    for path in sorted(root.rglob("*.txt")):
        resolved = path.resolve()
        if not resolved.is_relative_to(root):
            continue
        map_id = path.relative_to(root).as_posix()
        scenario = delivery_scenario(path)
        level = path.parent.name
        entries.append(
            {
                "id": map_id,
                "level": level,
                "level_label": _LEVEL_LABELS.get(level, level.title()),
                "title": _map_title(path),
                "locality": scenario.locality,
                "region": scenario.region,
                "setting": scenario.setting,
            }
        )
    return entries


def build_map_payload(
    map_id: str,
    map_path: Path,
    map_data: MapData,
    schedule: list[str],
    frames: tuple[VisualFrame, ...],
) -> JsonObject:
    """Serialize a validated schedule and its visual states for the browser."""
    scenario = delivery_scenario(map_path)
    return {
        "id": map_id,
        "title": _map_title(map_path),
        "level": map_path.parent.name,
        "level_label": _LEVEL_LABELS.get(
            map_path.parent.name,
            map_path.parent.name.title(),
        ),
        "scenario": {
            "locality": scenario.locality,
            "region": scenario.region,
            "setting": scenario.setting,
        },
        "drone_count": map_data.drone_count,
        "turn_count": len(schedule),
        "zones": [
            {
                "name": zone.name,
                "x": zone.x,
                "y": zone.y,
                "role": zone.role.value,
                "type": zone.zone_type.value,
                "color": zone.color,
                "capacity": zone.capacity,
            }
            for zone in map_data.zones
        ],
        "connections": [
            {
                "name": connection.name,
                "from": connection.zone1,
                "to": connection.zone2,
                "capacity": connection.max_link_capacity,
            }
            for connection in map_data.connections
        ],
        "frames": [
            {
                "turn": frame.turn_number,
                "title": frame.title,
                "service": frame.is_visual_service,
                "drones": [
                    {
                        "id": drone.drone_id,
                        "zone": drone.zone_name,
                        "transit": drone.transit,
                        "status": drone.status,
                        "parcel_loaded": drone.parcel_loaded,
                        "delivered": drone.delivered,
                        "zone_occupancy": drone.zone_occupancy,
                        "zone_capacity": drone.zone_capacity,
                        "link": drone.link_name,
                        "link_occupancy": drone.link_occupancy,
                        "link_capacity": drone.link_capacity,
                    }
                    for drone in frame.drones
                ],
            }
            for frame in frames
        ],
    }


def _load_map_payload(map_id: str, map_path: Path) -> JsonObject:
    map_data = MapParser().parse_file(map_path)
    schedule = FlyInScheduler(map_data).solve()
    validation = SimulationValidator().validate(map_data, schedule)
    if not validation.is_valid:
        raise SchedulingError(validation.errors[0])
    frames = build_visual_frames(map_data, schedule)
    return build_map_payload(map_id, map_path, map_data, schedule, frames)


def make_request_handler(
    maps_root: Path = MAP_ROOT,
    web_root: Path = WEB_ROOT,
) -> Type[BaseHTTPRequestHandler]:
    """Create an HTTP handler constrained to known maps and static assets."""
    map_entries = discover_maps(maps_root)
    map_paths = {
        str(entry["id"]): maps_root / str(entry["id"])
        for entry in map_entries
    }
    static_assets = {
        "/": (web_root / "index.html", "text/html; charset=utf-8"),
        "/game.css": (web_root / "game.css", "text/css; charset=utf-8"),
        "/game.js": (
            web_root / "game.js",
            "text/javascript; charset=utf-8",
        ),
    }

    class InteractiveRequestHandler(BaseHTTPRequestHandler):
        def _send_bytes(
            self,
            body: bytes,
            content_type: str,
            status: int = 200,
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _send_json(self, payload: JsonObject, status: int = 200) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self._send_bytes(body, "application/json; charset=utf-8", status)

        def do_GET(self) -> None:
            request_path = unquote(urlsplit(self.path).path)
            if request_path == "/api/maps":
                self._send_json({"maps": map_entries})
                return

            map_prefix = "/api/maps/"
            if request_path.startswith(map_prefix):
                map_id = request_path[len(map_prefix):]
                map_path = map_paths.get(map_id)
                if map_path is None:
                    self._send_json({"error": "Map not found."}, 404)
                    return
                try:
                    payload = _load_map_payload(map_id, map_path)
                except (MapFormatError, SchedulingError, VisualizerError) as error:
                    self._send_json({"error": str(error)}, 422)
                    return
                except OSError as error:
                    self.log_error("Could not load map %s: %s", map_id, error)
                    self._send_json(
                        {"error": "Could not read the selected map."},
                        500,
                    )
                    return
                self._send_json(payload)
                return

            asset = static_assets.get(request_path)
            if asset is None:
                self._send_json({"error": "Not found."}, 404)
                return
            asset_path, content_type = asset
            try:
                body = asset_path.read_bytes()
            except OSError as error:
                self.log_error(
                    "Could not read static asset %s: %s",
                    asset_path,
                    error,
                )
                self._send_json(
                    {"error": "The interactive app files are unavailable."},
                    500,
                )
                return
            self._send_bytes(body, content_type)

    return InteractiveRequestHandler


def run_interactive(port: int = 0, open_browser: bool = True) -> None:
    """Start the loopback-only server and open the local game in a browser."""
    handler = make_request_handler()
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    server.daemon_threads = True
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"Fly-In interactive game: {url}")
    if open_browser and not webbrowser.open(url):
        print("Open the URL above in your browser to start.")
    print("Press Ctrl+C here to stop the local server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Fly-In interactive game.")
    finally:
        server.server_close()


def main(argv: list[str] | None = None) -> int:
    """Parse launcher options and run the local browser app."""
    parser = argparse.ArgumentParser(prog="python3 interactive.py")
    parser.add_argument(
        "--port",
        type=int,
        default=0,
        help="local port (default: choose an available port)",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="print the local URL without opening a browser",
    )
    options = parser.parse_args(argv)
    try:
        run_interactive(port=options.port, open_browser=not options.no_browser)
    except OSError as error:
        print(f"Could not start the interactive app: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
