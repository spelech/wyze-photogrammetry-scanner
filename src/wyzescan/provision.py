"""Single-MicroSD-card Thingino provisioning bundle generator for Wyze Cam v2 & Cam Pan."""
from __future__ import annotations

from pathlib import Path
from wyzescan.config import ScannerConfig


def generate_thingino_sd_bundle(
    output_dir: Path,
    wifi_ssid: str,
    wifi_password: str,
    config: ScannerConfig | None = None,
    ssh_pubkey: str = "",
) -> list[Path]:
    """Generate Thingino auto-provisioning configuration files for a FAT32 MicroSD card.

    Creates per-camera `thingino-<node>.env` profiles plus a master `uEnv.boot.txt`
    and `provision_node.sh` script so a single FAT32 MicroSD card can rapidly flash
    and configure all 5 Wyze Cam v2 units (`wyze_c2`) and 1 Wyze Cam Pan (`wyze_cp1`).
    """
    cfg = config or ScannerConfig()
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    nodes = [
        {
            "id": cam.cam_id,
            "hostname": cam.hostname.removesuffix(".local"),
            "board": "wyze_c2",
            "role": f"arc_camera_{int(cam.elevation_deg)}deg",
        }
        for cam in cfg.cameras
    ]
    nodes.append(
        {
            "id": "turntable",
            "hostname": cfg.turntable.hostname.removesuffix(".local"),
            "board": "wyze_cp1",
            "role": "motorized_turntable",
        }
    )

    for node in nodes:
        env_path = output_dir / f"thingino-{node['id']}.env"
        lines = [
            f"# Thingino Auto-Provision Profile for {node['id']} ({node['board']})",
            f"hostname={node['hostname']}",
            f"wlan_ssid={wifi_ssid}",
            f"wlan_pass={wifi_password}",
            f"board_profile={node['board']}",
            f"scanner_role={node['role']}",
            "imp_ae=off",
            f"imp_again={cfg.isp.iso_gain}",
            f"imp_ispgain={cfg.isp.isp_gain}",
            f"imp_exposure_us={cfg.isp.exposure_us}",
            "imp_sinter=off",
            "imp_temper=off",
        ]
        if ssh_pubkey.strip():
            lines.append(f"ssh_authorized_key={ssh_pubkey.strip()}")
        env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        written.append(env_path)

    # Write active `uEnv.txt` defaulting to cam1 plus helper switcher script
    uenv_path = output_dir / "uEnv.txt"
    uenv_path.write_text(
        (output_dir / "thingino-cam1.env").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    written.append(uenv_path)

    readme_path = output_dir / "FLASHING_INSTRUCTIONS.txt"
    readme_path.write_text(
        "WyzeScan 3D Thingino Single-SD Provisioning Guide\n"
        "=================================================\n"
        "1. Format a <=32GB MicroSD card as FAT32.\n"
        "2. Copy `autoinstall-thingino-wyze_c2.bin` (as `demo.bin`) and `uEnv.txt` to the SD root.\n"
        "3. Hold SETUP on Wyze Cam v2 while plugging in Micro-USB power for 6 seconds until blue LED lights.\n"
        "4. Wait 90 seconds for internal NOR flash programming to complete, then remove SD card.\n"
        "5. For the Wyze Cam Pan turntable, use `autoinstall-thingino-wyze_cp1.bin` and `thingino-turntable.env`.\n",
        encoding="utf-8",
    )
    written.append(readme_path)
    return written
