"""Audit bounding boxes and solid counts for all real McMaster STEP files."""
from pathlib import Path

from build123d import import_step

VENDOR = Path(__file__).resolve().parent.parent / "vendor"
FILES = [
    "mcmaster_6031K16_turntable.step",
    "mcmaster_6627T91_nema17.step",
    "mcmaster_5537T012_rail_20mm_1p5ft.step",
    "mcmaster_5537T228_rail_20mm_1ft.step",
    "mcmaster_5537T498_gusset_bracket.step",
    "mcmaster_3136N53_rotation_pivot.step",
    "mcmaster_5537T14_end_cap.step",
]


def audit(name: str) -> None:
    shape = import_step(str(VENDOR / name))
    bb = shape.bounding_box()
    print(f"\n{name}")
    print(f"  bbox min ({bb.min.X:.2f}, {bb.min.Y:.2f}, {bb.min.Z:.2f})")
    print(f"  bbox max ({bb.max.X:.2f}, {bb.max.Y:.2f}, {bb.max.Z:.2f})")
    print(
        f"  size     ({bb.size.X:.2f}, {bb.size.Y:.2f}, {bb.size.Z:.2f})"
    )
    print(f"  solids: {len(shape.solids())}")


if __name__ == "__main__":
    for f in FILES:
        audit(f)
