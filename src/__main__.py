import sys
from src.parsing import parse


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
    parse(lines)


if __name__ == "__main__":
    main()
