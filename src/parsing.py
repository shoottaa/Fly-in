VALID_TYPES = {"normal", "blocked", "restricted", "priority"}


class Zone:
    def __init__(
            self,
            name: str,
            x: int,
            y: int,
            role: str = "hub",
            zone_type: str = "normal",
            max_drones: int = 1,
            color: str = ""
    ) -> None:
        self.name = name
        self.x = x
        self.y = y
        self.role = role
        self.zone_type = zone_type
        self.max_drones = max_drones
        self.color = color


class Connection:
    def __init__(self, a: str, b: str, capacity: int = 1) -> None:
        self.a = a
        self.b = b
        self.capacity = capacity


def parse_nb_drones(line: str, line_number: int) -> int:
    try:
        _, value = line.split(":")
        nb_drones = int(value.strip())
        if nb_drones <= 0:
            raise ValueError("Number of drones must be a positive integer.")
        return nb_drones
    except ValueError as e:
        raise ValueError(f"Error on line {line_number}: {e}")


def parse_zone(line: str, line_number: int, role: str) -> Zone:
    try:
        _, rest = line.split(":", 1)
        parts = rest.strip().split()
        name = parts[0]
        x = int(parts[1])
        y = int(parts[2])
        zone_type = "normal"
        max_drones = 1
        color = ""

        if "[" in line:
            meta = line.split("[")[1].split("]")[0]
            for item in meta.split():
                if "=" not in item:
                    continue
                key, value = item.split("=", 1)
                if key == "zone":
                    if value not in VALID_TYPES:
                        raise ValueError(f"Invalid zone type: {value}")
                    zone_type = value
                elif key == "max_drones":
                    max_drones = int(value)
                    if max_drones <= 0:
                        raise ValueError(
                            "max_drones must be a positive integer."
                        )
                elif key == "color":
                    color = value

        return Zone(name, x, y, role, zone_type, max_drones, color)
    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"Error parsing zone on line {line_number}: {e}")


def parse_connection(
        line: str,
        zones: dict[str, Zone],
        line_num: int,
        seen: set[frozenset[str]]
) -> Connection:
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
                if "=" not in item:
                    continue
                k, v = item.split("=", 1)
                if k == "max_link_capacity":  # typo corrigée
                    capacity = int(v)
                    if capacity <= 0:
                        raise ValueError(
                            "max_link_capacity must be a positive integer."
                        )

        key: frozenset[str] = frozenset({a, b})
        if key in seen:
            raise ValueError(
                f"Duplicate connection {a}-{b} on line {line_num}."
            )
        seen.add(key)

        return Connection(a, b, capacity)

    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"Error parsing connection on line {line_num}: {e}")


def parse(
        lines: list[str]
) -> tuple[dict[str, Zone], list[Connection], int | None]:
    zones = {}
    connections = []
    nb_drones = None
    seen_connections: set[frozenset[str]] = set()

    for i, line in enumerate(lines, start=1):
        line = line.strip()

        if not line or line.startswith("#"):
            continue

        if line.startswith("nb_drones:"):
            nb_drones = parse_nb_drones(line, i)
        elif line.startswith("start_hub:"):
            zone = parse_zone(line, i, "start")
            if zone.name in zones:
                raise ValueError(
                    f"Duplicate zone name '{zone.name}' on line {i}."
                )
            zones[zone.name] = zone
        elif line.startswith("end_hub:"):
            zone = parse_zone(line, i, "end")
            if zone.name in zones:
                raise ValueError(
                    f"Duplicate zone name '{zone.name}' on line {i}."
                )
            zones[zone.name] = zone
        elif line.startswith("hub:"):
            zone = parse_zone(line, i, "hub")
            if zone.name in zones:
                raise ValueError(
                    f"Duplicate zone name '{zone.name}' on line {i}."
                )
            zones[zone.name] = zone
        elif line.startswith("connection:"):
            conn = parse_connection(line, zones, i, seen_connections)
            connections.append(conn)
        else:
            raise ValueError(f"Invalid line on {i}: {line}")
    return zones, connections, nb_drones


def validate(
        zones: dict[str, Zone],
        nb_drones: int | None
) -> tuple[Zone, Zone]:
    if nb_drones is None:
        raise ValueError("Missing nb_drones definition.")

    starts = [z for z in zones.values() if z.role == "start"]
    ends = [z for z in zones.values() if z.role == "end"]

    if len(starts) != 1:
        raise ValueError(f"Expected 1 start_hub, found {len(starts)}.")
    if len(ends) != 1:
        raise ValueError(f"Expected 1 end_hub, found {len(ends)}.")

    return starts[0], ends[0]
