import heapq
from src.parsing import Connection, Zone

COST = {
    "normal": 1,
    "restricted": 2,
    "priority": 1,
}


class Drone:
    def __init__(self, drone_id: int, start: Zone) -> None:
        self.id = drone_id
        self.current_zone: Zone = start
        self.path: list[Zone] = []
        self.arrived: bool = False


class Pathfinding:
    def __init__(
        self,
        zones: dict[str, Zone],
        connections: list[Connection],
        nb_drones: int,
        start: Zone,
        end: Zone,
    ) -> None:
        self.zones = zones
        self.connections = connections
        self.nb_drones = nb_drones
        self.start = start
        self.end = end
        self.drones: list[Drone] = [
            Drone(i, start) for i in range(1, nb_drones + 1)
        ]
        self.queue: list[tuple[int, Drone]] = []
        self.graph = self._build_graph()

    def _build_departure_queue(self) -> None:
        for drone in self.drones:
            heapq.heappush(self.queue, (drone.id, drone))

    def _build_graph(self) -> dict[str, list[tuple[str, int]]]:
        graph: dict[str, list[tuple[str, int]]] = {
            zone_name: []for zone_name in self.zones
        }
        for conn in self.connections:
            cost = COST[self.zones[conn.b].zone_type]
            graph[conn.a].append((conn.b, cost))
            cost = COST[self.zones[conn.a].zone_type]
            graph[conn.b].append((conn.a, cost))
        return graph

    def dijkstra(self, start: Zone, end: Zone) -> list[Zone]:
        queue = [(0, start.name, [start])]
        visited = set()
        while queue:
            cost, current_name, path = heapq.heappop(queue)
            if current_name in visited:
                continue
            visited.add(current_name)
            if current_name == end.name:
                return path
            for neighbor_name, neighbor_cost in self.graph[current_name]:
                if neighbor_name not in visited:
                    heapq.heappush(queue, (cost + neighbor_cost, neighbor_name,
                                           path + [self.zones[neighbor_name]]))
        return []

    def assign_paths(self) -> None:
        path = self.dijkstra(self.start, self.end)
        for drone in self.drones:
            drone.path = path
