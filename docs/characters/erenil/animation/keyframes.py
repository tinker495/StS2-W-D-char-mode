"""Source-pixel channels shared by Erenil's combat and selection drawings."""

from math import acos, atan2, cos, degrees, hypot, radians, sin
from scipy.interpolate import PchipInterpolator

from rig import HOLDS, JOINTS, channel

GRIPS = {"loose": ("hand_r", "fingers_r"), "tight": ("clench_r", "knuckles_r"),
         "oath": ("pledge_r", "thumb_r")}


def outfit(name, pairs):
    return channel(name, "attachment", pairs, slot=True)


def grasp(*changes):
    # The back and front of the hand straddle the independent weapon slot.
    # The fingers stay on the palm. The hilt swivels between them, so the
    # drawing changes once, halfway through the turn.
    tracks = [outfit(slot, [(0, GRIPS["loose"][i])] + [(t, GRIPS[name][i]) for t, name in changes])
              for i, slot in enumerate(("hand_r", "fingers_r"))]
    views, angles, width = [(0, "silver")], [(0, 0, "stepped")], [(0, [1, 1])]
    for t, pose in changes:
        region, tilt = HOLDS.get(pose, ("silver", 0))
        views.append((t, region))
        angles.append((t, -tilt, "stepped"))
        # The basket passes edge-on as it shows its other side.
        width += [(t - .03, [1, 1]), (t, [1, .5]), (t + .03, [1, 1])]
    tracks += [outfit("weapon", views), channel("turn_face", "rotate", angles),
               channel("turn_axis", "scale", width)]
    return tracks


def offering(times, weights):
    # Independent of grip rotation so a parry cannot trigger a rite.
    return channel("offering", "translate", [(t, [amount, 0])
                                             for t, amount in zip(times, weights, strict=True)])


def gesture(*changes):
    return outfit("hand_l", [(0, "hand_l")] + list(changes))


def blink(*times, resting=None, hold=None):
    keys = [(0, resting)]
    for shut, open_at in times:
        keys.extend([(shut, "eyes_closed"), (open_at, resting)])
    if hold:
        keys.append((hold, resting))
    return outfit("eyes", keys)


def accent(name, start, peak, end, origin, tail, size, tilt=0, opacity=.95):
    w, h = size
    return [
        outfit(name, [(0, None), (start, "glint"), (end, None)]),
        channel(name, "translate", [(start, origin, "hit"), (end, tail)]),
        channel(name, "rotate", [(start, tilt), (end, tilt + 19)]),
        channel(name, "scale", [(start, [.03, .03], "hit"), (peak, [w, h]), (end, [.02, .02])]),
        channel(name, "alpha", [(0, [0]), (start, [0]), (peak, [opacity]), (end, [0])], slot=True)
    ]


def two_bones(side, dx, dy, shift=(0, 0, 0)):
    # Both knees flex towards the opponent. Only the collapse releases the soles.
    thigh, shin, foot = ("thigh_" + side, "shin_" + side, "foot_" + side)
    _, x, y = JOINTS[thigh]
    _, kx, ky = JOINTS[shin]
    _, ax, ay = JOINTS[foot]
    thigh_len, shin_len = hypot(kx - x, ky - y), hypot(ax - kx, ay - ky)
    sx, sy, roll = shift
    tx, ty = ax + sx - x - dx, y + dy - ay - sy
    d = hypot(tx, ty)
    front = atan2(ty, tx) + acos(min(1, (thigh_len**2 + d*d - shin_len**2) / (2 * thigh_len * d)))
    back = front - acos(min(1, (d*d - thigh_len**2 - shin_len**2) / (2 * thigh_len * shin_len)))
    a, b = degrees(front - atan2(y - ky, kx - x)), degrees(back - atan2(ky - ay, ax - kx))
    # A sleeve of trouser fabric runs continuously over the knee. Give its
    # crease half the bend so the inside of a deep flexion stays on the surface.
    return {thigh: a, shin: b - a, "knee_" + side: (b - a) * .5, foot: roll - b}


def legs(beats, switch=None, steps=None):
    # Positive depth lowers the character. Interpolate the hips first, solve
    # at 60 Hz and retain intermediate keys whenever the ankle arc would drift.
    curve = PchipInterpolator([beat[0] for beat in beats], [beat[1:] for beat in beats])
    times = sorted({t for t, *_ in beats} | {n / 60 for n in range(int(beats[-1][0] * 60))})
    soles = {side: PchipInterpolator([p[0] for p in path], [p[1:] for p in path])
             for side, path in (steps or {}).items()}
    poses = {}
    for t in times:
        x, y = (float(v) for v in curve(t))
        poses[t] = {"hips": [x, -y]}
        if switch is None or t < switch:
            for side in ("r", "l"):
                shift = soles[side](t) if side in soles else (0, 0, 0)
                for bone, angle in two_bones(side, x, y, shift).items():
                    poses[t][bone] = [angle]
            if switch is None:
                # The far knee presses into the cloth. Only the convex part
                # follows its travel. The waist never leaves the hip.
                a = radians(poses[t]["thigh_l"][0])
                _, x0, y0 = JOINTS["thigh_l"]
                _, x1, y1 = JOINTS["shin_l"]
                advance = (x1 - x0) * (cos(a) - 1) + (y1 - y0) * sin(a)
                lift = (x1 - x0) * sin(a) + (y1 - y0) * (1 - cos(a))
                poses[t]["drape_l"] = [.84 * max(0, advance), .61 * max(0, lift)]
        if switch is not None and t >= switch:
            # The underside of the folded costume settles on the same ground line.
            poses[t]["folded"] = [1 - .0005 * (452 - y), (851 - y) / 399]
    tracks = []
    for name in dict.fromkeys(bone for pose in poses.values() for bone in pose):
        prop = {"hips": "translate", "drape_l": "translate", "folded": "scale"}.get(name, "rotate")
        series = [(t, p[name]) for t, p in poses.items() if name in p]
        error = {"translate": .07, "rotate": .014, "scale": .0003}[prop]
        reduced = simplify(series, error)
        tracks.append(channel(name, prop, reduced, easing=None))
    return tracks


