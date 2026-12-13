"""Author Realta's Spine rig from trimmed images registered on her standing canvas."""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

from PIL import Image
from garment import Garment, HEMS, PANEL_BONES, PANELS, support_garment
from mesh_grid import attachment_grid
from wrist_seams import cuff_attachment, glove_grid


FACE_STATE = re.compile(r"^(eyes|mouth)[-_](neutral|closed|hurt|attack|ponder|fallen)$")
FAR_HAND_ROLL = 205.21
NEAR_GRIP_AXIS = 260.0
TRAIL_STEPS = 44
SPARKS = ("spark_high", "spark_far", "spark_low")
ATTACK_LIGHTS = ("thrust_streak", "thrust_flash", "cut_arc", "cut_flash")
EASINGS = {
    "ease": [0.36, 0.0, 0.64, 1.0],
    "push": [0.5, 0.05, 0.82, 0.56],
    "catch": [0.17, 0.58, 0.38, 1.0],
}


def slot_order(names, *, broom="held", crouched=False, knee_rest=False):
    """Back to front. The setup pose keeps the clothing between the arms."""
    far = ["upper_arm_l", "pauldron_l"]
    far_cuff = ["forearm_l", "hand_l", "cuff_lip_l"]
    near = ["upper_arm_r", "pauldron_r", "forearm_r"]
    glove = ["hand_r", "cuff_lip_r"]
    prop = ["weapon", "weapon_head_front", "weapon_head", "blade_face", "blade_glow",
            "ribbon_long", "ribbon_short", "ribbon", "wrap_l"]
    effects = ["sigil_outer", "sigil_inner", "sigil_core", *SPARKS, *ATTACK_LIGHTS]
    outside = {*far, *far_cuff, *near, *glove, *prop, *effects}
    # A crouch brings the rigid plate over the buckle while cloth stays tucked in.
    body = [n for n in names if n not in outside and n != "breastplate"]
    body.insert(body.index("pelvis") + 1, "breastplate")
    if crouched:
        # The near knee crosses ahead of the other leg, under the cream trim.
        leg = ["thigh_r", "shin_r", "boot_r"]
        body = [n for n in body if n not in leg]
        at = body.index("coat_front")
        body[at:at] = leg
    if knee_rest:
        # The forearm rests on top of the raised knee, beneath the torso.
        # The sleeve still leaves the shoulder on the far side of the body.
        at = body.index("coat_front") + 1
        body[at:at] = far_cuff
    else:
        far.extend(far_cuff)
    if broom == "hovering":
        return prop + far + body + near + glove + effects
    if broom == "behind_head":
        # The prop clears the face without disappearing behind the cuirass.
        at = body.index("hat_back")
        return far + body[:at] + prop + body[at:] + near + glove + effects
    if broom == "tucked":
        return far + body + prop + near + glove + effects
    if broom == "dropped":
        return far + body + near + glove + prop + effects
    return far + body + near + prop + glove + effects


def save_json(path, document):
    path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rotate(x, y, angle):
    cosine = math.cos(math.radians(angle))
    sine = math.sin(math.radians(angle))
    return x * cosine - y * sine, x * sine + y * cosine


def shortest(degrees):
    return (degrees + 180) % 360 - 180


def weighted_vertex(canvas, bone, x, y, weight=1, *, mirror=False):
    px, py = canvas.bones[bone]["pivot"]
    lx, ly = rotate(x - px, py - y, -canvas.rotation[bone])
    return [{"bone": bone, "x": lx, "y": -ly if mirror else ly, "weight": weight}]


def wrapped_glove(canvas, item):
    # The shaft centre registers the two independently rotating surfaces.
    x, y = item["rect"][:2]
    px, py = canvas.bones["shaft_axis"]["pivot"]
    shaft = canvas.rotation["shaft_axis"] - item["shaftAngle"]
    palm = shaft - item["gripAngle"] - canvas.rotation["hand_r"]

    def bind(u, v):
        dx, dy = x + u - px, py - y - v
        along, across = rotate(dx, dy, palm)
        grip = max(0, min(1, .74 + along / math.hypot(60, 1.45 * across)))
        vertex = []
        if grip < 1:
            wrist = canvas.palm_reach + along
            if "wristFit" in item:
                # Taper the hidden heel into the opening so the wrist can
                # turn without peeking through the far edge of the bracer.
                width, offset = item["wristFit"]
                depth = max(0, -wrist)
                wrist += depth / 2
                across = (across * width + offset) / (1 + depth / 28)
            vertex.append({"bone": "hand_r", "x": wrist, "y": across, "weight": 1 - grip})
        if grip:
            sx, sy = rotate(dx, dy, shaft - NEAR_GRIP_AXIS)
            finger = weighted_vertex(canvas, "fingers_r", px + sx, py - sy)[0]
            vertex.append({**finger, "weight": grip})
        return vertex

    return glove_grid(item, bind)


