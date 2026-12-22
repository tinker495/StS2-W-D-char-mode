"""Author Erenil in source-pixel coordinates. Spine receives +Y up and degrees CCW."""

from pathlib import Path
import json
from math import atan2, ceil, degrees, sin, cos, radians

from PIL import Image


HERE = Path(__file__).parent
# Each entry is a parent and a pivot on the untrimmed 1024 x 1536 canvas.
JOINTS = {
    "root": (None, 512, 1536),
    "hips": ("root", 537, 623),
    "folded": ("hips", 537, 623),
    "chest": ("hips", 540, 590),
    "head": ("chest", 527, 300),
    "hair": ("head", 475, 235),
    "hair_mid": ("hair", 381, 435),
    "hair_tail": ("hair_mid", 271, 642),
    "braid": ("head", 494, 281),
    "braid_tip": ("braid", 502, 429),
    "robe": ("hips", 544, 654),
    "hem_r": ("robe", 405, 899),
    "hem_l": ("robe", 645, 908),
    "drape_l": ("hem_l", 682, 1016),
    "cords": ("hips", 605, 628),
    "tassels": ("cords", 617, 751),
    "upper_arm_r": ("chest", 427, 405),
    "forearm_r": ("upper_arm_r", 381, 520),
    "elbow_r": ("upper_arm_r", 381, 520),
    "hand_r": ("forearm_r", 280, 747),
    "upper_arm_l": ("chest", 585, 402),
    "forearm_l": ("upper_arm_l", 689, 555),
    "elbow_l": ("upper_arm_l", 689, 555),
    "hand_l": ("forearm_l", 805, 467),
    # The hilt pivots inside the closed hand. The fingers stay on the palm.
    "offering": ("root", 512, 1536),
    "carry": ("hand_r", 277, 799),
    "grip": ("carry", 277, 799),
    "turn_axis": ("grip", 277, 799),
    "turn_face": ("turn_axis", 277, 799),
    "sun_axis": ("grip", 217, 862),
    "sunlight": ("sun_axis", 217, 862),
    "sun_cross": ("grip", 217, 862),
    "sun_ray": ("grip", 217, 862),
    "sun_glint": ("sunlight", 217, 862),
    "palm": ("hand_l", 871, 334),
    "orb": ("palm", 871, 334),
    "meniscus": ("orb", 871, 334),
    "upper_pool": ("meniscus", 871, 311),
    "lower_pool": ("meniscus", 871, 362),
    # The surge leaves the hand. Only the returning thread follows the palm.
    "shell": ("root", 1082, 588),
    "crest": ("shell", 982, 329),
    "breakers": ("shell", 1202, 418),
    "underflow": ("shell", 991, 790),
    "outfall": ("shell", 1184, 824),
    # The hand is at this release point at 0.417 s. The airborne blood
    # belongs to the root so it keeps travelling when the wrist retracts.
    "release": ("root", 1036, 297),
    "reflection": ("grip", 149, 993),
    "edge": ("reflection", 149, 993),
    "thigh_r": ("hips", 469, 695),
    "shin_r": ("thigh_r", 446, 1027),
    "foot_r": ("shin_r", 335, 1376),
    "thigh_l": ("hips", 589, 695),
    "shin_l": ("thigh_l", 682, 1016),
    "foot_l": ("shin_l", 646, 1373),
    "knee_r": ("thigh_r", 446, 1027),
    "knee_l": ("thigh_l", 682, 1016),
}
PALM_ART = {"drop_l": "bead", "drop_r": "bead", "drop_top": "bead",
            "fall": "bead"}
AIR_ART = {"wake": "thread", "haze": "mist", "flight": "blood", "spray_high": "bead",
           "spray_far": "bead", "spray_low": "bead"}
for parent, pieces in (("palm", PALM_ART), ("release", AIR_ART)):
    for key in pieces:
        JOINTS[key] = (parent, *JOINTS[parent][1:])


def blend(y, lo, hi):
    a = min(1, max(0, (y - lo) / (hi - lo)))
    return a * a * (3 - 2 * a)


def chain(x, knots):
    for (start, first), (end, second) in zip(knots, knots[1:]):
        if x <= end:
            t = blend(x, start, end)
            return {first: 1 - t, second: t} if first != second else {first: 1}
    return {knots[-1][1]: 1}


