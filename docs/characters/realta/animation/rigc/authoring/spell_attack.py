"""Draw the spell across the steel, catch the shaft and commit to a two-handed cut."""

import numpy as np

from attacks import Attack, IMPACT, RELEASE, light
from author_rig import FAR_HAND_ROLL, SPARKS, channel, spark_tracks
from kinematics import add, delta, heading, turn
from sampling import Phrasing, mix, smooth


GRIP = .414

# Keep the step low and settle the forward foot before the bright arc.
# A little travel after contact lets the silhouette settle without freezing.
#    time    hip x, y    torso, head    grip x, y, turn    lead x, lift, turn    rear x, lift, turn
SWEEP = (
    (0.000,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0),
    (0.045,    6,    7,   -3,    3,   -9,  -25,    8,    0,    0,    0,    0,    0,    0),
    (0.085,    9,   17,   -4,    3,  -32,  -36,    9,    0,    0,    0,    0,    0,    0),
    (0.125,    2,   45,   -6,    1,   43,   53,  -46,    0,    0,    0,    0,    0,    0),
    (0.160,    1,   60,   -7,    0,  183,   99,  -96,    0,    0,    0,    0,    0,    0),
    (0.192,   -4,   67,   -9,    0,  228,  128, -100,    0,    0,    0,    0,    0,    0),
    (0.220,  -14,   83,   -8,    0,  197,  130, -101,    0,    0,    0,    0,    0,    0),
    (0.262,  -67,  118,   -4,    0,  110,  135, -100,    0,    0,    0,    0,    0,    0),
    (0.304, -127,  159,    6,   -6,    7,  137,  -99,   -6,   14,   -4,    0,    0,    0),
    (0.324, -129,  163,    9,   -9,  -11,  137,  -98,   -2,   36,   -8,    0,    0,    0),
    (0.350,  -86,  161,   13,  -11,   91,  127,  -95,   56,   67,   -9,    0,    0,    0),
    (0.374,  -12,  151,   16,  -13,  251,   65,  -83,  180,   70,   -5,    0,    0,    0),
    (0.398,   62,  142,   17,  -15,  410,  -27,  -68,  280,   51,   -3,    0,    0,   -2),
    (0.414,   99,  137,   16,  -15,  493,  -56,  -57,  322,   31,   -2,    0,    0,   -3),
    (0.435,  146,  133,   14,  -13,  551,  -69,  -50,  356,    9,    0,    0,    0,   -5),
    (0.452,  179,  133,   10,   -8,  594,  -70,  -49,  360,    0,    0,    0,    0,   -8),
    (0.468,  211,  137,    3,   -3,  642,  -63,  -52,  360,    0,    0,    2,    0,  -11),
    (0.482,  242,  145,   -7,    4,  702,  -33,  -59,  360,    0,    0,    8,    0,  -16),
    (0.497,  277,  158,  -22,   14,  779,    9,  -70,  360,    0,    0,   20,    0,  -21),
    (0.512,  309,  172,  -33,   21,  845,   55,  -88,  360,    0,    0,   37,    0,  -27),
    (0.527,  334,  185,  -40,   26,  890,  110, -109,  360,    0,    0,   56,    0,  -31),
    (0.540,  346,  194,  -43,   28,  897,  166, -124,  360,    0,    0,   69,    0,  -33),
    (0.560,  354,  203,  -44,   28,  895,  174, -125,  360,    0,    0,   75,    0,  -33),
    (0.595,  357,  207,  -43,   28,  890,  186, -126,  360,    0,    0,   80,    0,  -31),
    (0.633,  355,  207,  -42,   28,  883,  193, -127,  360,    0,    0,   80,    0,  -28),
    (0.667,  344,  202,  -38,   24,  842,  192, -127,  360,    0,    0,   75,    0,  -22),
    (0.705,  278,  173,  -26,   15,  617,  173, -121,  360,    0,    0,   50,    4,  -10),
    (0.747,  157,  110,  -11,    6,  386,  120,  -96,  331,   54,   -4,   16,    5,   -5),
    (0.795,   48,   62,    5,   -5,  188,  139,  -61,  231,   91,   -8,    0,    0,    0),
    (0.846,  -22,   56,    8,   -6,   42,   66,  -24,   85,   70,   -6,    0,    0,    0),
    (0.890,  -34,   73,    1,    0,  -31,   38,    4,    0,    0,    0,    0,    0,    0),
    (0.933,  -15,   40,   -4,    3,  -26,   16,    7,    0,    0,    0,    0,    0,    0),
    (0.992,    3,    6,    1,   -1,    0,   -6,    2,    0,    0,    0,    0,    0,    0),
    (1.050,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0),
)


