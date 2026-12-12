#!/usr/bin/env python3
"""Prepare verbatim official NyxID SVG lockups and pixel-verified clean crops for M03.

Fetches or copies official brand SVGs untouched and prepares the staging stills
used by the M03 scene.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
BRAND_URL = "https://raw.githubusercontent.com/ChronoAIProject/NyxID/main/frontend/public/"
BRAND_TIMEOUT = 20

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


VERBATIM_STILLS = ("before.png", "after.png")
STAGING_PNGS = tuple(sorted({name for name, _ in CROP_SPECS.values()} | set(VERBATIM_STILLS)))


def read_brand(name: str, source: Path | None) -> bytes:
    path = (source if source is not None else HERE / "brand") / name
    if source is not None or path.is_file():
        data = path.read_bytes()
    else:
        with urlopen(BRAND_URL + name, timeout=BRAND_TIMEOUT) as response:
            data = response.read()
    try:
        valid = ElementTree.fromstring(data).tag == "{http://www.w3.org/2000/svg}svg"
    except ElementTree.ParseError:
        valid = False
    if not valid:
        raise ValueError(f"{name}: expected a non-empty SVG document")
    return data


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--brand-src", type=Path, help="Use a local directory of official SVGs")
    ap.add_argument("--stills-dirs", type=Path, nargs="+", default=[])
    ap.add_argument("--brand-only", action="store_true")
    ap.add_argument("--assets-root", type=Path, required=True)
    args = ap.parse_args(argv)

    if not args.brand_only:
        sources = {
            name: next((folder / name for folder in args.stills_dirs if (folder / name).is_file()), None)
            for name in STAGING_PNGS
        }
        missing = [name for name, path in sources.items() if path is None]
        if missing:
            ap.error("Supply the missing staging PNGs via --stills-dirs or use --brand-only. Missing: "
                     + ", ".join(missing))

    brand = {name: read_brand(name, args.brand_src) for name in OFFICIAL_SVGS}

    brand_dst = args.assets_root / "brand"
    brand_dst.mkdir(parents=True, exist_ok=True)
    print("=== Official NyxID SVGs (verbatim copy) ===")
    for name, data in brand.items():
        (brand_dst / name).write_bytes(data)
        print(f"  {name:32s} sha256={hashlib.sha256(data).hexdigest()}")
    if args.brand_only:
        return 0

    from PIL import Image

    clean_dst = args.assets_root / "stills_clean"
    clean_dst.mkdir(parents=True, exist_ok=True)
    raw_dst = args.assets_root / "stills"
    raw_dst.mkdir(parents=True, exist_ok=True)
    for name in VERBATIM_STILLS:
        destination = raw_dst / name
        if sources[name].resolve() != destination.resolve():
            shutil.copyfile(sources[name], destination)

    print("\n=== Clean M03 UI Crops ===")
    for out_name, (src_name, box) in CROP_SPECS.items():
        src = sources[src_name]
        with Image.open(src) as im:
            if box[2] > im.width or box[3] > im.height:
                raise ValueError(f"{src}: {im.size} is too small for the {out_name} crop {box}")
            cropped = im.convert("RGB").crop(box)
            out_path = clean_dst / out_name
            cropped.save(out_path, optimize=True)
            w, h = cropped.size
            print(f"  {out_name:30s} <- {src_name:22s} {box} => {w}x{h} (ratio={w/h:.4f})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