def skirt(x, y):
    # Only the top is stitched into the sash. The two weighted corners can lift independently.
    lower = blend(y, 802, 1108)
    far = blend(x, 380, 680)
    waist = 1 - blend(y, 631, 805)
    # Let the forward knee lift the panel while the two free corners lag.
    lift = far * blend(y, 690, 945) * (1 - .41 * blend(y, 967, 1212))
    return {"hips": waist, "robe": 1 - waist - lower - max(0, lift - lower * far),
            "hem_r": lower * (1 - far), "hem_l": max(0, lower * far - lift), "drape_l": lift}


def current(name, x, y):
    # The front absorbs the first impulse. The two loose edges follow
    # at different times, with a fixed spine down the centre of the wave.
    _, cx, cy = JOINTS["shell"]
    outer = blend(x, cx - 132, cx + 119)
    top = 1 - blend(y, cy - 247, cy - 3)
    bottom = blend(y, cy + 11, cy + 243)
    return {"shell": 1 - top - bottom,
            "crest": top * (1 - outer), "breakers": top * outer,
            "underflow": bottom * (1 - outer), "outfall": bottom * outer}


def weights(name, x, y):
    if name == "blood":
        return chain(y, [(285, "upper_pool"), (334, "meniscus"), (393, "lower_pool")])
    if name == "robe":
        return skirt(x, y)
    if name == "hair":
        return chain(y + .22 * (432 - x), [(255, "head"), (368, "hair"),
                                             (602, "hair_mid"), (826, "hair_tail")])
    if name == "braid":
        return chain(y, [(285, "head"), (355, "braid"), (489, "braid_tip")])
    if name == "torso":
        return chain(y, [(486, "chest"), (587, "hips")])
    if name == "cords":
        return chain(y, [(632, "hips"), (688, "cords"), (810, "tassels")])
    side = name[-1]
    if name.startswith("leg"):
        return chain(y, [(724, "thigh_" + side), (1032, "knee_" + side), (1255, "shin_" + side),
                         (1272, "shin_" + side), (1384, "foot_" + side)])
    if name.startswith("upper_arm_"):
        # Fan the crease across the sleeve as it widens. A straight blend
        # between the two bars turns the inside of a deep bend inside out.
        _, ex, ey = JOINTS["elbow_" + side]
        dx, dy = x - ex, y - ey
        if side == "r":
            distance, width = dy - .25 * dx - 9, 111 + .54 * abs(dx + .25 * dy)
            wrist = min(1, max(0, .5 + .5 * distance / width))
        else:
            # The rolled lip must follow the bracer all the way to its two
            # corners. Fan the inside and outside of the elbow separately.
            angle = (degrees(atan2(dy, dx)) + 125) % 360
            # Keep the angular velocity of the inner fold below the closing
            # angle of the elbow, even at the deepest point of the gathering pose.
            turn = min(1, max(0, (angle - 4) / 64))
            arc = turn * (1 - blend(angle, 145, 327))
            wrist = .5 + (arc - .5) * blend(dx*dx + dy*dy, 0, 36**2)
        bend = (.77 if side == "r" else .5) * min(wrist, 1 - wrist)
        return {name: 1 - wrist - bend, "forearm_" + side: wrist - bend, "elbow_" + side: 2 * bend}
    raise KeyError(name)


def cloth(name, rect, image, joints=JOINTS, influences=weights):
    # A contour strip spans the union of its two adjacent scan bands. Keeping
    # the full band prevents taut mesh edges from shaving off hair and tassel tips.
    x, y, w, h = rect
    step = 18 if name == "upper_arm_l" else 44 if w > 400 else 34 if name == "leg_l" else 27
    rows, cols = max(3, ceil(h / step)), max(2, ceil(w / step))
    alpha = image.getchannel("A")
    spans = []
    for r in range(rows + 1):
        band = alpha.crop((0, max(0, int((r - 1) * h / rows) - 2),
                           w, min(h, ceil((r + 1) * h / rows) + 2)))
        left, _, right, _ = band.getbbox() or (0, 0, w, h)
        spans.append((max(0, left - 3), min(w, right + 3)))
    # An elbow crease may span almost the full texture width in one row.
    # Limit the lateral change of the following rows to one sample interval.
    for r in [*range(1, rows + 1), *reversed(range(rows))]:
        for j in (r - 1, r + 1):
            if 0 <= j <= rows:
                l, u = spans[r]
                a, b = spans[j]
                spans[r] = min(l, a + step), max(u, b - step)

    def uv(r, c):
        left, right = spans[r]
        return (left + (right - left) * c / cols) / w, r / rows

    return skin_grid(name, rect, rows, cols, uv, joints, influences)


