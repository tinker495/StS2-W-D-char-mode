"""Realta's one-handed releases, edge paths and recoil on catching the returning broom."""

import math

import numpy as np

from attacks import Attack, DURATION, FRONT_TIP, IMPACT, REVERSED_TIP, light
from author_rig import channel, face, spark_tracks, weapon_flip_tracks
from kinematics import add, delta, turn
from sampling import Phrasing, bake, mix, sample_times, smooth


RELEASE = .34
DRIVE = .592
PASS = .663
CATCH = .84
HIT_POINT = (2316, 856)
# The blade is asymmetric. Use a point on the sharpened crescent a little way
# back from the piercing tip so there is steel on both sides of the contact.
FRONT_EDGE = (271, 236)
BACK_EDGE = (332.08, 227.29)

# Same painting coordinates and sole contacts as attacks.CHANNELS. Here the
# grip keys continue to describe the empty palm while the prop is in flight.
# The rear ankle moves around the same point on the boot as the heel lifts.
#    t     hip x,y   lean head  grip x,y   shaft  lead x,lift,turn  rear x,lift,turn
STRAIGHT = (
    (0,       0,   0,    0,   0,    0,   0,    0,    0,   0,   0,    0,   0,   0),
    (.059,   11,   9,   -5,   3,  -17, -39,   10,    0,   0,   0,    0,   0,   0),
    (.113,  -18,  24,    6,  -5,  -60,  -1,  -36,    0,   0,   0,    0,   0,   0),
    (.168,  -68,  55,   14, -10,   -6,  60,  -85,   -8,  43, -11,    0,   0,   0),
    (.214, -100,  78,   18, -12,   72,  67,  -96,  -24, 121, -21,    0,   0,   0),
    (.247,  -86,  85,   10,  -7,   96,  85,  -98,   19, 146, -16,    0,   0,   0),
    (.278,   -6,  97,  -12,   6,  256,  98,  -94,  126,  97,  -6,    0,   0,   0),
    (.303,   92, 108,  -28,  13,  467,  70,  -95,  225,  25,   3,    9,   0,  -3),
    (.320,  167, 121,  -38,  18,  615,  43,  -97,  268,   0,   0,   31,   0, -11),
    (.359,  234, 141,  -44,  21,  727,  32,  -97,  268,   0,   0,   51,   0, -18),
    (.417,  224, 130,  -40,  21,  698,  81,  -94,  268,   0,   0,   40,   0, -14),
    (.495,  184, 101,  -27,  14,  545,  98,  -92,  268,   0,   0,    9,   0,  -3),
    (.553,  161,  90,  -21,   9,  480,  49,  -93,  268,   0,   0,    0,   0,   0),
    (.637,  144,  93,  -19,   8,  477, -11,  -94,  268,   0,   0,    0,   0,   0),
    (.746,  153, 110,  -24,  12,  594,  35,  -93,  268,   0,   0,    0,   0,   0),
    (.816,  162, 116,  -28,  14,  630,  69,  -95,  268,   0,   0,    0,   0,   0),
    (.840,  157, 116,  -26,  14,  606,  79,  -96,  268,   0,   0,    0,   0,   0),
    (.866,   80, 129,  -10,   2,  361, 121, -103,  244,   9,   2,    0,   0,   0),
    (.894,    1, 103,    3,  -6,  195,  93,  -90,  188,  40,  -7,    0,   0,   0),
    (.922,  -28,  67,    9,  -6,   39,  40,  -57,   91,  64, -14,    0,   0,   0),
    (.965,  -18,  27,    3,  -1,  -40, -18,   -8,    0,   0,   0,    0,   0,   0),
    (.999,    5,   9,   -2,   2,    4,  -9,    5,    0,   0,   0,    0,   0,   0),
    (1.05,    0,   0,    0,   0,    0,   0,    0,    0,   0,   0,    0,   0,   0),
)

