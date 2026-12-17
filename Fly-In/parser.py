"""Parse map files into the data models used by the validator."""

import re
from pathlib import Path

from model import Connection, MapData, Zone, ZoneRole, ZoneType
from validator import MapValidator


class MapFormatError(ValueError):
    """Report a syntax error in a map file."""


class MapParser:
    """Convert map text and files into typed map data."""

    _DRONE_COUNT_PATTERN = re.compile(r"^nb_drones:\s*(\d+)$")
    _ZONE_PATTERN = re.compile(
        r"^(start_hub|hub|end_hub):\s+"
        r"([^\-\s]+)\s+(-?\d+)\s+(-?\d+)"
        r"(?:\s+\[(.*)\])?$"
    )
    _CONNECTION_PATTERN = re.compile(
        r"^connection:\s+([^\-\s]+)-([^\-\s]+)(?:\s+\[(.*)\])?$"
    )
    _OPTION_VALUE_PATTERN = re.compile(r"^\S+$")

    def parse_file(self, path: Path) -> MapData:
        """Read and parse one UTF-8 map file, reporting file errors clearly."""
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise MapFormatError(
                f"Line 1: cannot read map file {str(path)!r}: {error}."
            ) from error
        return self.parse(text)

    def parse(self, text: str) -> MapData:
        """Parse declarations, ignoring blank lines and comments."""
        drone_count: int | None = None
        drone_line: int | None = None
        zones: list[Zone] = []
        connections: list[Connection] = []
        zone_names: set[str] = set()
        first_declaration_seen = False

        for line_number, original_line in enumerate(text.splitlines(), start=1):
            line = original_line.split("#", maxsplit=1)[0].strip()
            if not line:
                continue

            if not first_declaration_seen:
                first_declaration_seen = True
                if not line.startswith("nb_drones:"):
                    raise MapFormatError(
                        f"Line {line_number}: nb_drones must be the first "
                        "non-comment line."
                    )

            drone_match = self._DRONE_COUNT_PATTERN.fullmatch(line)
            if drone_match is None and line.startswith("nb_drones:"):
                raise MapFormatError(
                    f"Line {line_number}: nb_drones must be a positive "
                    "integer."
                )
            if drone_match is not None:
                if drone_count is not None:
                    raise MapFormatError(
                        f"Line {line_number}: duplicate 'nb_drones' declaration."
                    )
                drone_count = int(drone_match.group(1))
                if drone_count <= 0:
                    raise MapFormatError(
                        f"Line {line_number}: nb_drones must be greater than zero."
                    )
                drone_line = line_number
                continue

            zone_match = self._ZONE_PATTERN.fullmatch(line)
            if zone_match is not None:
                zone = self._parse_zone(zone_match, line_number)
                zones.append(zone)
                zone_names.add(zone.name)
                continue

            connection_match = self._CONNECTION_PATTERN.fullmatch(line)
            if connection_match is not None:
                connection = self._parse_connection(
                    connection_match, line_number
                )
                if connection.zone1 == connection.zone2:
                    raise MapFormatError(
                        f"Line {line_number}: a connection cannot link a zone "
                        "to itself."
                    )
                for endpoint in (connection.zone1, connection.zone2):
                    if endpoint not in zone_names:
                        raise MapFormatError(
                            f"Line {line_number}: connection references zone "
                            f"{endpoint!r} before it is defined."
                        )
                connections.append(connection)
                continue

            keyword = line.split(":", maxsplit=1)[0]
            if keyword in ("start_hub", "hub", "end_hub"):
                raise MapFormatError(
                    f"Line {line_number}: malformed {keyword} declaration; "
                    "expected '<name> <x> <y> [metadata]' with integer "
                    "coordinates, no dashes or spaces in the name, and "
                    "metadata closed with ']'."
                )
            if keyword == "connection":
                raise MapFormatError(
                    f"Line {line_number}: malformed connection declaration; "
                    "expected '<zone1>-<zone2> [metadata]'."
                )
            raise MapFormatError(
                f"Line {line_number}: unknown declaration {keyword!r}."
            )

        if drone_count is None:
            if not first_declaration_seen:
                line_number = max(1, len(text.splitlines()) + 1)
                reason = "map file is empty or contains no declarations."
            else:
                line_number = len(text.splitlines()) + 1
                reason = "map is missing required 'nb_drones' declaration."
            raise MapFormatError(f"Line {line_number}: {reason}")

        map_data = MapData(
            drone_count=drone_count,
            zones=tuple(zones),
            connections=tuple(connections),
            drone_line=drone_line or 1,
            eof_line=max(1, len(text.splitlines()) + 1),
        )
        validation_errors = MapValidator().validate(map_data)
        if validation_errors:
            raise MapFormatError(validation_errors[0])
        return map_data

    def _parse_zone(self, match: re.Match[str], line_number: int) -> Zone:
        """Build one zone from a matched zone declaration."""
        options = self._parse_options(
            match.group(5),
            frozenset({"color", "zone", "max_drones"}),
            line_number,
        )
        try:
            zone_type = ZoneType(options.get("zone", ZoneType.NORMAL.value))
        except ValueError as error:
            raise MapFormatError(
                f"Line {line_number}: unknown zone type {options['zone']!r}."
            ) from error

        role = ZoneRole(match.group(1))
        max_drones = options.get("max_drones")
        parsed_capacity = (
            self._parse_integer(
                max_drones,
                f"zone {match.group(2)!r} capacity",
                line_number,
                require_positive=role is ZoneRole.HUB,
            )
            if max_drones is not None
            else 1
        )
        return Zone(
            name=match.group(2),
            x=int(match.group(3)),
            y=int(match.group(4)),
            role=role,
            zone_type=zone_type,
            color=options.get("color"),
            max_drones=parsed_capacity,
            line_number=line_number,
        )

    def _parse_connection(
        self, match: re.Match[str], line_number: int
    ) -> Connection:
        """Build one connection while preserving its written endpoint order."""
        options = self._parse_options(
            match.group(3),
            frozenset({"max_link_capacity"}),
            line_number,
        )
        capacity = options.get("max_link_capacity")
        connection_name = f"{match.group(1)}-{match.group(2)}"
        parsed_capacity = (
            self._parse_integer(
                capacity,
                f"connection {connection_name!r} capacity",
                line_number,
            )
            if capacity is not None
            else 1
        )
        return Connection(
            zone1=match.group(1),
            zone2=match.group(2),
            max_link_capacity=parsed_capacity,
            line_number=line_number,
        )

    def _parse_options(
        self,
        option_text: str | None,
        allowed_options: frozenset[str],
        line_number: int,
    ) -> dict[str, str]:
        """Read whitespace-separated key/value options and reject unknown keys."""
        if option_text is None:
            return {}
        if not option_text.strip():
            raise MapFormatError(f"Line {line_number}: empty option list.")

        options: dict[str, str] = {}
        for token in option_text.split():
            key, separator, value = token.partition("=")
            if (
                not separator
                or not key
                or not value
                or self._OPTION_VALUE_PATTERN.fullmatch(value) is None
            ):
                raise MapFormatError(
                    f"Line {line_number}: malformed option {token!r}."
                )
            if key not in allowed_options:
                raise MapFormatError(
                    f"Line {line_number}: unknown option {key!r}."
                )
            if key in options:
                raise MapFormatError(
                    f"Line {line_number}: duplicate option {key!r}."
                )
            options[key] = value
        return options

    def _parse_integer(
        self,
        value: str,
        field: str,
        line_number: int,
        *,
        require_positive: bool = True,
    ) -> int:
        """Convert an integer-valued option and report invalid values clearly."""
        try:
            parsed = int(value)
        except ValueError as error:
            raise MapFormatError(
                f"Line {line_number}: {field} must be an integer."
            ) from error
        if require_positive and parsed <= 0:
            raise MapFormatError(
                f"Line {line_number}: {field} must be greater than zero."
            )
        return parsed