def skin_grid(name, rect, rows, cols, uv, joints, influences):
    x, y, w, h = rect
    rim = ([(0, c) for c in range(cols)] + [(r, cols) for r in range(rows)]
           + [(rows, c) for c in reversed(range(1, cols + 1))]
           + [(r, 0) for r in reversed(range(1, rows + 1))])
    grid = rim + [(r, c) for r in range(1, rows) for c in range(1, cols)]
    indices = {key: i for i, key in enumerate(grid)}
    vertices, uvs, triangles = [], [], []
    for r, c in grid:
        u, v = uv(r, c)
        uvs.extend((u, v))
        sx, sy = x + w * u, y + h * v
        point = []
        for bone, value in influences(name, sx, sy).items():
            if value > 0:
                _, px, py = joints[bone]
                point.append({"bone": bone, "x": sx - px, "y": py - sy, "weight": value})
        vertices.append(point)
    for r in range(rows):
        for c in range(cols):
            i, j = indices[r, c], indices[r, c + 1]
            k, l = indices[r + 1, c], indices[r + 1, c + 1]
            triangles.extend((i, j, l, i, l, k))
    return {"type": "mesh", "uvs": uvs, "weights": vertices,
            "triangles": triangles, "hull": len(rim)}


# Each pair of opposite rotations preserves the painted rest coordinates.
# Silver turns about the line from the fist to the tip, light grows from the guard.
SILVER_TIP = (-140, -225)
SILVER_ANGLE = degrees(atan2(SILVER_TIP[1], SILVER_TIP[0]))
SUN_ANGLE = degrees(atan2(862 - 1396, -186 - 217))


# The short blade has a closed basket. The palm turns it over as it closes.
# Register each view in the matching hold, keeping the pivot on the shaft.
HOLDS = {"tight": ("silver_closed", 69), "oath": ("silver_vow", 55)}


def basket_views(regions):
    silver = regions["silver"]
    # Register the curved profile about its painted tip. A slight turn
    # seats the shaft behind the thumb without shifting the contact point.
    tx, ty = SILVER_TIP
    x, y = silver["x"] - tx, silver["y"] - ty
    for pose, (name, tilt) in HOLDS.items():
        angle = 2 * SILVER_ANGLE + tilt - (3 if pose == "oath" else 0)
        c, s = cos(radians(angle)), sin(radians(angle))
        u, v = cos(radians(tilt)), sin(radians(tilt))
        regions[name] = dict(silver, path="silver", rotation=angle, scaleY=-1,
                             x=u*tx - v*ty + c*x + s*y, y=v*tx + u*ty + s*x - c*y)


def bone_entries(joints):
    bones = []
    for name, (parent, x, y) in joints.items():
        if not parent:
            bones.append({"name": name})
            continue
        _, px, py = joints[parent]
        pivot = {"name": name, "parent": parent, "x": x - px, "y": py - y}
        if name in {"sun_axis", "sunlight"}:
            pivot["rotation"] = SUN_ANGLE if name == "sun_axis" else -SUN_ANGLE
        if name in {"turn_axis", "turn_face"}:
            pivot["rotation"] = SILVER_ANGLE if name == "turn_axis" else -SILVER_ANGLE
        bones.append(pivot)
    return bones


