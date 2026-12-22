"""Review the Erenil atlas and the motion data that ship with it."""

# Human requester: wjdrb, 2026-12-15. Replacement grips had duplicate cuffs,
# cut finger pads and old prop pixels. The hovering blood, resting variants,
# merchant and active blade also regressed between otherwise valid exports.
# Run this beside the full raw seam check. It cannot judge an expression.

from itertools import groupby
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, binary_fill_holes, label


ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "docs/characters/erenil"
PAGE = ROOT / "Sts2WD/animations/erenil/combat/erenil_skeleton"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def regions():
    atlas = json.loads(PAGE.with_suffix(".spatlas").read_text(encoding="utf8"))
    lines = atlas["atlas_data"].splitlines()
    with Image.open(PAGE.with_suffix(".png")) as image:
        page = np.asarray(image.convert("RGBA"), dtype=int)
    for i, line in enumerate(lines):
        if line.startswith("bounds:"):
            name = lines[i - 1]
            x, y, w, h = map(int, line.partition(":")[2].split(","))
            check(lines[i + 1] == f"offsets: 0, 0, {w}, {h}" and lines[i + 2] == "rotate: 0",
                  f"{name}: expected an untrimmed, unrotated region")
            yield name, page[y:y+h, x:x+w]


def check_edges(name, mask):
    # Look for a single clipped line spanning several pads. Inspect horizontal,
    # vertical and diagonal runs on both sides of every exposed contour.
    for side in (mask, mask[::-1], mask.T, mask.T[::-1]):
        outside = side & ~np.pad(side[:-1], ((1, 0), (0, 0)))
        width = side.any(axis=0).sum()
        for slope in (-1, 0, 1):
            y, x = np.where(outside)
            edges = {}
            for i, j in zip(x, y):
                edges.setdefault(j - slope * i, []).append(i)
            for line in edges.values():
                longest = max(len(list(g)) for _, g in groupby(enumerate(sorted(line)), lambda v: v[1] - v[0]))
                check(longest * 3 < width, f"{name}: inspect a straight {longest}px edge at slope {slope}")


# Human requester: wjdrb, 2026-12-16. The Solstice sheet exposed loose
# fingertip pads, a fragile thumb bridge and gaps along the merchant cuffs.
# Require edge contact, including after stripping a thin outline from the
# closed grips. Open hands have individually tapered fingertips.
def check_connected(name, filled, *, curled=False):
    _, count = label(filled)
    check(count == 1, f"{name}: expected a single connected layer, found {count} components")
    if curled:
        core = binary_erosion(filled, iterations=4)
        _, count = label(core)
        check(count == 1, f"{name}: curled fingers separate behind the outline")


def check_hands(parts, skin):
    # An outline can be dark. A solid swatch inside a hand is a different
    # material. These palette checks apply to Erenil's bare hands only.
    poses = {name for slot in ("hand_r", "fingers_r", "hand_l") for name in skin[slot]}
    for name in sorted(poses):
        red, green, blue, alpha = np.moveaxis(parts[name], 2, 0)
        filled = alpha >= 128
        check(filled.any(), f"{name}: missing hand")
        check_connected(name, filled, curled=name in skin["fingers_r"])
        cuff = (red < 103) & (green < 87) & (blue < 87)
        check(not binary_erosion(filled & cuff, np.ones((5, 5))).any(), f"{name}: dark cuff on a hand")
        gold = (red > green) & (green - blue > 58) & (green - blue >= (red - green) * .94)
        check(not (gold & filled).any(), f"{name}: possible gold hilt in a skin layer")
        haze = (alpha > 8) & (alpha < 230)
        check(not binary_erosion(haze, np.ones((3, 3))).any(), f"{name}: broad alpha feather")
        check_edges(name, filled)
    cuffs = ("forearm_r", "forearm_l", "rim_l", "forearm_r_shop", "forearm_l_shop")
    for name in cuffs:
        red, green, blue, alpha = np.moveaxis(parts[name], 2, 0)
        filled = alpha >= 128
        check_connected(name, filled)
        check(np.array_equal(filled, binary_fill_holes(filled)), f"{name}: hole in the bracer")
        skin_tone = (red > 180) & (green > 115) & (blue > 90)
        tunic = (red > 110) & (red > green * 1.7)
        check(not ((skin_tone | tunic) & (alpha >= 128)).any(), f"{name}: check skin or sleeve residue")
        if name.endswith("_shop"):
            gray = (np.ptp(parts[name][:, :, :3], axis=2) < 10) & (green > 66)
            check(not (gray & (alpha >= 48)).any(), f"{name}: gray fringe on the merchant cuff")
    print(f"{len(poses)} bare hand layers and {len(cuffs)} bracer layers checked")