def far_grip(canvas):
    # Reflect the original closed hand about the painted shaft. Its centreline
    # runs 8 degrees off vertical. The farther bracer has a narrower opening.
    original = next(part for part in canvas.parts if part["name"] == "hand_r")
    x, y, w, h = original["rect"]
    gx, gy = canvas.bones["shaft_axis"]["pivot"]
    rotation = 2 * 8 - FAR_HAND_ROLL - canvas.rotation["hand_l"]
    scale = .88
    dx, dy = rotate(gx - x - w / 2, gy - y - h / 2, rotation)
    glove = {"image": original["path"], "x": canvas.palm_reach + scale * dx - 2, "y": scale * dy - 1,
             "rotation": shortest(rotation), "scaleX": -scale, "scaleY": scale}

    # Project only the narrow strip where the wood passes under the curled
    # fingers. The glove and cuff stay behind the skirt during every hold.
    def contact(row, column):
        v = h * row
        axis = gx - x + (y + v - gy) * math.tan(math.radians(8))
        u = axis + (18 if column else -18)
        ox, oy = rotate((w / 2 - u) * scale, (h / 2 - v) * scale, rotation)
        return u / w, v / h, [{"bone": "hand_l", "x": glove["x"] + ox, "y": glove["y"] + oy, "weight": 1}]

    pads = {"image": original["path"], **attachment_grid(1, 1, contact)}
    return glove, pads


def receiving_glove(canvas, item):
    # The far palm opens behind the wood. The fingers pass in front
    # while the index is still short of the thumb. Both pieces share
    # the same projections, including the creases inside the palm.
    x, y = item["rect"][:2]
    px, py = canvas.bones["fingers_l"]["pivot"]
    angle = canvas.rotation["shaft_axis"] - item["shaftAngle"] - FAR_HAND_ROLL

    def bind(u, v):
        dx, dy = rotate(x + u - px, py - y - v, angle - canvas.rotation["hand_l"])
        # Seat the short heel of the glove inside the rim as the hand opens.
        heel = min(1, max(0, (-dx - 7) / 31))
        if item["state"] == "cup":
            dy -= 4 * heel
            dx += .65 * max(0, -dx - 34)
        else:
            dy += 14 * heel
        flex = min(1, max(0, (dx + 12) / 38))
        return [{"bone": name, "x": offset + dx, "y": dy, "weight": mass}
                for name, offset, mass in (("hand_l", canvas.palm_reach, 1 - flex), ("fingers_l", 0, flex)) if mass]

    # Trace the inner edges at double density. An extra layer exposes
    # only the curling pads on the near side of the cylinder.
    if item["state"] == "catch":
        edge = [(90, 0), (91, 25), (103, 43), (117, 49), (129, 56),
                (128, 73), (114, 76), (88, 81), (76, 89), (68, 112), (66, 142)]
    else:
        edge = [(68, 0), (82, 30), (95, 48), (108, 56), (117, 64), (110, 78),
                (81, 84), (71, 92), (67, 101), (52, 112), (49, 129), (75, 145), (127, 162)]
    pads = glove_grid(item, bind, edge=[(u / 2, v / 2) for u, v in edge])
    return glove_grid(item, bind), pads


def cuff_lip(canvas, item):
    # The ellipse painted into the bracer has a front rim. The open wrist
    # disappears behind this arc as the palm turns and takes weight.
    x0, y0, width, height = item["rect"]
    if item["bone"] == "forearm_r":
        rim = [(427, 803), (435, 813), (440, 824), (441, 835), (439, 846),
               (434, 856), (427, 864), (420, 869)]
        strip = [*rim, (513, rim[-1][1]), (513, rim[0][1])]
    else:
        rim = [(891, 996), (895, 989), (901, 984), (909, 981), (917, 978),
               (925, 975), (933, 976), (936, 980)]
        strip = [*rim, (941, 928), (857, 928)]
    middle = (len(rim) - 1) // 2
    triangles = []
    for i in range(len(rim) - 1):
        triangles.extend((i, i + 1, len(rim) if i >= middle else len(rim) + 1))
    triangles.extend((middle, len(rim), len(rim) + 1))
    return {
        "type": "mesh", "image": item["path"], "hull": len(strip), "triangles": triangles,
        "weights": [weighted_vertex(canvas, item["bone"], x, y) for x, y in strip],
        "uvs": [v for x, y in strip for v in ((x - x0) / width, (y - y0) / height)],
    }


# Canvas vectors in the seated painting. The forearm points towards the
# viewer and the glove hangs over the raised knee.
REST_FOREARM = (107, 35)
REST_PALM = (36, 37)