def skeleton(package):
    rects = json.loads((HERE / "layout.json").read_text(encoding="utf-8"))
    # Back to front. The far arm never jumps in front of the tunic on a mix.
    layers = [
        ("shell", "shell"), ("upper_arm_l", "upper_arm_l"), ("forearm_l", "forearm_l"),
        ("hand_l", "hand_l"), ("rim_l", "forearm_l"),
        ("blood", "meniscus"), ("hair", "hair"),
        ("leg_l", "shin_l"), ("leg_r", "shin_r"),
        ("robe", "robe"), ("folded", "folded"), ("torso", "chest"), ("cords", "cords"),
        ("face", "head"), ("iris", "head"), ("eyes", "head"),
        ("upper_arm_r", "upper_arm_r"), ("hand_r", "hand_r"),
        ("forearm_r", "forearm_r"), ("sunlight", "sunlight"), ("weapon", "turn_face"),
        ("fingers_r", "hand_r"), ("braid", "braid")
    ]
    alternatives = {
        "shell": ["ice"],
        "iris": ["eyes_gold"],
        "eyes": ["eyes_closed", "eyes_shop"],
        "upper_arm_l": ["upper_arm_l", "upper_arm_l_shop"],
        "forearm_l": ["forearm_l", "forearm_l_shop"],
        "upper_arm_r": ["upper_arm_r", "upper_arm_r_shop"],
        "forearm_r": ["forearm_r", "forearm_r_shop"],
        "hand_l": ["hand_l", "hand_l_shop", "gather_l", "palm_l"],
        "hand_r": ["hand_r", "hand_r_shop", "clench_r", "pledge_r"],
        "weapon": ["silver", "auric", "lit"],
        "fingers_r": ["fingers_r", "knuckles_r", "thumb_r"],
    }
    slots, skin = [], {}
    for name, bone in layers:
        _, px, py = JOINTS[bone]
        names = alternatives.get(name, [name])
        hidden = name in {"iris", "eyes", "folded", "sunlight", "shell"}
        slots.append({"name": name, "bone": bone, "attachment": None if hidden else names[0]})
        skin[name] = {}
        for part in names:
            # The powered dagger shares the gold one's painting. The glass blade encloses it.
            source = {"lit": "auric"}.get(part, part)
            x, y, w, h = rects[source]
            texture = {"image": source + ".png"}
            if part == "ice":
                texture.update(skin_grid(part, rects[part], 18, 11,
                                         lambda r, c: (c / 11, r / 18), JOINTS, current))
            elif part == name and (name.startswith(("leg_", "upper_arm_")) or name in {
                "torso", "hair", "robe", "cords", "braid", "blood"
            }):
                with Image.open(package / "parts" / texture["image"]) as image:
                    texture.update(cloth(part, rects[part], image))
            else:
                texture.update(x=x + w / 2 - px, y=py - y - h / 2)
            skin[name][part] = texture
    basket_views(skin["weapon"])
    # Droplets keep an opaque core over a bright arena. The glass blade keeps its
    # rim and ridge. Only specular reflections use additive compositing.
    reflections = {"edge": "f4f7ff", "sun_cross": "ffedaa",
                   "sun_ray": "fff8da", "sun_glint": "fff9e3"}
    highlights = dict.fromkeys(reflections, "glint")
    far_drops = []
    # The downward bead makes the texture centre lower than the pool's pivot.
    # Preserve that offset when the free-flight attachment takes over.
    bx, by, bw, bh = rects["blood"]
    _, cx, cy = JOINTS["meniscus"]
    for name, part in {**PALM_ART, **AIR_ART, **highlights}.items():
        slot = {"name": name, "bone": name, "attachment": None}
        if part == "glint":
            slot.update(blend="additive", color=reflections[name] + "ff")
        # The small drops travel with the far hand. They pass behind the
        # sleeve and closed fingers when the near arm sweeps across the orb.
        if part == "bead" and name in PALM_ART:
            far_drops.append(slot)
        else:
            slots.append(slot)
        x, y = {"thread": (0, -41.5), "blood": (bx + bw / 2 - cx, cy - by - bh / 2)}.get(part, (0, 0))
        skin[name] = {part: {"image": part + ".png", "x": x, "y": y}}
    front = layers.index(("upper_arm_r", "upper_arm_r"))
    slots[front:front] = far_drops
    return {"spec": "rigc-rig/1", "events": {"attack_hit": {}, "cast_release": {}, "guard_brace": {}}, "name": "erenil", "images": "parts",
            "skeleton": {"width": 1024, "height": 1536, "x": -512, "y": 0},
            "bones": bone_entries(JOINTS), "slots": slots, "skins": {"default": skin},
            "invariants": {"meshSlots": 11, "meshTriangles": 540}}


def channel(name, prop, pairs, *, slot=False, easing="smooth"):
    keys = []
    for time, value, *ease in pairs:
        if isinstance(value, (int, float)):
            value = [value]
        key = {"t": time, "v": value}
        if prop != "attachment" and (ease or easing):
            key["ease"] = ease[0] if ease else easing
        keys.append(key)
    keys[-1].pop("ease", None)
    return {"slot" if slot else "bone": name, "property": prop, "keys": keys}


def animation(clips, name="erenil"):
    return {"spec": "rigc-motion/1", "archetype": name, "cut": name,
            "easings": {"smooth": [.38, 0, .62, 1], "hit": [.18, .64, .28, 1],
                        "wind": [.48, 0, .84, .35]},
            "animations": clips}


def write_spec(path, data):
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
