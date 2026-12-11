#!/usr/bin/env python3
"""Prepare verbatim official NyxID SVG lockups and pixel-verified clean crops for M03.

Copies official brand SVGs untouched from the NyxID frontend public directory and
re-crops existing M03 stills along exact panel/modal/column boundaries so no frame
ever clips text, cuts a card mid-way, or leaks a neighbouring column or grey backdrop.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
from pathlib import Path

from PIL import Image

OFFICIAL_SVGS = (
    "nyxid-coloured-logo.svg",
    "nyxid-coloured-logo-dark.svg",
    "nyxid-logo-white.svg",
    "nyxid-coloured-icon.svg",
    "nyxid-icon-white.svg",
    "nyxid-icon-black.svg",
)

# Exact (x0, y0, x1, y1) crop boxes measured directly from pixel boundaries
CROP_SPECS: dict[str, tuple[str, tuple[int, int, int, int]]] = {
    # Shot 03: full top window above bottom-left account chip (trimmed inside top-right chrome)
    "team_full_clean.png": ("team.png", (0, 16, 1664, 680)),
    # Shot 04: desktop chat column only (starts strictly right of x=676 column divider)
    "team_chat_clean.png": ("team.png", (678, 18, 1664, 656)),
    # Shot 04: phone chat from NyxBot header through all 3 complete bullets + reaction icons
    "phone_clean.png": ("phone.png", (0, 44, 488, 804)),
    # Shot 04: Channels settings trimmed inside outer rounded modal shadow
    "settings_channels_clean.png": ("settings-channels.png", (6, 6, 834, 844)),
    # Shot 05: full Add Service catalog dialog (all 3 rows including Notion & Todoist)
    "catalog_clean.png": ("catalog.png", (6, 6, 539, 652)),
    # Shot 05: full Notion routing sheet trimmed inside outer rounded modal shadow
    "connect_clean.png": ("connect.png", (6, 6, 539, 397)),
    # Shot 06: Research specialist Profile section cleanly from Profile heading through full card border
    "overview_drawer_clean.png": ("overview.png", (1090, 424, 1679, 912)),
    # Shot 06: Research specialist Services grants section cleanly from Services heading through Telegram Bot API row
    "access_grants_clean.png": ("grants.png", (1090, 484, 1679, 845)),
    # Shot 07: Remember chat column only (starts strictly right of x=676 divider)
    "remember_chat_clean.png": ("remember.png", (678, 18, 1664, 466)),
    # Shot 07: Complete Memory drawer from header cleanly below full saved note card
    "memory_drawer_clean.png": ("memory.png", (1090, 20, 1679, 710)),
    # Shot 08: Complete Morning Desk crew sidebar + group chat (starts strictly right of x=300 nav)
    "crew_clean.png": ("crew.png", (302, 18, 1692, 986)),
    # Shot 09: Complete Billing & Usage modal from left edge through This period's bill
    "balance_clean.png": ("balance.png", (218, 83, 1481, 916)),
    # Shot 09: Metered usage rows cleanly above bottom backdrop
    "metric_clean.png": ("metric.png", (0, 0, 1185, 492)),
    # Shot 10: Automations main pane (starts strictly right of x=300 nav)
    "schedule_clean.png": ("schedule.png", (308, 20, 1690, 756)),
    # Shot 10: Full automation run history drawer including bottom buttons
    "history_clean.png": ("history.png", (4, 4, 416, 692)),
    # Shot 10: Complete Morning research brief chat column (starts strictly right of x=676 divider)
    "brief_clean.png": ("brief.png", (678, 18, 1664, 610)),
    # Shot 11: Add a machine setup dialog with balanced margins, ending cleanly below Agent separation
    "machine_setup_clean.png": ("machine-setup.png", (302, 16, 1246, 944)),
    # Shot 13: Revoke API Key modal trimmed inside outer rounded modal shadow
    "revoke_clean.png": ("revoke.png", (6, 6, 539, 197)),
}


def resolve_source(name: str, search_dirs: list[Path]) -> Path:
    for d in search_dirs:
        p = d / name
        if p.is_file():
            return p
    raise FileNotFoundError(f"Source still {name!r} not found in {[str(d) for d in search_dirs]}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--brand-src", type=Path, required=True)
    ap.add_argument("--stills-dirs", type=Path, nargs="+", required=True)
    ap.add_argument("--assets-root", type=Path, required=True)
    args = ap.parse_args()

    brand_dst = args.assets_root / "brand"
    clean_dst = args.assets_root / "stills_clean"
    brand_dst.mkdir(parents=True, exist_ok=True)
    clean_dst.mkdir(parents=True, exist_ok=True)

    print("=== Official NyxID SVGs (verbatim copy) ===")
    for name in OFFICIAL_SVGS:
        src = args.brand_src / name
        dst = brand_dst / name
        shutil.copyfile(src, dst)
        h_src = hashlib.sha256(src.read_bytes()).hexdigest()[:16]
        h_dst = hashlib.sha256(dst.read_bytes()).hexdigest()[:16]
        if h_src != h_dst:
            raise RuntimeError(f"Checksum mismatch copying {name}")
        print(f"  {name:32s} sha256={h_dst}")

    print("\n=== Clean M03 UI Crops ===")
    for out_name, (src_name, box) in CROP_SPECS.items():
        src = resolve_source(src_name, args.stills_dirs)
        with Image.open(src) as im:
            cropped = im.convert("RGB").crop(box)
            out_path = clean_dst / out_name
            cropped.save(out_path, optimize=True)
            w, h = cropped.size
            print(f"  {out_name:30s} <- {src_name:22s} {box} => {w}x{h} (ratio={w/h:.4f})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