def resting_arm(canvas, item):
    """Keep both halves of the painted wrist on one common bracer rim."""
    x, y, width, height = item["rect"]
    ex, ey = canvas.bones["forearm_l"]["pivot"]
    elbow = ex - x, ey - y
    wrist = elbow[0] + REST_FOREARM[0], elbow[1] + REST_FOREARM[1]
    fingers = wrist[0] + REST_PALM[0], wrist[1] + REST_PALM[1]

    # Each cut follows the inside of the rolled gold lip, in painted pixels.
    rows = [(0, 176), (76, 176), (80, 167), (84, 162), (90, 157),
            (98, 152), (107, 149), (117, 148), (130, 148), (143, 148),
            (158, 148), (172, 148), (height, 148)]

    def project(row, col):
        v, rim = rows[row]
        u = (0, rim, rim + 11, rim + 26, 206, 222, width)[col]
        # The cuff and the first glove column have identical UVs and weights.
        # The thumb stays with the palm as the hanging fingertips relax.
        palm = min(1, max(0, (u - rim) / 18))
        curl = min(1, max(0, (v - 128) / 38)) * min(1, max(0, (u - 174) / 26))
        weights = []
        for bone, origin, axis, weight in (
            ("forearm_l", elbow, REST_FOREARM, 1 - palm),
            ("hand_l", wrist, REST_PALM, palm - curl),
            ("fingers_l", fingers, REST_PALM, curl),
        ):
            if weight > 0:
                angle = math.degrees(math.atan2(axis[1], axis[0]))
                px, py = rotate(u - origin[0], origin[1] - v, angle)
                weights.append({"bone": bone, "x": px, "y": py, "weight": weight})
        return u / width, v / height, weights

    bracer = attachment_grid(len(rows) - 1, 1, project)
    glove = attachment_grid(len(rows) - 1, 5, lambda row, col: project(row, col + 1))
    return bracer, glove


def blink_mesh(canvas, item):
    x, y, width, height = item["rect"]
    density = item["textureScale"]
    # The eyes change together. The two inner columns straddle clear texels
    # over the nose. Each lid has its own slope below the stationary brow.
    # Values in the 3x painting are (column, lash seam, bottom, lid).
    if item["name"] == "eyes-ponder":
        strips = [(0, 10, 148, "r"), (170, 65, 148, "r"),
                  (181, 80, 192, "l"), (270, 80, 192, "l")]
    else:
        strips = [(0, 10, 177, "r"), (179, 74.5, 177, "r"),
                  (186, 96, 210, "l"), (282, 96, 210, "l")]

    def project(row, col):
        px, seam, bottom, side = strips[col]
        py = (0, seam, seam + 1, bottom)[row]
        bone = "head" if row < 2 else f"lid_{side}"
        weights = weighted_vertex(canvas, bone, x + px / density, y + py / density)
        return px / (width * density), py / (height * density), weights

    # The rising diagonal stays positive as the two lids close.
    return {"image": item["path"], **attachment_grid(3, 3, project, rising=True)}


def bob_mesh(canvas, item):
    # The inner ends fill the shadow behind the ear and chin. Both stay
    # on the head. Only the outside curls follow the delayed hair bones.
    x, y, w, h = item["rect"]
    bone = item["bone"]
    if bone == "hair_r":
        inner, outer, root, tip, travel = 678, 578, 543, 633, 1
    else:
        # The far lock swings through a longer arc on the descending cut.
        inner, outer, root, tip, travel = 694, 824, 504, 657, .43
    rows, cols = math.ceil(h / 15), math.ceil(w / 15)

    def ramp(t):
        t = min(1, max(0, t))
        return t * t * (3 - 2 * t)

    def bind(row, column):
        u, v = column / cols, row / rows
        px, py = x + w * u, y + h * v
        swing = travel * ramp((px - inner) / (outer - inner)) * ramp((py - root) / (tip - root))
        weights = []
        if swing < 1:
            weights.extend(weighted_vertex(canvas, "head", px, py, 1 - swing))
        if swing:
            weights.extend(weighted_vertex(canvas, bone, px, py, swing))
        return u, v, weights

    return attachment_grid(rows, cols, bind)


def torso_meshes(canvas, item):
    x, y, w, h = item["rect"]
    # The ridge follows the underside of the bronze. Only the cloth below it
    # yields to the belt. The short side of the bend needs room to compress
    # when the chest leans over the knees in the merchant pose.
    # (column, rigid lower edge, pelvic influence, fabric tucked behind the belt)
    columns = [(0, 179, .88, 7), (80, 184, .85, 8), (84, 176, .84, 8),
               (102, 175, .80, 9), (121, 179, .77, 9), (168, 200, .58, 13),
               (196, 177, .48, 16), (225, 154, .38, 11)]

    def project(row, col):
        px, seam, belt, tuck = columns[col]
        py = (0, seam, h)[row]
        if row < 2:
            weights = weighted_vertex(canvas, "chest", x + px, y + py)
        else:
            hem = y + py - tuck
            weights = weighted_vertex(canvas, "chest", x + px, hem, 1 - belt)
            weights.extend(weighted_vertex(canvas, "pelvis", x + px, hem, belt))
        return px / w, py / h, weights

    # Row 1 must have identical UVs and weights on either side of the bronze rim.
    tunic = attachment_grid(1, len(columns) - 1, lambda r, c: project(r + 1, c))
    plate = attachment_grid(1, len(columns) - 1, project)
    return tunic, plate


