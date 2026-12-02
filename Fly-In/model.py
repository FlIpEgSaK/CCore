"""Data models for the Fly-In map format."""

from dataclasses import dataclass
from enum import Enum


class ZoneType(str, Enum):
    """Describe how a drone moves through a zone."""

    NORMAL = "normal"
    RESTRICTED = "restricted"
    PRIORITY = "priority"
    BLOCKED = "blocked"


class ZoneRole(str, Enum):
    """Describe a zone's place in the map."""

    START = "start_hub"
    HUB = "hub"
    END = "end_hub"


@dataclass(frozen=True)
class Zone:
    """Store a zone's identity, position, role, metadata, and source line."""

    name: str
    x: int
    y: int
    role: ZoneRole
    zone_type: ZoneType = ZoneType.NORMAL
    color: str | None = None
    max_drones: int = 1
    line_number: int = 1

    @property
    def capacity(self) -> int | None:
        """Return None for unlimited endpoints or the zone's finite capacity."""
        if self.role in (ZoneRole.START, ZoneRole.END):
            return None
        return self.max_drones


@dataclass(frozen=True)
class Connection:
    """Store a bidirectional link, capacity, and original source line."""

    zone1: str
    zone2: str
    max_link_capacity: int = 1
    line_number: int = 1

    @property
    def name(self) -> str:
        """Return the link name in its original map-file endpoint order."""
        return f"{self.zone1}-{self.zone2}"


@dataclass(frozen=True)
class MapData:
    """Collect parsed map data and source lines for map-level validation."""

    drone_count: int
    zones: tuple[Zone, ...]
    connections: tuple[Connection, ...]
    drone_line: int = 1
    eof_line: int = 1
