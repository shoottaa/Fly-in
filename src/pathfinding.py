from src.graph import Graph
import heapq


class PathFinding:
    """Dijkstra-based pathfinder over a Graph."""

    def __init__(self, graph: Graph) -> None:
        """Initialize with a Graph instance.

        Args:
            graph: Navigation graph to search.
        """
        self.graph = graph

    def find_path(self, start: str, end: str) -> list[str] | None:
        """Find shortest path from start to end using Dijkstra.

        Blocked zones are skipped. Restricted zones cost 2.

        Args:
            start: Starting zone name.
            end: Destination zone name.

        Returns:
            Ordered list of zone names from start to end,
            or None if no path exists.
        """
        dist = {zone: float('inf') for zone in self.graph.zones}
        dist[start] = 0
        previous: dict[str, str | None] = {
            zone: None for zone in self.graph.zones
        }
        heap: list[tuple[int, str]] = [(0, start)]
        visited: set[str] = set()

        while heap:
            current_dist, current_zone = heapq.heappop(heap)
            if current_zone in visited:
                continue
            visited.add(current_zone)

            if current_zone == end:
                path = []
                node: str | None = end
                while node is not None:
                    path.append(node)
                    node = previous[node]
                return list(reversed(path))

            neighbors = sorted(
                self.graph.get_neighbors(current_zone),
                key=lambda n: 0 if (
                    (z := self.graph.get_zone(n))
                    and z.zone_type == "priority"
                ) else 1
            )
            for neighbor in neighbors:
                if neighbor in visited:
                    continue
                neighbor_zone = self.graph.get_zone(neighbor)
                if (neighbor_zone is None
                        or neighbor_zone.zone_type == "blocked"):
                    continue
                try:
                    cost = self.graph.get_movement_cost(neighbor)
                except ValueError:
                    continue
                new_dist = current_dist + cost
                if new_dist < dist[neighbor]:
                    dist[neighbor] = new_dist
                    previous[neighbor] = current_zone
                    heapq.heappush(heap, (new_dist, neighbor))
        return None

    def get_path_cost(self, path: list[str]) -> int:
        """Compute total movement cost for a given path.

        Args:
            path: Ordered list of zone names.

        Returns:
            Sum of movement costs for all zones after the first.
        """
        total_cost = 0
        for zone_name in path[1:]:
            total_cost += self.graph.get_movement_cost(zone_name)
        return total_cost