def weapon_sections(canvas, texture, rect):
    x0, y0, width, height = rect
    x1, y1 = x0 + width, y0 + height
    px, py = canvas.bones["blade_roll"]["pivot"]
    tx, ty = canvas.bones["blade_roll"]["tip"]
    slope = (tx - px) / (ty - py)
    cut_l = py - slope * (x0 - px)
    cut_r = py - slope * (x1 - px)
    # The wood extends a texel under the socket, like the real joint. Its exposed
    # shaft and entire brush remain the original projection for both hand grips.
    shaft = [(x0, cut_l - 1), (x1, cut_r - 1), (x1, y1), (x0, y1)]
    head = [(x0, y0), (x1, y0), (x1, cut_r), (x0, cut_l)]
    attachments = []
    for section, bone, mirror in ((shaft, "weapon", False), (head, "blade_roll", False), (head, "blade_roll", True)):
        uvs, weights = [], []
        for x, y in section:
            uvs.extend([(x - x0) / width, (y - y0) / height])
            weights.append(weighted_vertex(canvas, bone, x, y, mirror=mirror))
        attachments.append({"image": texture, "type": "mesh", "uvs": uvs, "weights": weights,
                            "triangles": [0, 1, 2, 0, 2, 3], "hull": 4})
    return attachments


def blade_light(canvas, rect):
    # Cross sections of the steel in weapon.png: height, outside, polished
    # ridge, back. The last few rows follow the sloping bronze socket.
    steel = (
        (4, 104, 105, 106), (12, 93, 98, 101), (30, 73, 89, 94),
        (55, 51, 78, 87), (90, 28, 61, 82), (125, 14, 49, 82),
        (160, 6, 41, 85), (190, 4, 38, 88), (220, 5, 37, 93),
        (260, 12, 41, 102), (295, 21, 48, 109), (325, 32, 57, 117),
        (334, 36, 60, 120), (350, 44, 65, 109), (370, 54, 74, 94),
        (382, 61, 80, 85), (390, 66, 77, 80), (399, 71, 72, 73),
    )

    def vertex(x, y):
        # The two-hand cut exposes the reverse of the blade.
        return weighted_vertex(canvas, "blade_roll", rect[0] + x, rect[1] + y, mirror=True)

    def face(r, c):
        y, outside, ridge, back = steel[c]
        # Use the blue facets inside the slash brush, keeping the ivory
        # reflection of the underlying metal visible through the wash.
        return .49 + .22 * y / 400, (.29, .40, .71)[r], vertex((outside, ridge, back)[r], y)

    def glow(r, c):
        y, outside, ridge, back = steel[c]
        # The upper ray has a white core and a soft blue falloff. Wrap just
        # that strip around the ridge, narrowing at the point and socket.
        width = min(1, (y + 4) / 62, (405 - y) / 58)
        spread = 94 * width
        inner = min(spread, max(3, (347 - y) * 1.3))
        core = min(10 * width, .72 * (ridge - outside), .72 * (back - ridge))
        x = (outside - spread, outside - spread * .40, outside, ridge - core,
             ridge, ridge + core, back, back + inner * .40, back + inner)[r]
        u = (143, 151, 155.6, 157.7, 160, 162.3, 165.4, 169, 177)[r]
        return u / 320, (77 + 3 * y / 400) / 320, vertex(x, y)

    return ({"image": "cut_arc.png", **attachment_grid(2, len(steel) - 1, face)},
            {"image": "sigil_core.png", **attachment_grid(8, len(steel) - 1, glow)})


def cut_light():
    # One strip in hull order. GlaiveWake can reproject the two edges of
    # this same mesh when a target changes the length and bend of a cut.
    def vertex(r, c):
        u = c / TRAIL_STEPS
        return u, r, [{"bone": "cut_arc", "x": 590 * (u - 1), "y": 77 - 154 * r, "weight": 1}]

    return {"image": "cut_arc.png", **attachment_grid(1, TRAIL_STEPS, vertex)}