FALL = (
    (0,       0,   0,    0,   0,    0,   0,    0,    0,   0,   0,    0,   0,   0),
    (.048,   -5,   4,    2,  -1,  -10, -23,    7,    0,   0,   0,    0,   0,   0),
    (.103,  -27,  42,    3,  -2,  -45,  26,  -32,    0,   0,   0,    0,   0,   0),
    (.156,  -54,  64,    7,  -5,   17,  73,  -74,    0,   0,   0,    0,   0,   0),
    (.204,  -81,  83,    9,  -6,  106, 114,  -92,  -12,  12,  -4,    0,   0,   0),
    (.238,  -66,  86,    7,  -4,  187,  86,  -86,   29,  42, -10,    0,   0,   0),
    (.278,   -9,  74,    0,  -3,  295, -29,  -74,  149,  27,  -6,    0,   0,   0),
    (.300,   53,  62,   -5,  -2,  436,-111,  -65,  207,   0,   0,    6,   0,  -2),
    (.320,  109,  55,  -14,   3,  547,-161,  -64,  207,   0,   0,   26,   0,  -9),
    (.356,  150,  58,  -22,   9,  635,-149,  -69,  207,   0,   0,   48,   0, -17),
    (.413,  169,  74,  -28,  14,  641, -31,  -81,  207,   0,   0,   57,   0, -20),
    (.485,  181,  96,  -32,  17,  596,  88, -104,  207,   0,   0,   43,   0, -15),
    (.540,  174, 110,  -32,  17,  559, 135, -113,  207,   0,   0,   26,   0,  -9),
    (.575,  163, 111,  -30,  15,  521, 148, -116,  207,   0,   0,   14,   0,  -5),
    (.678,  129,  86,  -20,   8,  512,  73,  -99,  207,   0,   0,    0,   0,   0),
    (.772,  116,  68,  -19,   8,  595, -14,  -85,  207,   0,   0,    0,   0,   0),
    (.840,  121,  68,  -20,  10,  570, -24,  -88,  207,   0,   0,    0,   0,   0),
    (.868,   48,  98,   -5,  -1,  316,  13,  -79,  184,  26,   1,    0,   0,   0),
    (.894,    7,  85,    7,  -6,  112,  68,  -89,  131,  57,  -7,    0,   0,   0),
    (.922,  -17,  56,    9,  -6,   -4,  28,  -49,   51,  41, -10,    0,   0,   0),
    (.965,   -8,  32,   -1,   2,  -34,  -6,    3,    0,   0,   0,    0,   0,   0),
    (1.003,    4,   6,   -3,   2,   -1,  -5,   -4,    0,   0,   0,    0,   0,   0),
    (1.05,    0,   0,    0,   0,    0,   0,    0,    0,   0,   0,    0,   0,   0),
)

RISE = (
    (0,       0,   0,    0,   0,    0,   0,    0,    0,   0,   0,    0,   0,   0),
    (.052,    3,   6,    4,  -3,  -17, -37,   12,    0,   0,   0,    0,   0,   0),
    (.112,  -34,  17,   15, -11,  -65, -34,  -36,    0,   0,   0,    0,   0,   0),
    (.161,  -83,  47,   18, -13,    0,  40,  -79,   12,  18,  -4,    0,   0,   0),
    (.210,  -90, 113,    8,  -8,  104, 135, -102,   73,  91, -11,    0,   0,   0),
    (.241,  -66, 170,  -10,   4,  185, 204, -110,  160,  80,  -2,    0,   0,   0),
    (.271,    2, 202,  -28,  16,  302, 241, -115,  255,  15,   4,    0,   0,   0),
    (.302,  101, 189,  -39,  22,  499, 237, -118,  312,   0,   0,   14,   0,  -5),
    (.320,  171, 173,  -42,  24,  627, 229, -121,  312,   0,   0,   37,   0, -13),
    (.340,  215, 158,  -42,  23,  693, 216, -124,  312,   0,   0,   57,   0, -20),
    (.374,  242, 126,  -37,  18,  712,  70,  -99,  312,   0,   0,   68,   1, -24),
    (.445,  231,  83,  -25,  11,  641, -50,  -73,  312,   0,   0,   79,   2, -28),
    (.531,  199,  71,  -19,   8,  563, -91,  -65,  312,   0,   0,   49,   0, -17),
    (.570,  182,  68,  -14,   7,  504, -78,  -66,  312,   0,   0,   26,   0,  -9),
    (.670,  153,  92,  -16,   6,  514, -26,  -81,  312,   0,   0,    9,   0,  -3),
    (.786,  151, 119,  -22,   9,  608,  56,  -94,  312,   0,   0,    0,   0,   0),
    (.840,  147, 133,  -25,  12,  596, 104, -100,  312,   0,   0,    0,   0,   0),
    (.868,   92, 162,  -10,   3,  347, 160, -110,  282,  24,   4,    0,   0,   0),
    (.895,   12, 117,    7,  -7,  146, 100,  -91,  207,  83,  -6,    0,   0,   0),
    (.925,  -32,  63,   12,  -7,    5,  30,  -47,   86,  79, -14,    0,   0,   0),
    (.959,  -21,  39,    1,   1,  -31, -15,   -1,    0,   0,   0,    0,   0,   0),
    (.991,    1,  15,   -4,   1,   -5, -11,    8,    0,   0,   0,    0,   0,   0),
    (1.05,    0,   0,    0,   0,    0,   0,    0,    0,   0,   0,    0,   0,   0),
)


