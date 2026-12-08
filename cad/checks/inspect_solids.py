"""Print per-solid bounding boxes for the motor and bearing to locate mounting faces."""
from pathlib import Path

from build123d import import_step

VENDOR = Path(__file__).resolve().parent.parent / "vendor"


def inspect(name: str):
    shape = import_step(str(VENDOR / name))
    print(f"\n=== {name} ===")
    for i, solid in enumerate(shape.solids()):
        bb = solid.bounding_box()
        print(
            f"  solid {i:2d}: size=({bb.size.X:6.2f},{bb.size.Y:6.2f},{bb.size.Z:6.2f})"
            f"  min=({bb.min.X:6.2f},{bb.min.Y:6.2f},{bb.min.Z:6.2f})"
            f"  max=({bb.max.X:6.2f},{bb.max.Y:6.2f},{bb.max.Z:6.2f})"
        )


if __name__ == "__main__":
    inspect("mcmaster_6627T91_nema17.step")
    inspect("mcmaster_6031K16_turntable.step")