def flexible_binding(item, bones):
    """Describe each flexible material in its painting's pixels, using rigc's segments lattice."""
    if "weights" in item:
        if not item["weights"]:
            return None
        return item["weights"], item.get("cell", 24), item.get("weightRadius", 15)
    x, y, width, height = item["rect"]
    name = item["name"]
    if name == "hand_r-open":
        # The fingers hang loose on release. The planted palm keeps its
        # painted silhouette once it takes the weight of the torso.
        kx = bones["fingers_r"]["pivot"][0] - x
        rails = [
            {"bone": bone, "from": [kx + dx, 0], "to": [kx + dx, height]}
            for bone, dx in (("hand_r", 24), ("fingers_r", -18))
        ]
        return rails, 9, 22
    if name == "hat" and "hat_tip" in bones:
        # The felt crown folds left of the leather band. The whole broad brim and its
        # crossing in front of the forehead stay on "hat", including its outer tips.
        rails = [
            ("hat", (444, 611), (980, 446)), ("hat", (570, 502), (778, 413)),
            ("hat", (634, 321), (753, 406)), ("hat", (595, 406), (568, 467)),
            ("hat_tip", (431, 428), (489, 461)), ("hat_tip", (489, 461), (528, 397)),
        ]
        weights = [
            {"bone": binding, "from": [a[0] - x, a[1] - y], "to": [b[0] - x, b[1] - y]}
            for binding, a, b in rails
        ]
        return weights, 23, 14
    # Three short transverse bands keep the top of a material on its support and
    # gradually hand its lower part to the swinging bone. The clothing and its
    # bone can be diagonal on the screen; the bands follow the registered axis.
    if name in ("ribbon_long", "ribbon_short"):
        fractions, cell, radius = (0.0, 0.31, 0.48, 0.72, 1.0), 14, 21
    elif name in ("upper_arm_r", "upper_arm_l"):
        # Their cuff and pauldron cover both joints. Only the very proximal
        # hidden fabric takes a little of the chest's movement on a full reach.
        fractions, cell, radius = (-1.68, 0.05, 0.80), 18, 32
    else:
        # The thigh roots are hidden under the belt. A rigid hinge keeps the
        # knee guards in the same place on a high step and a landing.
        return None
    bone = item["bone"]
    parent = bones[bone]["parent"]
    px, py = bones[bone]["pivot"]
    tx, ty = bones[bone]["tip"]
    dx, dy = tx - px, ty - py
    length = math.hypot(dx, dy)
    if not length:
        raise ValueError(f"Flexible part {name} needs a distinct root and tip")
    # Crossbars span the width of this part's bounding box along the normal.
    nx, ny = -dy / length, dx / length
    half = (abs(nx) * width + abs(ny) * height) / 2
    rails = []
    bindings = (parent, bone, bone)
    if name in ("ribbon_long", "ribbon_short"):
        bindings += (bone + "_tip", bone + "_tip")
    for binding, fraction in zip(bindings, fractions, strict=True):
        mx, my = px + fraction * dx - x, py + fraction * dy - y
        rails.append({
            "bone": binding,
            "from": [round(mx - nx * half, 5), round(my - ny * half, 5)],
            "to": [round(mx + nx * half, 5), round(my + ny * half, 5)],
        })
    return rails, cell, radius


