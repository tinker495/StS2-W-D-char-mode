"""Erenil's character-select loop, registered to the 1920 by 1080 illustration."""

import json
from pathlib import Path
import sys

from keyframes import accent, clip, effect, outfit
from rig import HERE, animation, blend, bone_entries, channel, skin_grid, write_spec


DURATION = 7.2
PIVOTS = {
    "root": (None, 960, 1080),
    "upper": ("root", 875, 294),
    "upper_tip": ("upper", 650, 316),
    "lower": ("root", 907, 450),
    "lower_tip": ("lower", 624, 561),
    "mass": ("root", 1632, 303),
    "lobe": ("root", 1638, 384),
    "strand": ("root", 1640, 488),
    "bevel": ("root", 1178, 616),
    "pendant": ("root", 1230, 610),
    "corona": ("root", 1153, 38),
    "rim": ("root", 1531, 159),
}
FALLS = {
    "palm_first": (1640, 606, .91, .46),
    "palm_second": (1640, 606, 2.24, .62),
    "palm_third": (1640, 606, 4.56, .42),
    "palm_fourth": (1640, 606, 5.98, .59),
}
for name, (x, y, *_) in FALLS.items():
    PIVOTS[name] = ("root", x, y)


def influences(name, x, y):
    # Pin all four edges to the painting. The crop ends above the blade, so the
    # hanging drop can stretch and spring back without bending its straight edge.
    if name == "current" and y >= 476:
        free = (blend(x, 1607, 1634) * (1 - blend(x, 1646, 1673))
                * blend(y, 486, 561) * (1 - blend(y, 613, 622)))
        return {"root": 1 - free, "strand": free}
    if name == "current":
        # A shallow ripple deforms the underside. Pin the corona, fingertips
        # and the narrow neck where the liquid disappears behind the hand.
        free = (blend(x, 1504, 1544) * (1 - blend(x, 1722, 1760))
                * blend(y, 174, 217) * (1 - blend(y, 365, 408)))
        lobe = blend(y, 319, 387)
        return {"root": 1 - free, "mass": free * (1 - lobe), "lobe": free * lobe}
    # The corona crosses the upper locks. Keep its silhouette registered.
    free = (blend(x, 434, 621) * (1 - blend(x, 928, 1154))
            * blend(y, 104, 234) * (1 - blend(y, 551, 683)))
    free *= 1 - blend(x, 826, 958) * (1 - blend(y, 290, 397))
    free *= 1 - blend(x, 885, 959) * blend(y, 519, 598)
    tip = 1 - blend(x, 598, 870)
    down = blend(y, 327, 476)
    return {
        "root": 1 - free,
        "upper": (1 - down) * free * (1 - tip), "upper_tip": (1 - down) * free * tip,
        "lower": down * free * (1 - tip), "lower_tip": down * free * tip,
    }


GRIDS = {
    "current": ((0, 23, 54, 87, 117, 143, 157, 183, 205, 235, 267, 286),
                (0, 58, 108, 146, 182, 216, 250, 283, 328, 383, 426, 447, 456, 464)),
    "tresses": ((0, 56, 116, 188, 242, 310, 411, 479, 526, 583, 634, 685, 720),
                (0, 85, 144, 215, 261, 299, 371, 430, 487, 532, 580)),
}


def selection_rig():
    rects = json.loads((HERE / "select_layout.json").read_text())
    skin, slots = {}, []
    for name, (x, y, w, h) in rects.items():
        texture = {"image": name + ".png"}
        if name in GRIDS:
            xs, ys = GRIDS[name]
            texture.update(skin_grid(name, rects[name], len(ys) - 1, len(xs) - 1,
                                     lambda r, c: (xs[c] / w, ys[r] / h), PIVOTS, influences))
        else:
            _, px, py = PIVOTS["root"]
            texture.update(x=x + w / 2 - px, y=py - y - h / 2)
        skin[name] = {name: texture}
        slots.append({"name": name, "bone": "root", "attachment": None if name == "blink" else name})
    for name in FALLS:
        slots.append({"name": name, "bone": name, "attachment": None})
        skin[name] = {"bead": {"image": "bead.png", "x": 0, "y": 0}}
    # The glass blade lies over the falling blood: solid along both edges, thin between them.
    slots.append(slots.pop(next(i for i, s in enumerate(slots) if s["name"] == "occlusion")))
    for key in ("bevel", "pendant", "corona", "rim"):
        slots.append({"name": key, "bone": key, "attachment": None,
                      "blend": "additive", "color": "fff0c8ff"})
        skin[key] = {"glint": {"image": "glint.png", "x": 0, "y": 0}}
    return {
        "spec": "rigc-rig/1", "name": "erenil_select", "images": "parts",
        "skeleton": {"x": -960, "y": 0, "width": 1920, "height": 1080},
        "bones": bone_entries(PIVOTS), "slots": slots, "skins": {"default": skin},
        "invariants": {"meshSlots": 2, "meshTriangles": 312},
    }