def check_stature(parts):
    # Human requester: wjdrb, 2026-12-16. Use the single boyBase1 painting
    # for all three costumes. Its untrimmed crown, chin and sole are at
    # y = 73, 320 and 1473. Allow three pixels for painted contour variation.
    reference = (320 - 73) / (1473 - 73)
    face = parts["face"][:, :, 3] >= 128
    head = np.ptp(np.where(face)[0]) + 1
    for name in ("base", "base_variation", "base_variation_2"):
        with Image.open(ART / f"{name}.png") as master:
            visible = np.asarray(master.getchannel("A")) >= 128
        height = np.ptp(np.where(visible)[0]) + 1
        heads = height / head
        print(f"{name}: {heads:.2f} heads")
        check(abs(head - height * reference) <= 3, f"{name}: compare crown, chin and soles with boyBase1")


def check_motion(data, parts):
    animations = data["animations"]
    bones = {item["name"]: item for item in data["bones"]}
    order = [slot["name"] for slot in data["slots"]]
    check(order.index("face") < order.index("iris") < order.index("eyes"), "blink must cover both irises")
    check(order.index("blood") < order.index("weapon"), "the passing blade must occlude the sphere")
    check(bones["orb"]["parent"] == "palm" and bones["palm"]["parent"] == "hand_l",
          "the hovering sphere needs the open hand as its reference")
    idle = animations["idle_loop"]["bones"]
    for variant in ("watch_loop", "dawn_loop"):
        pose = animations[variant]["bones"]
        for joint in ("chest", "upper_arm_r", "forearm_r", "carry"):
            check(pose.get(joint) == idle.get(joint), f"{variant}: {joint} has left the relaxed silhouette")
        rest = idle["hand_r"]["rotate"]
        wrist = pose["hand_r"]["rotate"]
        for base, key in zip(rest, wrist, strict=True):
            check(key.get("time") == base.get("time") and
                  abs(key.get("value", 0) - base.get("value", 0)) <= 5, f"{variant}: wrist drift")

    # A small follow-through can move the centre by a fraction of the sphere.
    # Only deliberate transfers, spell gestures and the fall release that anchor.
    limit = min(parts["blood"].shape[:2]) / 4
    for clip, action in animations.items():
        tracks = action.get("bones", {})
        if clip not in ("cast", "focus", "guard", "invoke", "consecrate", "eclipse", "die"):
            for name in ("palm", "orb", "meniscus"):
                for key in tracks.get(name, {}).get("translate", []):
                    values = [key.get("x", 0), key.get("y", 0)]
                    if isinstance(key.get("curve"), list):
                        values.extend(key["curve"][1::2])
                    check(max(map(abs, values)) <= limit, f"{clip}: {name} leaves the palm at {key.get('time', 0)}")
        if clip != "solar_wedge":
            for name in ("carry", "grip", "sun_axis", "sunlight"):
                check(not any(k.startswith("scale") for k in tracks.get(name, {})),
                      f"{clip}: {name} rescales a held blade")

    transition = animations["solar_wedge"]
    axis = transition["bones"]["sun_axis"]["scale"]
    check(axis[-1].get("x", 1) == 1, "incomplete powered length")
    slots = transition["slots"]
    check(slots["iris"]["attachment"][-1]["name"] == "eyes_gold" and
          slots["iris"]["attachment"][-1]["time"] == slots["sunlight"]["attachment"][-1]["time"],
          "powered irises must follow the light blade")
    shop = animations["relaxed_loop"]["slots"]
    for slot in ("weapon", "fingers_r", "blood", "iris"):
        check(shop[slot]["attachment"] == [{}], f"merchant still holds {slot}")
    for side in "lr":
        for limb in ("upper_arm", "forearm", "hand"):
            slot = f"{limb}_{side}"
            check(shop[slot]["attachment"] == [{"name": slot + "_shop"}], f"merchant reuses combat {slot}")
    check({k["name"] for k in shop["eyes"]["attachment"]} == {"eyes_shop", "eyes_closed"},
          "merchant needs dark eyes with a blink")
    print("Resting variants, floating object, blade, eyes and merchant tracks checked")


if __name__ == "__main__":
    skeleton = json.loads(PAGE.with_suffix(".spjson").read_text(encoding="utf8"))
    pieces = dict(regions())
    check_hands(pieces, skeleton["skins"][0]["attachments"])
    check_stature(pieces)
    check_motion(skeleton, pieces)