class CanvasRig:
    """Input uses painted canvas coordinates; derived frames are Spine's y-up world."""

    def __init__(self, layout):
        self.width, self.height = layout["canvas"]
        self.parts = layout["parts"]
        self.garment = Garment(self.parts)
        self.bones = {}
        self.rotation = {}
        for row in layout["bones"]:
            name = row["name"]
            parent = row.get("parent")
            if name in self.bones or (parent and parent not in self.bones):
                raise ValueError(f"Duplicate bone or parent declared after its child: {name}")
            if name in PANEL_BONES:
                # All handles compress in garment-width / garment-length space.
                # The two front controls bend different sides of one painted slit.
                wx, wy = self.bones["pelvis"]["pivot"]
                row = {**row, "pivot": [wx, wy], "tip": [wx, wy + 480]}
            x, y = row["pivot"]
            tip_x, tip_y = row.get("tip") or [x, y]
            if parent and (x, y) != (tip_x, tip_y):
                angle = math.degrees(math.atan2(y - tip_y, tip_x - x))
            else:
                angle = self.rotation.get(parent, 0.0)
            self.bones[name] = row
            self.rotation[name] = angle
        self.palm_reach = math.dist(self.bones["hand_r"]["pivot"], self.bones["weapon"]["pivot"])
        for name in HEMS:
            wx, wy = self.bones["pelvis"]["pivot"]
            self.bones[name] = {"name": name, "parent": "pelvis", "pivot": [wx,wy], "tip": [wx,wy+480]}
            self.rotation[name] = -90
        # Articulated pauldron hinge bones pivoting at each upper-medial collar strap.
        for name, pivot in (("pauldron_r", [638, 676]), ("pauldron_l", [778, 688])):
            self.bones[name] = {"name": name, "parent": "chest", "pivot": pivot}
            self.rotation[name] = self.rotation["chest"]
        sigil_pivot = [1060, 720]
        self.bones["sigil_root"] = {"name": "sigil_root", "parent": "root", "pivot": sigil_pivot}
        self.rotation["sigil_root"] = self.rotation["root"]
        for layer in ("sigil_outer", "sigil_inner", "sigil_core"):
            self.bones[layer] = {"name": layer, "parent": "sigil_root", "pivot": sigil_pivot}
            self.rotation[layer] = self.rotation["sigil_root"]
        # Sparks separate from the seal so they can drift while the palm recoils.
        for layer in SPARKS:
            self.bones[layer] = {"name": layer, "parent": "root", "pivot": sigil_pivot}
            self.rotation[layer] = self.rotation["root"]
        for layer in ATTACK_LIGHTS:
            self.bones[layer] = {"name": layer, "parent": "root", "pivot": [1800, 868]}
            self.rotation[layer] = self.rotation["root"]

    def bone_entries(self):
        entries = []
        for name, item in self.bones.items():
            x, y = item["pivot"]
            parent = item.get("parent")
            if parent:
                px, py = self.bones[parent]["pivot"]
                parent_angle = self.rotation[parent]
                entry = {"name": name, "parent": parent}
                local = rotate(x - px, py - y, -parent_angle)
            else:
                parent_angle = 0
                entry = {"name": name}
                local = (x - self.width / 2, self.height - y)
            entry.update(x=round(local[0], 7), y=round(local[1], 7))
            if "inherit" in item:
                entry["inherit"] = item["inherit"]
            if item.get("inherit") == "onlyTranslation":
                parent_angle = 0
            angle = round(shortest(self.rotation[name] - parent_angle), 7)
            if angle:
                entry["rotation"] = angle
            if item.get("tip"):
                length = math.dist(item["pivot"], item["tip"])
                if length:
                    entry["length"] = round(length, 7)
            entries.append(entry)
        return entries

    def build(self, images):
        self.garment.register_material(images)
        slots = {}
        skin = {}
        wrap = {}
        lattice_slots = set()
        max_lattice_triangles = 0
        for item in self.parts:
            name = item["name"]
            bone = name if name in ("pauldron_r", "pauldron_l") else item["bone"]
            if bone not in self.bones:
                raise ValueError(f"Unknown bone {bone} for {name}")
            face = FACE_STATE.fullmatch(name)
            slot = item.get("slot") or (face[1] if face else name)
            state = item.get("state") or (face[2] if face else name)
            if slot not in slots:
                slots[slot] = {"name": slot, "bone": bone, "attachment": None}
                skin[slot] = {}
            if slots[slot]["bone"] != bone or state in skin[slot]:
                raise ValueError(f"Conflicting slot {slot} or duplicate attachment {state}")
            if state == "neutral" or (not face and not item.get("state")):
                slots[slot]["attachment"] = state
            x, y, w, h = item["rect"]
            texels = item.get("textureScale", 1)
            texture = Path(item["path"])
            if texture.is_absolute():
                texture = texture.relative_to(images.resolve())
            elif texture.parts[0] == "parts":
                texture = Path(*texture.parts[1:])
            with Image.open(images / texture) as im:
                if im.size != (round(w * texels), round(h * texels)):
                    raise ValueError(f"{name}: {im.size} differs from rect {item['rect']} at {texels}x")
            pix, piy = self.bones[bone]["pivot"]
            attachment = {"image": texture.as_posix()}
            flexible = flexible_binding(item, self.bones)
            if name in PANELS:
                attachment.update(self.garment.mesh(self, item["rect"]))
                lattice_slots.add(slot)
                max_lattice_triangles = max(max_lattice_triangles, len(attachment["triangles"]) // 3)
            elif name == "forearm_l-rest":
                bracer, glove = resting_arm(self, item)
                attachment.update(bracer)
                skin["hand_l"]["rest"] = {"image": texture.as_posix(), **glove}
                lattice_slots.update((name, "hand_l-rest"))
            elif name == "eyes-ponder":
                attachment = blink_mesh(self, item)
                lattice_slots.add(name)
            elif name in ("hair_r", "hair_l"):
                attachment.update(bob_mesh(self, item))
                lattice_slots.add(slot)
            elif name == "torso":
                tunic, plate = torso_meshes(self, item)
                attachment.update(tunic)
                slots["breastplate"] = {"name": "breastplate", "bone": bone, "attachment": "bronze"}
                skin["breastplate"] = {"bronze": {"image": texture.as_posix(), **plate}}
                lattice_slots.update((slot, "breastplate"))
            elif "shaftAngle" in item and bone == "hand_l":
                glove, pads = receiving_glove(self, item)
                attachment.update(glove)
                wrap[state] = pads
                lattice_slots.add(name)
            elif "gripAngle" in item:
                attachment.update(wrapped_glove(self, item))
                lattice_slots.add(name)
            elif flexible:
                if texels != 1:
                    raise ValueError(f"Weighted mesh {name} must be registered at canvas density")
                weights, cell, radius = flexible
                lattice_slots.add(slot)
                max_lattice_triangles = max(max_lattice_triangles, 2 * math.ceil(w/cell) * math.ceil(h/cell))
                attachment.update(type="mesh", generator={
                    "kind": "segments",
                    "anchor": [pix - x, piy - y],
                    "cell": cell,
                    "bones": weights,
                    "falloff": {"power": 4, "radius": radius, "maxBones": 3, "minWeight": 0.015},
                })
            else:
                # The in-between glove drawings lie horizontally on their
                # sheet. Register them about the wrist without resampling.
                angle = item.get("restAngle", 0) - self.rotation[bone]
                cx, cy = rotate(x + w / 2 - pix, piy - y - h / 2, angle)
                attachment.update(x=round(cx, 7), y=round(cy, 7))
                if angle:
                    attachment["rotation"] = round(shortest(angle), 7)
                if texels != 1:
                    attachment.update(scaleX=1 / texels, scaleY=1 / texels)
            skin[slot][state] = attachment
            if slot == "eyes" and state == "neutral":
                skin[slot]["blinking"] = blink_mesh(self, item)
                lattice_slots.add(slot)
        far_arm = next(part for part in self.parts if part["name"] == "forearm_l")
        skin["forearm_l"]["grasp"] = cuff_attachment(self, far_arm)
        lattice_slots.add("forearm_l")
        skin["hand_l"]["grip"], wrap["grip"] = far_grip(self)
        # The merchant props her chin with the loose turning fist. Reuse the
        # drawing without the combat mesh that follows the broom.
        fist = skin["hand_r"]["turn"]["image"]
        skin["hand_r"]["chin"] = {"image": fist, "x": 31, "y": 3, "rotation": 33,
                                  "scaleX": .94, "scaleY": .94}
        weapon = next(part for part in self.parts if part["name"] == "weapon")
        shaft, front, back = weapon_sections(self, skin["weapon"]["weapon"]["image"], weapon["rect"])
        if any(slot["attachment"] is None for slot in slots.values()):
            raise ValueError("A feature slot lacks a neutral setup drawing")
        slots["wrap_l"] = {"name": "wrap_l", "bone": "hand_l", "attachment": None}
        skin["wrap_l"] = wrap
        lattice_slots.update("wrap_" + state for state in wrap)
        skin["weapon"]["shaft"] = shaft
        lattice_slots.add("weapon")
        for slot, state, projection in (("weapon_head_front", "front", front), ("weapon_head", "flip", back)):
            slots[slot] = {"name": slot, "bone": "blade_roll", "attachment": None}
            skin[slot] = {state: projection}
            lattice_slots.add(slot)
        face_light, glow = blade_light(self, weapon["rect"])
        for slot, blend, mesh in (("blade_face", "normal", face_light), ("blade_glow", "additive", glow)):
            slots[slot] = {"name": slot, "bone": "blade_roll", "attachment": None, "blend": blend}
            skin[slot] = {slot: mesh}
            lattice_slots.add(slot)
        for side in ("r", "l"):
            arm, lip = "forearm_" + side, "cuff_lip_" + side
            forearm = next(item for item in self.parts if item["name"] == arm)
            slots[lip] = {"name": lip, "bone": arm, "attachment": None}
            skin[lip] = {"lip": cuff_lip(self, forearm)}
            lattice_slots.add(lip)
        for layer, blend in (("sigil_outer", "normal"), ("sigil_inner", "normal"), ("sigil_core", "additive")):
            slots[layer] = {"name": layer, "bone": layer, "attachment": None, "blend": blend}
            skin[layer] = {layer: {"image": f"{layer}.png", "x": 0, "y": 0}}
        # Both actions need a contact accent. Guard uses the point of the
        # short ivory stroke in this slot, with its own pivot on the wood.
        skin["sigil_inner"]["staff_impact"] = {"image": "staff_impact.png", "x": 85, "y": 33}
        for spark in SPARKS:
            slots[spark] = {"name": spark, "bone": spark, "attachment": None, "blend": "additive"}
            skin[spark] = {"glint": {"image": "sigil_core.png", "x": 0, "y": 0}}
        # Stretch the linear stroke backwards from its point. The slashes
        # have a curved brush and a separate fan of travelling fragments.
        for layer, blend, x_off in (("thrust_streak", "normal", -238), ("thrust_flash", "additive", 30),
                                    ("cut_flash", "normal", 0)):
            slots[layer] = {"name": layer, "bone": layer, "attachment": None, "blend": blend}
            skin[layer] = {layer: {"image": f"{layer}.png", "x": x_off, "y": 0}}
        slots["cut_arc"] = {"name": "cut_arc", "bone": "cut_arc", "attachment": None}
        skin["cut_arc"] = {"cut_light": cut_light()}
        lattice_slots.add("cut_arc")
        rig = {
            "spec": "rigc-rig/1", "name": "realta", "images": "parts",
            "skeleton": {"x": -self.width / 2, "y": 0, "width": self.width, "height": self.height},
            "bones": self.bone_entries(), "slots": [slots[n] for n in slot_order(slots)], "skins": {"default": skin},
        }
        if lattice_slots:
            rig["invariants"] = {"meshSlots": len(lattice_slots), "meshTriangles": max_lattice_triangles}
        return rig


def channel(name, prop, entries, *, slot=False):
    """Keys are authored in seconds, with explicit outgoing curves for interpolated values."""
    keys = []
    for i, entry in enumerate(entries):
        t, v = entry[:2]
        if not slot and isinstance(v, (float, int)):
            v = [v]
        key = {"t": t, "v": v}
        if prop != "attachment" and i < len(entries) - 1:
            key["ease"] = entry[2] if len(entry) == 3 else "ease"
        keys.append(key)
    return {"slot" if slot else "bone": name, "property": prop, "keys": keys}


def face(eyes, mouth=None):
    mouth = eyes if mouth is None else mouth
    return [
        channel(name, "attachment", [(max(0, time - 0.000001), state) for time, state in keys], slot=True)
        for name, keys in zip(("eyes", "mouth"), (eyes, mouth))
    ]


def spark_tracks(anchor, arcs, rise=.20):
    """Let the highlights drift away from the gesture in Spine coordinates."""
    x, y = anchor
    tracks = []
    for spark, (start, end, size, origin, destination) in zip(SPARKS, arcs, strict=True):
        peak = start + rise * (end - start)
        tracks.extend([
            channel(spark, "attachment", [(0, None), (start, "glint"), (end, None)], slot=True),
            channel(spark, "alpha", [(0, [0]), (start, [0]), (peak, [.94]), (end, [0])], slot=True),
            channel(spark, "translate", [(start, (x + origin[0], y + origin[1]), "catch"),
                                         (end, (x + destination[0], y + destination[1]))]),
            channel(spark, "scale", [(start, [.04, .04]), (peak, [size * .65, size]),
                                     (end, [.02, .02])]),
        ])
    return tracks


def weapon_flip_tracks(flip_time, return_time):
    # Never interpolate through zero area. Exchange the two projections at
    # minimum width, keeping the shaft, knot and both grips at full size.
    start, end = flip_time - .045, return_time + .055
    # At combat scale the broadest part of the blade is still about two
    # pixels across at the turn. Keep the tip close to the projected axis.
    edge = [1, .105]
    return [
        channel("weapon", "attachment", [(0, "weapon"), (start, "shaft"), (end, "weapon")], slot=True),
        channel("weapon_head_front", "attachment", [(0, None), (start, "front"), (flip_time, None),
                                                    (return_time, "front"), (end, None)], slot=True),
        channel("weapon_head", "attachment", [(0, None), (flip_time, "flip"), (return_time, None)], slot=True),
        channel("blade_roll", "scale", [(0, [1, 1]), (start, [1, 1]), (flip_time, edge),
                                        (flip_time + .045, [1, 1]), (return_time - .055, [1, 1]),
                                        (return_time, edge), (end, [1, 1])]),
    ]


def joint_probe(canvas):
    # The separated extrema show the raised arm on its own, then the bent
    # leg on its own, then the prop against the coat without a compensating camera.
    poses = {
        "upper_arm_r": [-22, -8, -16], "forearm_r": [-30, -9, -24],
        "hand_r": [8, 4, 13], "shaft_axis": [24, 7, -34],
        "upper_arm_l": [18, 0, 12], "forearm_l": [24, 0, 17],
        "thigh_r": [0, 18, 0], "shin_r": [0, -36, 0], "foot_r": [0, 10, 0],
        "thigh_l": [0, 0, 14], "shin_l": [0, 0, -28], "foot_l": [0, 0, 8],
        "chest": [2, -1, -4], "head": [-4, 4, 5],
        "hat": [-1, 1, -2], "hat_tip": [-3, 2, 4],
        "hair_r": [-3, 4, 3], "hair_l": [2, -3, -4],
        "coat_r": [1, -4, 2], "coat_l": [-1, 3, -4], "coat_back": [0, 2, -2],
        "ribbon": [-2, 3, 5], "ribbon_long": [-5, 3, 9], "ribbon_short": [-4, 4, 12],
    }
    missing = sorted(set(poses) - canvas.bones.keys())
    if missing:
        raise ValueError(f"Probe uses these anatomy roles: {missing}")
    from kinematics import Pose
    from sampling import bake, sample_times
    beats = (0, .5, 1, 1.5, 2)
    times = sample_times(2, 96, beats)
    samples = []
    for t in times:
        segment = min(3, int(t * 2))
        u = t * 2 - segment
        weight = u * u * (3 - 2 * u)
        pose = Pose(canvas)
        for name, positions in poses.items():
            angles = (0, *positions, 0)
            pose.angles[name] = angles[segment] + weight * (angles[segment+1] - angles[segment])
        samples.append(support_garment(pose))
    tracks = bake(times, samples, beats)
    return {"duration": 2, "loop": False, "tracks": tracks}


def motion(clips):
    return {"spec": "rigc-motion/1", "archetype": "realta", "cut": "realta", "easings": EASINGS, "animations": clips}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layout", type=Path)
    parser.add_argument("--images", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    layout = json.loads(args.layout.read_text(encoding="utf-8-sig"))
    canvas = CanvasRig(layout)
    args.out.mkdir(parents=True, exist_ok=True)
    save_json(args.out / "realta.rig.json", canvas.build(args.images))
    save_json(args.out / "probe.motion.json", motion({"joint_probe": joint_probe(canvas)}))
