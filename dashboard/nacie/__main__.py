"""Command-line entry point for the pin bundle model."""
import argparse
import csv
from contextlib import ExitStack
from pathlib import Path

from .model import simulate


def main():
    parser = argparse.ArgumentParser(prog="python -m nacie", description="Simulate a NACIE-UP pin outage.")
    parser.add_argument("--flow", type=float, default=2.56, help="Coolant flow in kg/s (default 2.56)")
    parser.add_argument("--duration", type=float, default=10, help="Run duration in seconds (default 10)")
    parser.add_argument("--off", type=int, nargs="+", default=[], metavar="ID", help="Unpowered pins, numbered 1 to 19")
    parser.add_argument("--csv", type=Path, help="Write the sample history to a new file")
    args = parser.parse_args()
    rows = simulate(flow=args.flow, duration=args.duration, off=args.off)
    try:
        row = next(rows)
        with ExitStack() as files:
            if args.csv:
                stream = files.enter_context(args.csv.open("x", newline="", encoding="utf-8"))
                writer = csv.DictWriter(stream, fieldnames=row.keys())
                writer.writeheader()
                writer.writerow(row)
            for row in rows:
                if args.csv:
                    writer.writerow(row)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"{row['time_s']:g} s | {args.flow:g} kg/s | {19-len(set(args.off))}/19 powered")
    for label in ("outlet_C", "powered_wall_C", "off_wall_C", "residual_J"):
        if row[label] is not None:
            print(f"{label} = {row[label]:.8g}")


if __name__ == "__main__":
    main()