class SpellAttack(Attack):
    # Keep the face clear as the blade passes it on the way up and back.
    order = ((.110, "tucked"), (.330, "behind_head"), (.409, "tucked"),
             (.775, "behind_head"), (.895, None))
    eyes = [(0, "neutral"), (.098, "closed"), (.274, "attack"), (.804, "neutral")]

    flare = {
        "spell": Phrasing([.19, .26, .31, .356, .396, .425, .451, .478, .5, .54, .593, .624, .671, .705, .747, .795, .846],
            knee=[85, 147, 225, 242, 258, 299, 336, 350, 325, 267, 260, 247, 250, 262, 240, 198, 118],
            rise=[-66, -115, -177, -169, -166, -165, -162, -162, -171, -179, -175, -184, -179, -170, -160, -127, -79],
            fall=[-47, -69, -100, -116, -115, -114, -110, -112, -107, -115, -109, -115, -116, -132, -114, -98, -65]),
    }

    # The left wrist travels relative to the shoulder until the hand closes.
    offhand = Phrasing(
        [0, .064, .105, .142, .177, .207, .234, .266, .299, .328, .362, .388, GRIP, RELEASE, .749, .79, .88, .96, 1.05],
        x=   [118, 120, 140, 149, 132, 106, 120, 171, 240, 237, 223, 173, 129, 174, 213, 191, 112, 103, 118],
        y=   [255, 186, 113,  54,  26,  34,  33,   2, -59, -99, -39,  18, -41,  46,  87, 144, 211, 243, 255],
        palm=[  0,  27,  68,  85,  57,  30,  31,  39,  50,  71,  63, 104, 149,  72,  63,  48,   1,  -5,   0],
    )

    # Fade the sweep before the slowing tip shortens it to a dot.
    downstroke = [(.475, 0), (.489, .22), (.507, .68), (IMPACT, .98), (.564, .83), (.589, .36), (.609, 0)]
    flash_alpha = [(IMPACT, 1), (.557, .94), (.589, .49), (.608, .08), (.62, 0)]

    # The spark and the front of the blue wash share a clock. The coordinates
    # follow the reversed blade in the painting, from ferrule to tip.
    trace = Phrasing(
        [.178, .192, .218, .251, .275, .302, .316],
        x=[372, 372, 370, 352, 302, 258, 238],
        y=[451, 430, 370, 282, 192, 142, 122],
        unlit=[.88, .82, .73, .46, .21, .07, 0],
    )

    def __init__(self, actor):
        super().__init__(actor, "spell", SWEEP)

    def arms(self, p, t, k):
        # The rear hand finishes sliding before the front hand grips the wood.
        slide = .60 * smooth((t - .316) / (GRIP - .316)) * (1 - smooth((t - RELEASE) / .146))
        self.weapon_arm(p, t, k, slide)
        s = self.offhand.at(t)
        weight = smooth((t - .375) / (GRIP - .375)) * (1 - smooth((t - RELEASE - .014) / .07))
        direction = mix(s["palm"], k["shaft"] + FAR_HAND_ROLL, weight)
        free = add(p.frame("upper_arm_l")[0], (s["x"], s["y"]))
        mark = p.transform("weapon", self.actor.front_grip)
        offset = turn((self.canvas.palm_reach, 0), self.canvas.rotation["hand_l"] + direction)
        target = delta(mark, offset)
        wrist = tuple(mix(start, end, weight) for start, end in zip(free, target))
        # Round the transition out of the casting pose, ending the arc before contact.
        arc = smooth((t - .341) / .040) * (1 - smooth((t - .381) / .031))
        dx, dy = delta(wrist, self.bones["hand_l"]["pivot"])
        self.actor.free_hand(p, dx - 4 * arc, dy - 68 * arc, direction)
        p.angles["fingers_l"] = 12 * weight

    def follow(self, p, t, k):
        super().follow(p, t, k)
        # The ribbon lifts clear of the eyes as the pole comes up.
        flick = smooth((t - .339) / .055) * (1 - smooth((t - .397) / .049))
        wind = smooth((t - .346) / .078) * (1 - smooth((t - .462) / .079))
        p.angles["ribbon"] -= 32 * wind + 15 * flick
        p.angles["ribbon_long"] -= 9 * wind + 5 * flick
        # Secondary motion carries past the sharp deceleration of the hands.
        after = smooth((t - .480) / .060) * (1 - smooth((t - .559) / .093))
        p.angles["hair_r"] -= 5 * after
        p.angles["hat_tip"] -= 9 * after
        p.angles["ribbon_long_tip"] += 11 * after
        # Let the knot pass beneath the chin as the hand draws the shaft back.
        drop = smooth((t - .729) / .074) * (1 - smooth((t - .824) / .080))
        p.angles["ribbon"] += 22 * drop
        p.angles["ribbon_long"] += 6 * drop

    def drape(self, p, t, k):
        super().drape(p, t, k)
        # Leave the near boot visible under the hem at the lowest pose.
        lift = smooth((t - .438) / .101) * (1 - smooth((t - .565) / .124))
        for bone, dx, dy in (("skirt_hem_r", 44, 24), ("coat_r", 20, 18)):
            p.angles[bone] *= 1 - .70 * lift
            x, y = p.moves[bone]
            p.moves[bone] = (x - dx * lift, y - dy * lift)

    def offhand_tracks(self):
        return [
            channel("hand_l", "attachment", [(0, "hand_l"), (.064, "loosen"), (.10, "gather"),
                    (.124, "casting"), (.337, "gather"), (.38, "catch"), (GRIP, "grip"),
                    (RELEASE, "catch"), (.779, "hand_l")], slot=True),
            channel("cuff_lip_l", "attachment", [(0, None), (.064, "lip"), (GRIP, None), (RELEASE, "lip"), (.779, None)], slot=True),
            channel("wrap_l", "attachment", [(0, None), (.41, "catch"), (GRIP, "grip"),
                    (RELEASE, "catch"), (.719, None)], slot=True),
        ]

    # Hold the contact flare back until the rapidly falling tip reaches it.
    slash_flash = Phrasing(
        [.5, .53, .54, .555, .574, .60, .638, .66],
        size=[.01, .01, 1.48, 1.36, 1.09, .68, .15, .01],
        glow=[.01, .01, 1.13, .94, .58, .31, .07, .01],
    )

    def deformations(self, trail):
        yield from super().deformations(trail)
        for layer in ("blade_face", "blade_glow"):
            yield layer, layer, self.infuse(layer)

    def infuse(self, layer):
        # blade_light maps the facets along U and the ridge light along V.
        # Slide each row along its own painted contour so the advancing edge
        # leaves the untouched tip and the bronze socket visible.
        mesh = self.actor.rig["skins"]["default"][layer][layer]
        u, v = np.asarray(mesh["uvs"]).reshape(-1, 2).T
        along, across = (u, v) if layer == "blade_face" else (v, u)
        depth = (along - along.min()) / np.ptp(along)
        rest = np.array([(p["x"], p["y"]) for p, in mesh["weights"]])
        rows = []
        for band in np.unique(across):
            indices = np.flatnonzero(across == band)
            rows.append(indices[np.argsort(depth[indices])])

        keys = []
        for t in self.trace.times:
            start = self.trace.at(t)["unlit"]
            target = start + depth * (1 - start)
            moved = rest.copy()
            for row in rows:
                for axis in (0, 1):
                    moved[row, axis] = np.interp(target[row], depth[row], rest[row, axis])
            keys.append({"t": t, "vertices": np.round((moved - rest).ravel(), 4).tolist()})
        return keys

    def slash_light(self, times, poses):
        # The same brush carries the spell to the steel and later follows
        # the downswing. The two strokes never share a visible frame.
        tracks, trail = super().slash_light(times, poses, [
            (.164, 0), (.19, .85), (.24, .96), (.30, .91), (.336, 0),
        ])
        strip = self.actor.rig["skins"]["default"]["cut_arc"]["cut_light"]
        rest = np.array([(p["x"], p["y"]) for p, in strip["weights"]])
        u, v = np.asarray(strip["uvs"]).reshape(-1, 2).T
        pivot = self.bones["cut_arc"]["pivot"]
        thread = []
        for t, p in zip(times, poses):
            active = smooth((t - .08) / .04) * (1 - smooth((t - .365) / .085))
            if not active:
                continue
            finger = p.transform("hand_l", self.actor.casting_fingertip)
            stroke = self.trace.at(t)
            ridge = p.transform("weapon", (stroke["x"], stroke["y"]))
            chord = np.subtract(ridge, finger)
            point = finger + chord * smooth((t - .16) / .044)
            p.place("sigil_root", point)
            p.moves["sigil_root"] = tuple(value * active for value in p.moves["sigil_root"])
            p.scales["sigil_core"] = (.67, .93)
            p.angles["sigil_core"] = -330 * (t - .16) * active
            p.place("thrust_flash", finger)
            p.scales["thrust_flash"] = (.38, .39)
            p.orient("thrust_flash", heading(chord))

            if .155 < t < .344:
                # Bow the filament across the gap and reverse the bend as
                # the fingers lift. The endpoints stay on the hand and edge.
                normal = np.array([-chord[1], chord[0]])
                bend = -.42 + .64 * smooth((t - .184) / .128)
                offset = 4 * u * (1 - u) * bend + .211 * (2 * v - 1)
                ribbon = finger + np.outer(u, chord) + np.outer(offset, normal)
                local = (ribbon - pivot) * [1, -1]
                thread.append({"t": t, "vertices": np.round((local - rest).ravel(), 4).tolist()})

        tracks += light("sigil_core", "sigil_core", [
            (.125, 0), (.164, 1), (.206, 1), (.24, .84), (.314, 1), (.36, 0),
        ])
        tracks += light("thrust_flash", "thrust_flash", [
            (.139, 0), (.172, .69), (.283, .94), (.323, .43), (.341, 0),
        ])
        # The steel heats from cobalt to blue before the downswing. The
        # ridge peaks at contact and cools first, leaving a darker afterglow.
        for layer, colors in (
            ("blade_face", [
                (.186, [.02, .16, 1, 0]), (.212, [.03, .22, 1, .70]),
                (.396, [.06, .27, 1, .76]), (.475, [.06, .30, 1, .78]),
                (IMPACT, [.12, .42, 1, .86]), (.59, [.04, .30, 1, .80]),
                (.67, [.03, .22, 1, .60]), (.76, [.02, .14, 1, 0]),
            ]),
            ("blade_glow", [
                (.193, [.05, .21, 1, 0]), (.23, [.38, .56, 1, .78]),
                (.406, [.94, .72, 1, 1]), (.47, [.85, .69, 1, .97]),
                (IMPACT, [1, .85, 1, 1]), (.572, [.94, .79, 1, .98]),
                (.625, [.42, .54, 1, .68]), (.723, [.05, .30, 1, 0]),
            ]),
        ):
            tracks.append(channel(layer, "attachment", [(0, None), (colors[0][0], layer),
                                                        (colors[-1][0], None)], slot=True))
            tracks.append(channel(layer, "rgba", colors, slot=True))
        # Sparks detach at the point of contact while the steel pulls back.
        hit = poses[times.index(IMPACT)].transform("weapon", self.tip)
        origin = self.bones[SPARKS[0]]["pivot"]
        tracks += spark_tracks((hit[0] - origin[0], origin[1] - hit[1]), [
            (IMPACT, .718, .28, (-19, 28), (-178, 235)),
            (IMPACT, .681, .23, (18, 14), (180, 138)),
            (.548, .694, .19, (4, -21), (79, -138)),
        ])
        return tracks, thread + trail