class GlaiveThrow(Attack):
    order = ((.084, "behind_head"), (.968, None))
    extension = Phrasing(
        [.246, .282, .32, .352, .41, .53, .623, .738, .81, CATCH, .882],
        reach=[0, .38, .964, 1, .98, .89, .62, .81, .98, .936, 0],
        brace=[0, .12, .58, .92, 1, .975, .78, .34, .11, 0, 0],
    )
    counterarm = Phrasing(
        [0, .09, .17, .22, .278, .32, .38, .49, .62, .774, CATCH, .891, .957, 1.05],
        shoulder=[0, 6, 26, 34, 18, -6, -28, -19, -12, -8, -11, 15, 9, 0],
        elbow=[0, 4, 13, 16, 8, -6, -12, -8, 5, 12, 11, 18, 2, 0],
        wrist=[0, -4, -12, -15, -4, 8, 11, 4, -7, -10, -8, -4, 4, 0],
    )
    fingers = Phrasing(
        [RELEASE, .361, .398, .5, .56, .652, .765, .806, CATCH],
        spread=[0, -5, -12, 3, 9, -3, -9, -6, 0],
    )
    # The cloth still travels forward as the shaft stops, then streams back
    # under load. The free ends respond after the knot at each reversal.
    flutter = Phrasing(
        [RELEASE, .438, .52, IMPACT, .565, .588, .616, .655, .696, .769, .818, CATCH, .876, .927],
        bend=[0, 6, 14, 14, -13, -37, -22, 7, 2, -13, -26, -22, 11, 0],
    )
    flash = Phrasing(
        [.523, .534, IMPACT, .555, .591, .641],
        along=[.03, .15, 1.15, 1.41, 1.26, .08],
        across=[.02, .13, 1.4, 1.16, .63, .04],
    )

    def __init__(self, actor, name, body, path, edge, impact_angle):
        super().__init__(actor, name, body)
        self.arc = Phrasing([r[0] for r in path], **dict(zip(
            ("forward", "down", "shaft", "size"), zip(*(r[1:] for r in path)), strict=True)))
        self.edge = edge
        self.tip = REVERSED_TIP if edge == BACK_EDGE else FRONT_TIP
        self.impact_angle = impact_angle
        self.straight = name == "throw_straight"

    def arms(self, p, t, k):
        roll = smooth((t - .089) / .082) * (1 - smooth((t - .897) / .062))
        under = smooth((t - .179) / .041) * (1 - smooth((t - .862) / .032))
        open_palm = smooth((t - .321) / .049) * (1 - smooth((t - .797) / .054))
        hand = k["shaft"] + 225 * roll + 93 * under - 49 * open_palm
        flex = smooth((t - .117) / .041) * (1 - smooth((t - .901) / .031))
        flex *= (1 - .32 * 4 * under * (1 - under)) * (.68 - .30 * under)
        extension = self.extension.at(t)
        # Follow the shoulder through the step. A point fixed to the floor
        # lets the turning chest overtake the empty glove after release.
        reach = extension["reach"]
        for socket in ("upper_arm_r", "pauldron_r"):
            p.place(socket, add(p.frame(socket)[0], (47 * reach, 14 * reach)))
        shoulder = p.frame("upper_arm_r")[0]
        origin = self.bones["shaft_axis"]["pivot"]
        dy = k["lift"] + origin[1] - shoulder[1]
        dx = math.sqrt(max(0, 278**2 - min(abs(dy), 228)**2)) * reach
        contact = smooth((t - .246) / .07) * (1 - smooth((t - CATCH) / .043))
        gx = mix(k["gx"], shoulder[0] - origin[0] + dx, contact)
        self.actor.slide_grip(p, (gx, k["lift"]), hand, k["shaft"], 0, 0, flex)
        self.actor.roll_elbow(p, smooth((t - .028) / .139) * (1 - smooth((t - .91) / .118)))
        if RELEASE <= t < CATCH:
            # Closed knuckles rotate around the wood. The released fingertips
            # hinge from the palm and must not inherit that translation.
            p.moves.pop("fingers_r", None)
            p.angles["fingers_r"] = self.fingers.at(t)["spread"]
        far = self.counterarm.at(t)
        p.angles.update(upper_arm_l=far["shoulder"], forearm_l=far["elbow"], hand_l=far["wrist"])
        brace = extension["brace"]
        # Counter-rotate the far shoulder. Let the forearm sweep back
        # clear of the belt before the hand drops into the catch stance.
        for socket in ("upper_arm_l", "pauldron_l"):
            p.place(socket, add(p.frame(socket)[0], (-35 * brace, -18 * brace)))
        p.orient("upper_arm_l", mix(p.frame("upper_arm_l")[1], -112, brace))
        p.angles["forearm_l"] -= 13 * brace
        p.angles["hand_l"] += 35 * brace

    def drape(self, p, t, k):
        self.fit_coat(p, k)
        step = smooth((t - .16) / .123) * (1 - smooth((t - .844) / .112))
        # The hem continues across the lead knee after the boot plants.
        x, y = p.moves["skirt_hem_l"]
        p.moves["skirt_hem_l"] = (x + 43 * step, y - 38 * step - .13 * k["lead"])
        x, y = p.moves["skirt_hem_r"]
        p.moves["skirt_hem_r"] = (x - .09 * k["trail"], y - .11 * k["trail"])
        # Spread the raised skirt from the thigh instead of pinning the
        # entire edge to the narrow silhouette of a fully flexed knee.
        x, y = p.moves["coat_l"]
        p.moves["coat_l"] = (x - .79 * max(x - 225, 0), y)
        p.angles["coat_l"] *= 1 - .55 * step
        p.angles["skirt_hem_l"] *= 1 - .38 * step

    def flight(self, times, poses):
        # Resolve the two ends from the solved grip, even if arm extension
        # shortened a requested reach. The flash marks the painted cut point
        # for target-space correction by the native sprite.
        push, pull = [poses[times.index(t)].frame("weapon")[0] for t in (RELEASE, CATCH)]
        hit = self.arc.at(IMPACT)
        steel = turn(delta(self.edge, self.bones["weapon"]["pivot"]), hit["shaft"])
        contact = delta(HIT_POINT, (hit["size"] * steel[0], hit["size"] * steel[1]))
        flash = "thrust_flash" if self.straight else "cut_flash"
        for t, p in zip(times, poses):
            fx = self.flash.at(t)
            p.place(flash, HIT_POINT)
            p.angles[flash] = self.impact_angle
            p.scales[flash] = (fx["along"] * 1.26, fx["across"])
            p.scales["weapon"] = (1, 1)
            if RELEASE < t < CATCH:
                path = self.arc.at(t)
                if t < IMPACT:
                    # The edge is fastest just before the hit. Keep the
                    # same target interpolation in GlaiveFlight._reach.
                    u = (t - RELEASE) / (IMPACT - RELEASE)
                    reach = u * (.24 + .76 * u * u)
                    center = tuple(mix(a, b, reach) for a, b in zip(push, contact))
                elif t <= DRIVE:
                    # Pivot the trailing wood about a point embedded in the
                    # target. A rotating shaft must not dislodge the edge.
                    steel = turn(delta(self.edge, self.bones["weapon"]["pivot"]), path["shaft"])
                    center = delta(HIT_POINT, tuple(path["size"] * x for x in steel))
                else:
                    reach = 1 + .135 * smooth((t - DRIVE) / (PASS - DRIVE))
                    reach *= smooth((CATCH - t) / (CATCH - PASS))
                    center = tuple(mix(a, b, reach) for a, b in zip(pull, contact))
                p.orient("shaft_axis", path["shaft"])
                p.place("weapon", add(center, (path["forward"], path["down"])))
                p.scales["weapon"] = (path["size"], path["size"])
            # The streamers trail a spinning socket, then fold back as
            # the broom brakes in the glove. Limit their local bend.
            if RELEASE < t < .929:
                phase = smooth((t - RELEASE) / .06) * smooth((.929 - t) / .082)
                now = self.arc.at(t)["shaft"]
                for name, lag, amount in (("ribbon_long", .052, 31), ("ribbon_short", .036, 25),
                                          ("ribbon_long_tip", .071, 18), ("ribbon_short_tip", .056, 15)):
                    trail = self.arc.at(t - lag)["shaft"] - now
                    wind = self.flutter.at(t - lag + .036)["bend"]
                    p.angles[name] += phase * amount * (math.tanh(trail / 85) + wind / 36)
        # The sparks keep drifting from the release and the catch even as
        # the wrist recoils. Their origins do not depend on enemy distance.
        origin = self.bones["sigil_root"]["pivot"]
        send, catch = [(v[0] - origin[0], origin[1] - v[1]) for v in (push, pull)]
        return spark_tracks((0, 0), [
            (.30, .454, .41, send, add(send, (-55, 107))),
            (.792, .951, .63, catch, add(catch, (36, 49))),
            (.8125, .978, .24, add(catch, (8, -20)), add(catch, (133, -51))),
        ], rise=.35)

    def wake(self, times, poses):
        # The compiled rig has a complete path even without a live target.
        # GlaiveFlight reprojects these same lights for a combat marker.
        points = []
        for t, p in zip(times, poses):
            if RELEASE <= t <= CATCH:
                origin, angle = p.frame("weapon")
                vector = turn(delta(self.tip, self.bones["weapon"]["pivot"]), angle)
                tip = add(origin, tuple(x * p.scales["weapon"][0] for x in vector))
                points.append((t, *tip))
                if self.straight:
                    p.place("thrust_streak", tip)
                    p.orient("thrust_streak", angle + 96)
                    force = smooth((t - .385) / .145) * (1 - smooth((t - IMPACT) / .035))
                    p.scales["thrust_streak"] = (.41 + force * 1.68, .25 + force * .91)

        if self.straight:
            return light("thrust_streak", "thrust_streak", [
                (RELEASE, 0), (.437, .42), (.512, .96), (IMPACT, 1), (.582, 0),
            ]) + light("thrust_flash", "thrust_flash", [
                (.513, 0), (IMPACT, 1), (.565, .96), (.639, 0),
            ]), []

        tracks = light("cut_arc", "cut_light", [
            (.36, 0), (.446, .49), (.53, 1), (.58, .71),
            (.655, .83), (.72, .67), (.812, 0),
        ]) + light("cut_flash", "cut_flash", [
            (.484, 0), (IMPACT, 1), (.566, .96), (.645, 0),
        ])
        mesh = self.actor.rig["skins"]["default"]["cut_arc"]["cut_light"]
        return tracks, swept_arc(np.array(points), mesh, self.bones["cut_arc"]["pivot"])

    def compile(self):
        beats = sorted({*self.beats, *self.arc.times, *self.fingers.times, RELEASE - .001, CATCH - .001})
        times = sample_times(DURATION, 192, beats)
        poses = [self.pose(t) for t in times]
        extras = self.flight(times, poses)
        extras += face([(0, "neutral"), (.074, "attack"), (.906, "neutral")],
                       [(0, "neutral"), (.117, "closed"), (.274, "attack"),
                        (.47, "closed"), (.798, "attack"), (.872, "closed"), (.941, "neutral")])
        if self.edge == BACK_EDGE:
            extras += weapon_flip_tracks(.128, .901)
        extras += [
            channel("hand_r", "attachment", [
                (0, "hand_r"), (.106, "side"), (.126, "roll"), (.149, "hang"),
                (.181, "turn"), (.208, "thrust"), (RELEASE, "curl"), (.355, "open"),
                (.37, "reach"), (.506, "open"), (.581, "curl"), (.68, "open"),
                (.753, "reach"), (.802, "open"), (.823, "curl"), (CATCH, "thrust"),
                (.881, "turn"), (.897, "hang"), (.92, "roll"), (.934, "side"), (.951, "hand_r"),
            ], slot=True),
            channel("cuff_lip_r", "attachment", [(0, None), (.106, "lip"), (.951, None)], slot=True),
            channel("forearm_l", "attachment", [(0, "forearm_l")], slot=True),
        ]
        lights, keys = self.wake(times, poses)
        return bake(times, poses, beats) + extras + lights, keys


