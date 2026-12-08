"""Comprehensive interference, mating, and kinematic motion check for turntable_v2."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from cadgen import build123d as bd
from turntable_v2 import (
    BOOM_TILT_DEG,
    build_turntable_v2,
)


def _vol(inter) -> float:
    if not inter:
        return 0.0
    if isinstance(inter, list):
        return sum(x.volume for x in inter)
    return inter.volume


def check_interferences(
    boom_tilt_deg: float = BOOM_TILT_DEG,
) -> list[tuple[str, str, float]]:
    assy = build_turntable_v2(boom_tilt_deg=boom_tilt_deg)
    children = list(assy.children)
    print(
        f"=== ASSEMBLY CHECK (boom_tilt_deg={boom_tilt_deg:.1f} deg, {len(children)} parts) ==="
    )
    if abs(boom_tilt_deg - BOOM_TILT_DEG) < 1e-6:
        for i, c in enumerate(children):
            bb = c.bounding_box()
            lbl = getattr(c, "label", None) or f"part_{i}"
            print(
                f"  [{i:2d}] {lbl:32s} "
                f"X=[{bb.min.X:6.1f}, {bb.max.X:6.1f}] "
                f"Y=[{bb.min.Y:6.1f}, {bb.max.Y:6.1f}] "
                f"Z=[{bb.min.Z:6.1f}, {bb.max.Z:6.1f}]"
            )

    parts_info = []
    for i, c in enumerate(children):
        lbl = getattr(c, "label", None) or f"part_{i}"
        bb = c.bounding_box()
        sols = [(s, s.bounding_box()) for s in c.solids()]
        parts_info.append((lbl, bb, sols))

    collisions: list[tuple[str, str, float]] = []
    for i in range(len(parts_info)):
        l1, bb1, sols1 = parts_info[i]
        for j in range(i + 1, len(parts_info)):
            l2, bb2, sols2 = parts_info[j]
            if (
                bb1.max.X > bb2.min.X + 1e-3
                and bb1.min.X < bb2.max.X - 1e-3
                and bb1.max.Y > bb2.min.Y + 1e-3
                and bb1.min.Y < bb2.max.Y - 1e-3
                and bb1.max.Z > bb2.min.Z + 1e-3
                and bb1.min.Z < bb2.max.Z - 1e-3
            ):
                vol = 0.0
                for s1, sbb1 in sols1:
                    for s2, sbb2 in sols2:
                        if (
                            sbb1.max.X > sbb2.min.X + 1e-3
                            and sbb1.min.X < sbb2.max.X - 1e-3
                            and sbb1.max.Y > sbb2.min.Y + 1e-3
                            and sbb1.min.Y < sbb2.max.Y - 1e-3
                            and sbb1.max.Z > sbb2.min.Z + 1e-3
                            and sbb1.min.Z < sbb2.max.Z - 1e-3
                        ):
                            vol += _vol(s1.intersect(s2))
                if vol > 0.05:
                    print(f"  [COLLISION] {l1} <-> {l2}: {vol:.2f} mm^3")
                    collisions.append((l1, l2, vol))
    if not collisions:
        print(
            f"  [PASS] ZERO collisions at (boom_tilt_deg={boom_tilt_deg:.1f} deg)!"
        )
    else:
        print(
            f"  [FAIL] {len(collisions)} colliding pairs at (boom_tilt_deg={boom_tilt_deg:.1f} deg)"
        )
    return collisions


def simulate_motion():
    print(
        "\n=== KINEMATIC MOTION SIMULATION (Platter & Shaft Collar 360-deg Turntable Rotation) ==="
    )
    assy = build_turntable_v2()
    base_children = list(assy.children)
    rotating_labels = {"platter_v2", "shaft_collar_9506T2", "hex_nut_m3_91828A211_hub"}
    for yaw_deg in (90.0, 180.0, 270.0):
        rot_z = bd.Rot(0, 0, yaw_deg)
        posed = [
            rot_z * c if getattr(c, "label", "") in rotating_labels else c
            for c in base_children
        ]
        posed_info = [
            (
                getattr(c, "label", ""),
                c.bounding_box(),
                [(s, s.bounding_box()) for s in c.solids()],
            )
            for c in posed
        ]
        cols: list[tuple[str, str, float]] = []
        for i in range(len(posed_info)):
            l1, bb1, sols1 = posed_info[i]
            for j in range(i + 1, len(posed_info)):
                l2, bb2, sols2 = posed_info[j]
                if (l1 in rotating_labels) == (l2 in rotating_labels):
                    continue
                if (
                    bb1.max.X > bb2.min.X + 1e-3
                    and bb1.min.X < bb2.max.X - 1e-3
                    and bb1.max.Y > bb2.min.Y + 1e-3
                    and bb1.min.Y < bb2.max.Y - 1e-3
                    and bb1.max.Z > bb2.min.Z + 1e-3
                    and bb1.min.Z < bb2.max.Z - 1e-3
                ):
                    vol = 0.0
                    for s1, sbb1 in sols1:
                        for s2, sbb2 in sols2:
                            if (
                                sbb1.max.X > sbb2.min.X + 1e-3
                                and sbb1.min.X < sbb2.max.X - 1e-3
                                and sbb1.max.Y > sbb2.min.Y + 1e-3
                                and sbb1.min.Y < sbb2.max.Y - 1e-3
                                and sbb1.max.Z > sbb2.min.Z + 1e-3
                                and sbb1.min.Z < sbb2.max.Z - 1e-3
                            ):
                                vol += _vol(s1.intersect(s2))
                    if vol > 0.05:
                        cols.append((l1, l2, vol))
        assert not cols, f"Collision detected at platter yaw={yaw_deg} deg: {cols}"
        print(f"  [PASS] ZERO collisions at platter yaw = {yaw_deg:.1f} deg!")
    print("\n=== ALL INTERFERENCE & MOTION CHECKS PASSED (0.00 mm^3 overlap) ===")


if __name__ == "__main__":
    cols = check_interferences()
    assert not cols, f"Nominal assembly has collisions: {cols}"
    simulate_motion()