def selection_motion():
    tracks = [
        outfit("blink", [(0, None), (1.912, "blink"), (2.037, None),
                         (5.28, "blink"), (5.414, None), (DURATION, None)]),
    ]
    waves = {
        "upper": [(0, 0), (.9, 6), (2.23, -4), (3.15, 6), (4.82, -8), (6.2, 4), (7.2, 0)],
        "upper_tip": [(0, 0), (1.34, 10), (2.55, -5), (3.67, 12), (5.2, -10), (6.6, 5), (7.2, 0)],
        "lower": [(0, 0), (1.16, 4), (2.64, -6), (3.62, 5), (5.05, -7), (6.58, 4), (7.2, 0)],
        "lower_tip": [(0, 0), (1.6, 8), (2.91, -5), (4.05, 7), (5.53, -7), (6.9, 1), (7.2, 0)],
        "lobe": [(0, 0), (.88, 3), (1.76, -4), (2.17, 2), (2.82, 5),
                 (4.57, 2), (5.42, -4), (5.92, 2), (6.38, 6), (7.2, 0)],
    }
    for bone, pairs in waves.items():
        tracks.append(channel(bone, "translate", [(t, [0, y]) for t, y in pairs]))
    tracks += [
        channel("mass", "translate", [(0, [0, 0]), (.87, [3, 8]), (1.87, [-4, -5]),
                                       (2.62, [2, 10]), (3.61, [-4, 0]), (4.58, [3, 7]),
                                       (5.56, [-4, -6]), (6.41, [3, 9]), (7.2, [0, 0])]),
        channel("mass", "scale", [(0, [1, 1]), (1.06, [.964, 1.04]), (1.85, [1.057, .954]),
                                  (2.43, [.98, 1.02]), (3.56, [1.02, .98]), (4.64, [.964, 1.04]),
                                  (5.51, [1.05, .96]), (6.29, [.98, 1.02]), (7.2, [1, 1])]),
        channel("strand", "scale", [
            (t, [1 + y / 380, 1 - y / 453]) for t, y in (
                (0, 0), (.55, 8), (.91, -19), (1.15, 13), (1.73, -5), (2.24, -25), (2.46, 22),
                (2.95, 7), (3.89, -5), (4.56, -19), (4.79, 15), (5.68, -12), (5.98, -25),
                (6.19, 20), (6.61, 9), (7.2, 0))
        ]),
        channel("strand", "rotate", [(0, 0), (.95, 1.1), (2.24, 0), (3.21, -1.2),
                                     (4.56, .83), (5.98, 0), (6.47, -.89), (7.2, 0)]),
    ]
    for name, (_, _, t, r) in FALLS.items():
        tracks += effect(name, "bead", [
            (t - .05, 0, 7, .18, .21), (t, 0, 0, .87 * r, 1.19 * r),
            (t + .118, 0, -13, r, r), (t + .264, -1, -54, .83 * r, 1.29 * r),
            (t + .42, -2, -137, .74 * r, 1.56 * r), (t + .53, -3, -218, .13 * r, .25 * r),
        ], ease=None, opacity=[(t, 1), (t + .22, .95), (t + .53, 0)])
    tracks += accent("bevel", 2.98, 3.32, 3.9, (0, 0), (588, -15), (1.18, .81), 1, .98)
    tracks += accent("pendant", 5.1, 5.35, 5.77, (0, 13), (0, -10), (.45, .44), -8, .72)
    tracks += accent("corona", .32, 1.17, 1.81, (-48, -11), (76, 19), (1.46, .85), 4, .83)
    tracks += accent("rim", 3.78, 4.32, 4.93, (-38, 53), (22, -41), (.93, .93), -11, .87)
    return animation({"animation": clip(DURATION, tracks, loop=True)}, "erenil_select")


def make(package):
    write_spec(package / "select.rig.json", selection_rig())
    write_spec(package / "select.motion.json", selection_motion())
    write_spec(package / "review.json", {
        "schema": "rig-review/1", "id": "erenil_select", "title": "Erenil", "revision": "1",
        "model": "build/skeleton.model.json", "animations": [{"id": "animation"}],
    })


if __name__ == "__main__":
    make(Path(sys.argv[1]))
