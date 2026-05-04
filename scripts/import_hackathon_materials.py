import argparse
from pathlib import Path
import shutil


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Import official hackathon materials into the project data directory."
    )
    parser.add_argument(
        "--source",
        required=True,
        help="Path to the hackathon materials folder containing public_test_set.json.",
    )
    parser.add_argument(
        "--destination",
        default="data",
        help="Destination data directory inside the project.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source_path = Path(args.source)
    destination_path = Path(args.destination)
    destination_path.mkdir(parents=True, exist_ok=True)

    source_file = source_path / "public_test_set.json"
    if not source_file.exists():
        raise FileNotFoundError(
            f"Expected source file not found: {source_file}"
        )

    target_file = destination_path / "public_test_set.json"
    shutil.copy2(source_file, target_file)
    print(f"Imported public test set to {target_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
