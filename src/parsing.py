VALID_TYPES = {"normal", "blocked", "restricted", "priority"}


class Zone:
    def __init__(
            self,
            name: str,
            x: int,
            y: int,
            zone_type: str = "normal",
            max_drones: int = 1
    ) -> None:
        self.name = name
        self.x = x
        self.y = y
        self.zone_type = zone_type
        self.max_drones = max_drones


class Connection:
    def __init__(self, a: str, b: str, capacity: int = 1) -> None:
        self.a = a
        self.b = b
        self.capacity = capacity


def parse_nb_drones(line: str, line_number: int) -> int:
    try:
        _, value = line.split(":")
        nb_drones = int(value.strip())
        if nb_drones < 0:
            raise ValueError("Number of drones cannot be negative.")
        return nb_drones
    except ValueError as e:
        print(f"Error parsing number of drones on line {line_number}: {e}")
        return 0


def parse_zone(line: str, line_number: int, zone_type: str) -> Zone:
    try:
        _, rest = line.split(":")
        parts = rest.strip().split()
        name = parts[0]
        x = int(parts[1])
        y = int(parts[2])
        zone_type = "normal"
        max_drones = 1

        if "[" in line:
            meta = line.split("[")[1].split("]")[0]
            for item in meta.split(" "):
                key, value = item.split("=")
                if key == "zone":
                    if value not in VALID_TYPES:
                        raise ValueError(f"Invalid zone type: {value}")
                    zone_type = value
                elif key == "max_drones":
                    max_drones = int(value)
        return Zone(name, x, y, zone_type, max_drones)
    except Exception as e:
        raise ValueError(f"Error parsing zone on line {line_number}: {e}")


def parse_connection(line: str, zones: dict, line_num: int) -> Connection:
    try:
        _, rest = line.split(":", 1)
        main = rest.strip().split()[0]
        a, b = main.split("-")

        if a not in zones or b not in zones:
            raise ValueError("Connection references undefined zones.")

        capacity = 1

        if "[" in line:
            meta = line.split("[")[1].split("]")[0]
            for item in meta.split():
                key, value = item.split("=")
                if key == "max_link_capacity":
                    capacity = int(value)

        return Connection(a, b, capacity)

    except Exception as e:
        raise ValueError(f"Error parsing connection on line {line_num}: {e}")


def parse(
        lines: list[str]
) -> tuple[dict[str, Zone], list[Connection], int | None]:
    zones = {}
    connections = []
    nb_drones = None

    for i, line in enumerate(lines, start=1):
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        if line.startswith("nb_drones:"):
            nb_drones = parse_nb_drones(line, i)
        elif line.startswith("start_hub:"):
            zone = parse_zone(line, i, "start")
            zones[zone.name] = zone
        elif line.startswith("end_hub:"):
            zone = parse_zone(line, i, "end")
            zones[zone.name] = zone
        elif line.startswith("hub:"):
            zone = parse_zone(line, i, "hub")
            zones[zone.name] = zone
        elif line.startswith("connection:"):
            conn = parse_connection(line, zones, i)
            connections.append(conn)
        else:
            raise ValueError(f"Invalid line on {i}: {line}")
    return zones, connections, nb_drones


def validate(zones: dict) -> None:
    start = [z for z in zones.values() if z.zone_type == "start"]
    end = [z for z in zones.values() if z.zone_type == "end"]

    if len(start) != 1:
        raise ValueError("There must be exactly one start hub.")
    if len(end) != 1:
        raise ValueError("There must be exactly one end hub.")