def simplify(series, error):
    if len(series) <= 2:
        return series
    start, first = series[0]
    end, last = series[-1]
    peak, split = 0, 0
    for i, (t, values) in enumerate(series[1:-1], 1):
        w = (t - start) / (end - start)
        delta = max(abs(v - x - (y - x) * w) for v, x, y in zip(values, first, last))
        if delta > peak:
            peak, split = delta, i
    if peak <= error:
        return [series[0], series[-1]]
    return simplify(series[:split + 1], error)[:-1] + simplify(series[split:], error)


def rotate(times, **bones):
    return [channel(name, "rotate", list(zip(times, values, strict=True)))
            for name, values in bones.items()]


def sword_arm(*poses):
    # The forearm leads on the way up. Roll the wrist back before lowering
    # the elbow so the full-length blade follows one arc above the soles.
    t, shoulder, elbow, wrist, turn = zip(*poses, strict=True)
    # Before the hand closes, a reverse roll belongs to the wrist.
    # Turning just the fingers here opens the join against the palm.
    hand = [angle + min(roll, 0) for angle, roll in zip(wrist, turn, strict=True)]
    return rotate(t, upper_arm_r=shoulder, forearm_r=elbow, hand_r=hand, carry=[max(0, v) for v in turn])


def blood_mass(beats):
    # The lower rim has its own weight and trails a reversal of the wrist.
    return [
        channel("orb", "translate", [(t, [dx, dy]) for t, dx, dy, *_ in beats]),
        channel("orb", "scale", [(t, [sx, sy]) for t, _, _, sx, sy, _ in beats]),
        channel("meniscus", "rotate", [(t, degrees(atan2(lag, 132))) for t, *_, lag in beats]),
        # Opposing compression keeps the mass round while the lower bead
        # settles. The reflection stays on the dome, close to the pivot.
        channel("upper_pool", "scale", [(t, [1 + .002 * lag, 1 - .003 * lag])
                                        for t, *_, lag in beats]),
        channel("lower_pool", "scale", [(t, [1 - .003 * lag, 1 + .004 * lag])
                                        for t, *_, lag in beats]),
    ]


def effect(name, image, keys, *, turns=None, opacity=None, ease="smooth"):
    # Each key describes a local position and the two principal radii.
    start, end = keys[0][0], keys[-1][0]
    tracks = [
        outfit(name, [(0, None), (start, image), (end, None)]),
        channel(name, "translate", [(t, [x, y]) for t, x, y, *_ in keys], easing=ease),
        channel(name, "scale", [(t, [w, h]) for t, _, _, w, h in keys]),
    ]
    if turns:
        tracks.append(channel(name, "rotate", turns))
    if opacity:
        tracks.append(channel(name, "alpha", opacity, slot=True))
    return tracks


def beads(name, *keys):
    return effect(name, "bead", [(t, x, y, size, size) for t, x, y, size in keys])



def clip(duration, tracks, *, loop=False, event=None):
    data = {"duration": duration, "loop": loop, "tracks": tracks}
    if event:
        data["events"] = [{"name": event[0], "t": event[1]}]
    return data


def ease_turns(spec):
    # A row of intermediate poses should not introduce a stop at every drawing.
    # Preserve the tangent of each turning joint until its actual extremum.
    for action in spec["animations"].values():
        for track in action["tracks"]:
            if track["property"] != "rotate":
                continue
            keys = track["keys"]
            if len(keys) < 3 or any(k.get("ease") != "smooth" for k in keys[:-1]):
                continue
            times = [k["t"] for k in keys]
            angles = [k["v"][0] for k in keys]
            velocity = PchipInterpolator(times, angles).derivative()(times)
            velocity[0] = velocity[-1] = 0
            for i, key in enumerate(keys[:-1]):
                distance = angles[i + 1] - angles[i]
                if not distance:
                    continue
                third = (times[i + 1] - times[i]) / (3 * distance)
                a = round(velocity[i] * third, 3)
                b = round(1 - velocity[i + 1] * third, 3)
                label = f"arc_{round(a * 1000)}_{round(b * 1000)}"
                spec["easings"][label] = [.333333, a, .666667, b]
                key["ease"] = label
        # Duplicate the time and interpolation, including offsets on idle.
        # These helper rotations also stay halfway through native animation mixes.
        for track in list(action["tracks"]):
            if track.get("bone") in ("forearm_r", "forearm_l") and track["property"] == "rotate":
                keys = [dict(key, v=[key["v"][0] / 2]) for key in track["keys"]]
                action["tracks"].append(dict(track, bone="elbow_" + track["bone"][-1], keys=keys))
    return spec


def follow(times, offsets=None, **bones):
    # Phase offsets are zero at the seam, so the loose ends finish before idle.
    offsets = offsets or {}
    return [channel(name, "rotate", [
                (round(t + (offsets.get(name, 0) if 0 < i < len(times)-1 else 0), 5), angle)
                for i, (t, angle) in enumerate(zip(times, values, strict=True))])
            for name, values in bones.items()]


CLOTH_LAG = {"hair_mid": .038, "hair_tail": .086, "braid": .024, "braid_tip": .067,
             "hem_r": .062, "hem_l": .032, "cords": .012, "tassels": .065}
