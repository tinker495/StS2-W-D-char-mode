"""Restore the editable rig-c inputs from the shipped, untrimmed Erenil atlas pages."""

import argparse
import json
from pathlib import Path

from PIL import Image

import motion
import selection


SOURCE = Path(__file__).resolve().parents[4] / "Sts2WD/animations/erenil"
PACKAGES = {
    "combat": ("erenil_skeleton", motion.make),
    "select": ("erenil_select_atlas", selection.make),
}


def unpack(scene, package):
    stem, author = PACKAGES[scene]
    atlas = SOURCE / scene / (stem + ".spatlas")
    lines = json.loads(atlas.read_text(encoding="utf-8"))["atlas_data"].splitlines()
    parts = package / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    with Image.open(atlas.with_suffix(".png")) as page:
        for i, line in enumerate(lines):
            if not line.startswith("bounds:"):
                continue
            name = lines[i - 1]
            x, y, w, h = map(int, line.split(":")[1].split(","))
            # These pages have no region rotation or trimming. Skin weights and pivots
            # refer to the full local rectangles, including every transparent gutter.
            if (not name.isidentifier() or lines[i + 1] != f"offsets: 0, 0, {w}, {h}"
                    or lines[i + 2] != "rotate: 0"):
                raise ValueError(f"Unsupported atlas region {name!r} in {atlas}")
            page.crop((x, y, x + w, y + h)).save(parts / (name + ".png"))
    author(package)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", choices=PACKAGES)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    unpack(args.scene, args.package)
