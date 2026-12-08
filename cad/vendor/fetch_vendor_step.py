#!/usr/bin/env python3
"""Phase 1 vendor CAD acquisition for WyzeScan (step.parts).

Downloads manufacturer/standard STEP models for the purchased components in
``docs/full-assembly-bom-plan.md`` (Tier B/C) into this directory, verifying
each file against the catalogue SHA-256 and recording provenance alongside it.

This substitutes the *standard* equivalents for the exact McMaster catalogue
numbers, because the MCP browser route (playwright-invisible) was unusable at
acquisition time. Files are named ``<step_parts_id>.step`` and are never hand
edited; ``vendor_manifest.yaml`` remains the human-readable index.

Usage::

    python cad/vendor/fetch_vendor_step.py            # download missing files
    python cad/vendor/fetch_vendor_step.py --overwrite
"""
from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

ORIGIN = "https://api.step.parts"
UA = "step-parts-skill/1.0"
HERE = Path(__file__).resolve().parent

# (local key, step.parts id, category, McMaster-equivalent note)
PARTS: list[tuple[str, str, str, str]] = [
    # --- Motion / power transmission ---
    ("stepper_motor", "stepper_motor_nema17_l0040_single_shaft", "Tier B", "McMaster 6627T99-class NEMA 17 (40 mm body, 5 mm shaft, 31 mm bolt circle)"),
    ("nema17_l_bracket", "nema17_l_bracket", "Tier B", "NEMA 17 L-bracket (stepper_bracket.py reference)"),
    ("nema17_face_mount", "nema17_face_mount_plate", "Tier B", "NEMA 17 face-mount plate"),
    ("turntable_bearing", "bearing_608zz", "Tier B", "STAND-IN for McMaster 6031K16 (4in OD sleeve); 608ZZ is only a reference until the exact bearing is sourced"),
    ("gt2_pulley", "gt2_pulley_20t_bore5_w9", "Tier B", "20T GT2 pulley, 5 mm bore, 9 mm belt"),
    ("gt2_idler", "gt2_smooth_idler_bore5_w6", "Tier B", "Smooth GT2 idler, 5 mm bore"),
    ("gt2_belt", "gt2_belt_reference_straight_l0300", "Tier D", "GT2 belt reference length"),
    # --- Chassis / extrusion ---
    ("extrusion_2020_profile", "profile_2020_b_slot6_a", "Tier B", "McMaster 47065T-class 2020 T-slot extrusion (B-type, slot 6)"),
    ("extrusion_2020_l200", "profile_2020_b_slot6_a_l200", "Tier B", "2020 extrusion, 200 mm"),
    ("extrusion_2020_l300", "profile_2020_b_slot6_a_l300", "Tier B", "2020 extrusion, 300 mm"),
    ("tnut_m5_slot6", "extrusion_slot6_drop_in_tnut_m5_simple", "Tier B", "M5 drop-in T-nut, slot 6"),
    ("tnut_m3_slot6", "extrusion_slot6_drop_in_tnut_m3_simple", "Tier B", "M3 drop-in T-nut, slot 6"),
    # --- Fasteners ---
    ("shcs_m3x8", "iso4762_socket_head_cap_screw_m3x8", "Tier B", "M3 x 8 SHCS"),
    ("shcs_m3x10", "iso4762_socket_head_cap_screw_m3x10", "Tier B", "M3 x 10 SHCS"),
    ("shcs_m3x12", "iso4762_socket_head_cap_screw_m3x12", "Tier B", "M3 x 12 SHCS"),
    ("shcs_m3x16", "iso4762_socket_head_cap_screw_m3x16", "Tier B", "M3 x 16 SHCS"),
    ("shcs_m3x20", "iso4762_socket_head_cap_screw_m3x20", "Tier B", "M3 x 20 SHCS"),
    ("shcs_m3x25", "iso4762_socket_head_cap_screw_m3x25", "Tier B", "M3 x 25 SHCS"),
    ("shcs_m5x12", "iso4762_socket_head_cap_screw_m5x12", "Tier B", "M5 x 12 SHCS"),
    ("heatset_m3_short", "heat_set_insert_m3_short_generic_simple", "Tier B", "M3 heat-set insert, short"),
    ("heatset_m3_long", "heat_set_insert_m3_long_generic_simple", "Tier B", "M3 heat-set insert, long"),
    ("washer_m3", "din125_flat_washer_m3", "Tier B", "M3 flat washer, DIN 125"),
    # --- Electronics (Tier C) ---
    ("raspberry_pi_pico_w", "raspberry_pi_pico_w", "Tier C", "Raspberry Pi Pico W"),
    ("esp32_wroom_32", "esp32_wroom_32", "Tier C", "ESP32-WROOM-32 module (NOTE: module, not the WROOM DevKit board footprint)"),
]


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def get_record(part_id: str) -> dict:
    return json.loads(fetch(f"{ORIGIN}/v1/parts/{part_id}"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    index: list[dict] = []
    errors: list[dict] = []
    for key, part_id, tier, note in PARTS:
        dest = HERE / f"{part_id}.step"
        try:
            rec = get_record(part_id)
            step_url = rec["stepUrl"]
            if dest.exists() and not args.overwrite:
                data = dest.read_bytes()
                status = "existing"
            else:
                data = fetch(step_url)
                dest.write_bytes(data)
                status = "downloaded"
            sha = hashlib.sha256(data).hexdigest()
            expected = rec.get("sha256")
            verified = (expected is None) or (expected == sha)
            if not verified:
                errors.append({"id": part_id, "error": "sha256 mismatch", "expected": expected, "actual": sha})
                continue
            index.append({
                "key": key,
                "id": part_id,
                "name": rec.get("name"),
                "tier": tier,
                "note": note,
                "file": dest.name,
                "bytes": len(data),
                "sha256": sha,
                "stepUrl": step_url,
                "pageUrl": rec.get("pageUrl"),
                "checksumVerified": expected is not None,
                "status": status,
            })
            print(f"{status:10} {dest.name:52} {len(data):>8} B  sha_ok={expected is not None}")
        except Exception as e:  # noqa: BLE001
            errors.append({"id": part_id, "error": str(e)})
            print(f"FAILED     {part_id:52} {e}")

    (HERE / "vendor_sources.json").write_text(
        json.dumps({"origin": ORIGIN, "parts": index, "errors": errors}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"\n{len(index)} ok, {len(errors)} failed -> vendor_sources.json")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
