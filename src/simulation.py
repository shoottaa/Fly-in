from src.pathfinding import PathFinding
from src.parsing import Zone
from src.graph import Graph


class Drone:
    """Single drone agent tracking position and path state."""

    def __init__(self, drone_id: int, start: str) -> None:
        """Initialize drone at starting zone.

        Args:
            drone_id: Unique drone identifier.
            start: Name of starting zone.
        """
        self.id = drone_id
        self.current_zone = start
        self.path: list[str] = []
        self.path_index = 0
        self.done = False
        self.in_transit = False
        self.transit_dest = ""
        self.transit_conn = ""


class Simulation:
    """Turn-based drone routing simulation with capacity constraints."""

    def __init__(
            self,
            graph: Graph,
            nb_drones: int,
            start_zone: Zone,
            end_zone: Zone,
            pathfinder: PathFinding
    ) -> None:
        """Initialize simulation.

        Args:
            graph: Navigation graph.
            nb_drones: Number of drones to simulate.
            start_zone: Zone where all drones begin.
            end_zone: Zone all drones must reach.
            pathfinder: PathFinding instance for route computation.
        """
        self.graph = graph
        self.nb_drones = nb_drones
        self.start = start_zone.name
        self.end = end_zone.name
        self.pf = pathfinder
        self.drones = [Drone(i + 1, start_zone.name) for i in range(nb_drones)]

    def run(self) -> list[list[str]]:
        """Run simulation until all drones reach the end zone.

        Returns:
            List of turns, each turn being a list of move strings
            in the format 'D<id>-<zone>'.
        """
        turn = []
        while not all(d.done for d in self.drones):
            turn_moves = self._step()
            if turn_moves:
                turn.append(turn_moves)
        return turn

    def _step(self) -> list[str]:
        """Advance simulation by one turn.

        Moves each drone one step along its path, respecting zone
        capacity, connection capacity, and restricted-zone transit.

        Returns:
            List of move strings for this turn.
        """
        moves = []
        zone_arrivals: dict[str, int] = {}
        conn_usage: dict[frozenset[str], int] = {}

        for drone in self.drones:
            if drone.done:
                continue

            if not drone.path:
                path = self.pf.find_path(drone.current_zone, self.end)
                if path is None:
                    continue
                drone.path = path
                drone.path_index = 0

            if drone.in_transit:
                moves.append(f"D{drone.id}-{drone.transit_dest}")
                drone.current_zone = drone.transit_dest
                drone.path_index += 1
                drone.in_transit = False
                if drone.current_zone == self.end:
                    drone.done = True
                continue

            if drone.path_index + 1 >= len(drone.path):
                continue
            next_zone = drone.path[drone.path_index + 1]
            zone_obj = self.graph.get_zone(next_zone)
            conn = self.graph.get_connection(drone.current_zone, next_zone)
            conn_key = frozenset({drone.current_zone, next_zone})
            current_in_zone = sum(
                1 for d in self.drones
                if d.current_zone == next_zone
                and not d.done and not d.in_transit
            )
            arrivals = zone_arrivals.get(next_zone, 0)
            max_capacity = zone_obj.max_drones if zone_obj else 1
            if (next_zone != self.end
                    and current_in_zone + arrivals >= max_capacity):
                continue

            conn_cap = conn.capacity if conn else 1
            if conn_usage.get(conn_key, 0) >= conn_cap:
                continue

            if zone_obj and zone_obj.zone_type == "restricted":
                conn_name = f"{drone.current_zone}-{next_zone}"
                moves.append(f"D{drone.id}-{conn_name}")
                drone.in_transit = True
                drone.transit_dest = next_zone
                drone.transit_conn = conn_name
            else:
                moves.append(f"D{drone.id}-{next_zone}")
                drone.current_zone = next_zone
                drone.path_index += 1
                if drone.current_zone == self.end:
                    drone.done = True
            zone_arrivals[next_zone] = arrivals + 1
            conn_usage[conn_key] = conn_usage.get(conn_key, 0) + 1
        return moves
