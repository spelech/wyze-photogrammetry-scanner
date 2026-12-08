"""Dimension audit for the two real vendor STEP files."""
from pathlib import Path

from build123d import import_step

VENDOR = Path(__file__).resolve().parent.parent / "vendor"


def bbox(name: str):
    p = VENDOR / name
    shape = import_step(str(p))
    bb = shape.bounding_box()
    size = (bb.max.X - bb.min.X, bb.max.Y - bb.min.Y, bb.max.Z - bb.min.Z)
    print(f"\n{name}")
    print(f"  size mm: X={size[0]:.2f}  Y={size[1]:.2f}  Z={size[2]:.2f}")
    print(f"  min: ({bb.min.X:.2f}, {bb.min.Y:.2f}, {bb.min.Z:.2f})")
    print(f"  max: ({bb.max.X:.2f}, {bb.max.Y:.2f}, {bb.max.Z:.2f})")
    print(f"  solids: {len(shape.solids())}")
    return size


if __name__ == "__main__":
    bbox("mcmaster_6031K16_turntable.step")
    bbox("stepper_motor_nema17_l0040_single_shaft.step")