def swept_arc(points, mesh, pivot):
    """Follow a chord and its midpoint. Limit curvature as the blade reverses."""
    def at(t):
        return np.array([np.interp(t, points[:, 0], col) for col in points[:, 1:].T])

    rest = np.array([[w[0]["x"], w[0]["y"]] for w in mesh["weights"]])
    u, side = np.array(mesh["uvs"]).reshape(-1, 2).T
    keys = []
    for t in np.linspace(.35, .82, 95):
        start = max(RELEASE, t - .086)
        a, b = at(start), at(t)
        span = np.linalg.norm(b - a)
        axis = (b - a) / span
        normal = np.array([-axis[1], axis[0]])
        bend = np.clip((at(.5 * (t + start)) - a) @ normal, -.33 * span, .33 * span)
        width = min(82, .14 * span)
        height = 4 * u * (1 - u) * bend + (2 * side - 1) * width
        rows = a + np.outer(u, b - a) + np.outer(height, normal)
        local = (rows - pivot) * (1, -1)
        keys.append({"t": round(float(t), 5), "vertices": np.round((local - rest).ravel(), 4).tolist()})
    return keys


def glaive_throws(actor):
    # The offsets lead the center in flight and the edge during the bite.
    # A short recoil at the socket lets the shaft kick behind the steel.
    return [
        GlaiveThrow(actor, "throw_straight", STRAIGHT, [
            # time   forward   down   rotation   depth
            (RELEASE,   0,       0,      -97,    1.00),
            (.385,     14,      11,      -96,     .98),
            (.436,      5,      26,      -95,     .94),
            (.484,     -5,      14,      -97,     .88),
            (.518,     -9,       5,      -98,     .84),
            (IMPACT,    0,       0,      -99,     .82),
            (.557,    118,       2,     -106,     .82),
            (.575,    129,       2,      -97,     .82),
            (DRIVE,   145,       3,      -99,     .82),
            (.608,    198,       6,     -100,     .82),
            (.636,    362,      -1,      -98,     .81),
            (.661,    447,     -65,      -89,     .80),
            (.689,    395,    -203,      -77,     .80),
            (.719,    244,    -318,      -81,     .83),
            (.755,    118,    -294,      -94,     .89),
            (.801,     94,    -108,     -104,     .97),
            (CATCH,     0,       0,      -96,    1.00),
        ], BACK_EDGE, 0),
        GlaiveThrow(actor, "throw_fall", FALL, [
            (RELEASE,   0,       0,    -66.1,    1.00),
            (.385,     35,     -75,      -58,     .96),
            (.445,     85,    -185,      -53,     .87),
            (.487,     20,    -205,      -65,     .80),
            (.519,    -35,    -142,      -89,     .81),
            (IMPACT,    0,       0,     -119,     .82),
            (.557,     78,      82,     -130,     .82),
            (.575,     88,      90,     -117,     .82),
            (DRIVE,    97,     101,     -119,     .82),
            (.612,    203,     155,     -135,     .82),
            (.638,    409,     226,     -162,     .80),
            (.665,    561,     209,     -201,     .78),
            (.694,    617,     139,     -255,     .76),
            (.739,    459,      68,     -345,     .78),
            (.790,    205,     -28,     -420,     .91),
            (CATCH,     0,       0,     -448,    1.00),
        ], BACK_EDGE, -50),
        GlaiveThrow(actor, "throw_rise", RISE, [
            (RELEASE,   0,       0,     -124,    1.00),
            (.385,     38,      34,     -126,     .96),
            (.440,     39,      72,     -127,     .89),
            (.488,    -13,      87,     -120,     .83),
            (.519,    -38,      69,     -102,     .81),
            (IMPACT,    0,       0,      -77,     .83),
            (.557,     82,     -78,      -67,     .83),
            (.575,     90,     -85,      -79,     .83),
            (DRIVE,   102,     -95,      -77,     .83),
            (.612,    204,    -158,      -62,     .82),
            (.640,    419,    -271,      -27,     .80),
            (.666,    550,    -302,        6,     .78),
            (.698,    615,    -264,       72,     .77),
            (.742,    453,    -199,      167,     .78),
            (.798,    175,    -108,      242,     .91),
            (CATCH,     0,       0,      260,    1.00),
        ], FRONT_EDGE, 45),
    ]
