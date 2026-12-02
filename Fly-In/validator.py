"""Validate the structural consistency of parsed Fly-In maps."""

from model import MapData, Zone, ZoneRole, ZoneType


class MapValidator:
    """Check whole-map rules that need the complete parsed map."""

    def validate(self, map_data: MapData) -> tuple[str, ...]:
        """Return line-numbered errors for invalid map-wide declarations."""
        errors: list[str] = []
        if map_data.drone_count <= 0:
            errors.append(
                f"Line {map_data.drone_line}: nb_drones must be greater than zero."
            )

        zones_by_name: dict[str, Zone] = {}
        for zone in map_data.zones:
            if zone.name in zones_by_name:
                errors.append(
                    f"Line {zone.line_number}: duplicate zone name {zone.name!r}."
                )
            zones_by_name[zone.name] = zone
            if zone.role is ZoneRole.HUB and zone.max_drones <= 0:
                errors.append(
                    f"Line {zone.line_number}: zone {zone.name!r} capacity "
                    "must be greater than zero."
                )
            if (
                zone.zone_type is ZoneType.BLOCKED
                and zone.role is ZoneRole.HUB
                and zone.capacity is not None
                and zone.capacity <= 0
            ):
                pass

        for role, label in (
            (ZoneRole.START, "start_hub"),
            (ZoneRole.END, "end_hub"),
        ):
            matching_zones = [
                zone for zone in map_data.zones if zone.role is role
            ]
            if not matching_zones:
                errors.append(
                    f"Line {map_data.eof_line}: map must contain one {label}; "
                    "found none."
                )
            elif len(matching_zones) > 1:
                errors.append(
                    f"Line {matching_zones[1].line_number}: duplicate {label}."
                )

        seen_connections: set[frozenset[str]] = set()
        for connection in map_data.connections:
            if connection.zone1 not in zones_by_name:
                errors.append(
                    f"Line {connection.line_number}: connection "
                    f"{connection.name!r} references unknown zone "
                    f"{connection.zone1!r}."
                )
            if connection.zone2 not in zones_by_name:
                errors.append(
                    f"Line {connection.line_number}: connection "
                    f"{connection.name!r} references unknown zone "
                    f"{connection.zone2!r}."
                )
            if connection.zone1 == connection.zone2:
                errors.append(
                    f"Line {connection.line_number}: connection "
                    f"{connection.name!r} cannot link a zone to itself."
                )

            endpoints = frozenset((connection.zone1, connection.zone2))
            if endpoints in seen_connections:
                errors.append(
                    f"Line {connection.line_number}: duplicate connection "
                    f"between {connection.zone1!r} and {connection.zone2!r}."
                )
            seen_connections.add(endpoints)

            if connection.max_link_capacity <= 0:
                errors.append(
                    f"Line {connection.line_number}: connection "
                    f"{connection.name!r} capacity must be greater than zero."
                )

        return tuple(errors)
