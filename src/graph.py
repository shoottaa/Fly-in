from src.parsing import Zone, Connection


class Graph:
    """Represents the drone navigation network as a graph."""

    def __init__(
            self,
            zones: dict[str, Zone],
            connections: list[Connection]
    ) -> None:
        """Initialize the graph with zones and connections.

        Args:
            zones: Mapping of zone name to Zone object.
            connections: List of Connection objects defining edges.
        """
        self.zones = zones
        self.connections = connections
        self._neightbours: dict[str, list[str]] = {name: [] for name in zones}
        self._conn_map: dict[frozenset[str], Connection] = {}
        for conn in connections:
            self._neightbours[conn.a].append(conn.b)
            self._neightbours[conn.b].append(conn.a)
            self._conn_map[frozenset({conn.a, conn.b})] = conn

    def get_neighbors(self, name: str) -> list[str]:
        """Return adjacent zone names for the given zone.

        Args:
            name: Zone name to query.

        Returns:
            List of neighboring zone names.
        """
        return self._neightbours.get(name, [])

    def get_zone(self, name: str) -> Zone | None:
        """Return Zone by name, or None if not found.

        Args:
            name: Zone name.

        Returns:
            Matching Zone or None.
        """
        return self.zones.get(name)

    def get_connection(self, a: str, b: str) -> Connection | None:
        """Return Connection between two zones, or None if not found.

        Args:
            a: First zone name.
            b: Second zone name.

        Returns:
            Matching Connection or None.
        """
        return self._conn_map.get(frozenset({a, b}))

    def get_movement_cost(self, zone_name: str) -> int:
        """Return movement cost to enter a zone.

        Args:
            zone_name: Target zone name.

        Returns:
            1 for normal/priority zones, 2 for restricted.

        Raises:
            ValueError: If zone unknown or blocked.
        """
        zone = self.get_zone(zone_name)
        if zone is None:
            raise ValueError(f"Unknown zone: {zone_name}")
        if zone.zone_type == "blocked":
            raise ValueError(f"Zone '{zone_name}' is blocked.")
        if zone.zone_type == "restricted":
            return 2
        return 1
