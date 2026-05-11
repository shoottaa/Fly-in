# 42-Fly-in

*This project has been created as part of the 42 curriculum by egaudich.*

---

## Description

**Fly-in** is a turn-based drone routing simulator. Given a map file describing an airspace as a weighted graph of zones and connections, the program moves a fleet of drones from a single departure hub to a single arrival hub in the minimum number of turns, while respecting per-zone and per-connection capacity constraints.

The goal is to route all drones as efficiently as possible without collisions or capacity violations.

---

## Instructions

### Requirements

- Python ≥ 3.10
- [uv](https://github.com/astral-sh/uv) (package manager)

### Installation

```bash
make install
```

### Run

```bash
make run FILE=maps/easy/01_linear_path.txt
```

Or directly:

```bash
uv run python3 -m src <map_file.txt>
```

### Lint

```bash
make lint         # flake8 + mypy
make lint-strict  # mypy --strict
```

### Debug

```bash
make debug        # run under pdb
```

---

## Algorithm Choices and Implementation Strategy

### Graph Representation

The airspace is modelled as an undirected weighted graph (`graph.py`). Zones are nodes and connections are edges. The graph stores an adjacency list and a connection map keyed by `frozenset` pairs for O(1) edge lookup regardless of direction.

### Pathfinding — Dijkstra's Algorithm

Each drone independently computes its shortest path using **Dijkstra's algorithm** (`pathfinding.py`). Edge weight is determined by the destination zone type:

| Zone type | Cost |
|-----------|------|
| `normal` / `priority` | 1 turn |
| `restricted` | 2 turns |
| `blocked` | impassable (skipped) |

Dijkstra was chosen over BFS because edge weights are non-uniform (restricted zones cost 2). It guarantees the optimal path per drone, which serves as the baseline for the simulation.

### Simulation — Turn-Based Conflict Resolution

The simulation (`simulation.py`) runs in discrete turns. Each turn, every drone attempts to advance one step along its precomputed path. Moves are validated against two capacity constraints before being accepted:

1. **Zone capacity** (`max_drones`): counts drones already present plus pending arrivals this turn.
2. **Connection capacity** (`max_link_capacity`): counts how many drones have already used the same edge this turn.

Drones that cannot move simply wait and retry next turn. This greedy approach processes drones in order — earlier drones in the list get priority when contention arises.

**Restricted zones** require a two-turn crossing: on the first turn the drone enters transit (move logged as `D<id>-<zone>`), and on the second turn it completes arrival. This models real-world restricted airspace with reduced transit speed.

### Data Flow

```
parsing → graph → pathfinding → simulation → output
```

Each layer is independent and depends only on the one before it, making individual components easy to test and replace.

---

## Visual Representation

Zones can be assigned a `color` attribute in the map file. During output, each drone move is printed with the corresponding ANSI terminal color of its destination zone, making it easy to visually distinguish zone types, bottlenecks, and drone progress at a glance.

Supported colors: `red`, `green`, `blue`, `yellow`, `gray`, `orange`.

**Example output:**

```
Turn 1: D1-B D2-B
Turn 2: D1-B D2-B   ← restricted zone: drone spends an extra turn in transit
Turn 3: D1-C D2-C

Done in 3 turns.
```

Each move is formatted as `D<id>-<destination_zone>`. The color of each token reflects the zone color defined in the map, giving an immediate visual understanding of which zones are critical paths, restricted areas, or dead ends.

---

## Map Format

```
nb_drones: 3

start_hub: A 0 0
hub:       B 1 0 [zone=restricted max_drones=2 color=red]
end_hub:   C 2 0

connection: A-B [max_link_capacity=2]
connection: B-C
```

| Directive | Description |
|-----------|-------------|
| `nb_drones` | Number of drones to simulate |
| `start_hub` | Unique departure zone |
| `end_hub` | Unique arrival zone |
| `hub` | Intermediate zone |
| `connection` | Undirected edge between two zones |

Optional metadata (bracket syntax): `zone=<type>`, `max_drones=N`, `max_link_capacity=N`, `color=<name>`.  
Comments start with `#`. Blank lines are ignored.

---

## Resources

### References

- Dijkstra. (https://fr.wikipedia.org/wiki/Algorithme_de_Dijkstra)

### AI Usage

A Iwas used during this project for the following tasks:

- **Linting fixes**: identifying and correcting flake8/mypy violations (whitespace, line length, type annotation issues).
- **Docstring generation**: writing Google-style docstrings for all classes and methods.
- **README drafting**: structuring and writing this document based on project requirements.
