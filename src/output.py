from src.parsing import Zone


COLORS = {
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "gray": "\033[90m",
    "orange": "\033[33m",
    "reset": "\033[0m"
}


def print_coloured(turns: list[list[str]], zones: dict[str, Zone]) -> None:
    """Print simulation turns with zone-based color coding.

    Args:
        turns: List of turns, each a list of move strings.
        zones: Mapping of zone name to Zone for color lookup.
    """
    for i, turn in enumerate(turns, start=1):
        print(f"Turn {i}: ", end="")
        for move in turn:
            zone_name = move.split("-", 1)[1]
            zone = zones.get(zone_name)
            color = COLORS.get(zone.color, "\033[37m") if zone else ""
            reset = COLORS["reset"] if color else ""
            print(f"{color}{move}{reset}", end=" ")
        print()
    print(f"\nDone in {len(turns)} turns.")
