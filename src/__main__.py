from src.parsing import parse, validate
from src.graph import Graph
from src.pathfinding import PathFinding
from src.simulation import Simulation
from src.output import print_coloured
import argparse
import sys


def read_file(path: str) -> list[str]:
    """Read file contents."""
    with open(path, "r") as f:
        return f.readlines()


def main() -> None:
    """Main entry point for the drone routing simulator."""
    parser = argparse.ArgumentParser()
    parser.add_argument("map", help="Path to the input .txt map file")
    args = parser.parse_args()
    file_path = args.map

    if not file_path.endswith(".txt"):
        print("Error: The file must be a .txt file.")
        sys.exit(1)

    try:
        lines = read_file(file_path)
        zones, connections, nb_drones = parse(lines)
        start_zone, end_zone = validate(zones, nb_drones)
        assert nb_drones is not None
        graph = Graph(zones, connections)
        pathfinder = PathFinding(graph)
        sim = Simulation(graph, nb_drones, start_zone, end_zone, pathfinder)
        turns = sim.run()
        print_coloured(turns, zones)

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
