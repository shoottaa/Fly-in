import sys
from src.parsing import parse, validate
from src.pathfinding import Pathfinding


def read_file(path: str) -> list[str]:
    with open(path, "r") as f:
        return f.readlines()


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python main.py <map_file>")
        sys.exit(1)

    file_path = sys.argv[1]

    if not file_path.endswith(".txt"):
        print("Error: The file must be a .txt file.")
        sys.exit(1)

    lines = read_file(file_path)
    zones, connections, nb_drones = parse(lines)
    start_zone, end_zone = validate(zones, nb_drones)
    assert nb_drones is not None

    pathfinding = Pathfinding(zones, connections, nb_drones, start_zone,
                              end_zone)
    pathfinding._build_departure_queue()
    pathfinding.assign_paths()


if __name__ == "__main__":
    main()
