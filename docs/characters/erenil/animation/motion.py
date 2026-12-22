"""Motion on Erenil's registered parts, in seconds and untrimmed source pixels."""

from math import cos, radians, sin
from pathlib import Path
import sys

import cuts
import invocations
import stances
from barrier import surge
from keyframes import (CLOTH_LAG, accent, beads, blink, blood_mass, clip, ease_turns,
                       effect, follow, gesture, grasp, legs, outfit, rotate, sword_arm)
from rig import JOINTS, animation, channel, skeleton, write_spec


def idle():
    tracks = stances.ready("silver")["tracks"]
    tracks += [blink(), gesture((2.29, "gather_l"), (2.964, "hand_l"))]
    tracks += blood_mass([(0, 0, 0, 1, 1, 0), (.65, -4, 11, .961, 1.04, 5),
                          (1.19, 3, 3, 1.047, .957, -6), (1.61, 2, -6, .98, 1.05, -3),
                          (2.22, -3, 8, .967, 1.027, 7), (3.06, 1, 15, 1.041, .959, -2),
                          (3.78, 4, 5, 1.015, .989, -5), (4.6, 0, 0, 1, 1, 0)])
    tracks += beads("drop_l", (.17, -39, -11, .13), (.69, -79, 10, .64),
                    (1.39, -88, -16, .71), (1.91, -49, -36, .08))
    tracks += beads("drop_r", (1.09, 51, -17, .1), (1.86, 84, -6, .5),
                    (2.59, 78, 33, .69), (3.24, 33, 39, .09))
    tracks += beads("drop_top", (2.24, -21, 51, .11), (2.91, -37, 86, .42),
                    (3.55, -17, 111, .51), (4.32, 14, 49, .07))
    return clip(4.6, tracks, loop=True)


def cast():
    tracks = [blink((.093, .205)), gesture((.073, "gather_l"), (.324, "palm_l"), (.691, "hand_l"))]
    tracks += legs([(0, 0, 0), (.19, -25, 12), (.354, 19, 7), (.417, 29, 14), (.45, 31, 14),
                    (.71, 6, 3), (1.07, 0, 0)])
    tracks += rotate([0, .18, .315, .417, .525, .785, 1.07],
                     chest=[0, 4, -3, -11, -9, 1, 0], head=[0, -11, 1, 10, 8, -1, 0],
                     upper_arm_r=[0, 5, -5, -16, -18, -1, 0], forearm_r=[0, 2, 5, -7, -10, 4, 0],
                     hand_r=[0, -19, -4, 17, 12, -8, 0],
                     upper_arm_l=[0, -8, 13, 35, 34, 12, 0],
                     forearm_l=[0, 21, 4, -27, -24, 5, 0],
                     hand_l=[0, -11, -16, 4, 2, -13, 0])
    tracks += rotate([0, .21, .45, .645, .87, 1.07],
                     hair=[0, 2, -5, -1, 3, 0], hair_mid=[0, 4, -6, -3, 3, 0],
                     hair_tail=[0, 4, -4, -6, 5, 0], braid=[0, 4, -11, 6, 3, 0],
                     braid_tip=[0, 5, -7, 2, 4, 0], robe=[0, 4, -3, -2, 2, 0],
                     hem_r=[0, 3, -7, -8, 5, 0], hem_l=[0, 4, 1, -2, 3, 0],
                     cords=[0, 6, -9, 1, 4, 0], tassels=[0, 8, -6, -4, 6, 0])
    # Draw the outer drops in and throw the whole mass on the native cue.
    # Flight inherits the last projected position. Mist can keep drifting
    # independently while the next drop forms over the returning hand.
    tracks += blood_mass([(0, 0, 0, 1, 1, 0), (.16, -16, -22, .66, .71, 8),
                          (.275, -9, 9, 1.06, 1.23, -4), (.35, 5, 24, 1.22, 1.15, -12),
                          (.417, 46, 12, 1.35, 1.01, 0), (.62, 0, -83, .12, .13, 0),
                          (.764, 2, -31, .69, .84, 6), (.88, -1, 12, .98, 1.09, -5),
                          (1.07, 0, 0, 1, 1, 0)])
    tracks.append(outfit("blood", [(0, "blood"), (.417, None), (.62, "blood")]))
    tracks += beads("drop_l", (.018, -47, -5, .05), (.17, -103, 19, .84), (.334, -52, 12, .14))
    tracks += beads("drop_r", (.028, 42, -22, .07), (.136, 82, -17, .94), (.312, 42, 5, .12))
    tracks += beads("drop_top", (.059, -6, 43, .05), (.191, 9, 108, .65), (.36, -4, 71, .06))
    return clip(1.07, tracks + flight(), event=("cast_release", .417))


def flight():
    # Reuse just these keys if a hit replaces the character track in mid-air.
    tracks = effect("wake", "thread", [
        (.396, -31, 1, .1, .05), (.432, 9, 0, .68, 1.11),
        (.505, 137, 13, .72, 1.99), (.56, 162, 12, .38, .61),
        (.622, 190, 7, .08, .12),
    ], turns=[(.396, -97), (.505, -93), (.622, -84)], ease=None)
    tracks += effect("flight", "blood", [
        (.417, 0, 0, 1.35, 1.01), (.473, 114, 11, 1.46, .94),
        (.54, 233, 13, 1.11, 1.38), (.584, 274, 6, .46, .66), (.628, 309, -4, .06, .12),
    ], ease=None, turns=[(.417, 1), (.51, -18), (.628, -54)],
                     opacity=[(.417, 1), (.52, 1), (.628, 0)])
    tracks += effect("haze", "mist", [
        (.488, 160, 12, .11, .17), (.568, 252, 9, .75, .97),
        (.667, 323, -3, 1.01, 1.34), (.89, 399, -39, 1.28, 1.76),
    ], ease=None, turns=[(.488, 7), (.667, -2), (.89, -8)],
                     opacity=[(.488, 0), (.563, .95), (.654, .74), (.89, 0)])
    for name, end, distance, rise, size in (
        ("spray_high", .76, 373, 134, .86),
        ("spray_far", .725, 510, 30, 1.09),
        ("spray_low", .801, 412, -96, .78),
    ):
        tracks += effect(name, "bead", [
            (.502, 173, 10, .16, .13),
            (.56, 173 + .39 * (distance - 173), .47 * rise + 14, 1.5 * size, .82 * size),
            (.65, 173 + .76 * (distance - 173), .94 * rise + 5, size, size),
            (end, distance, rise - 38, .06, .07),
        ], ease=None, turns=[(.502, .22 * rise), (end, .22 * rise - 21)])
    return tracks


def exalt():
    # Gather the light close to the sash, then hold the raised hilt clear
    # of the face. The elbow drops before the lit silhouette settles at his side.
    tracks = [blink((.077, .273)), gesture((.078, "gather_l"), (.428, "palm_l"), (.976, "hand_l"))]
    tracks += grasp((.206, "tight"), (1.018, "loose"))
    tracks += sword_arm(
        (0, 0, 0, 0, 0), (.107, 17, 29, -53, -2), (.169, 34, 84, -66, -7), (.243, 24, 83, -32, 76),
        (.318, 45, 82, -34, 75), (.394, 71, 81, -37, 75), (.471, 79, 83, -36, 76),
        (.642, 78, 82, -36, 75), (.727, 76, 79, -38, 75), (.9, 66, 56, -34, 75),
        (1.005, 58, 50, -51, 46), (1.066, 48, 59, -64, -5), (1.137, 18, 34, -56, -1),
        (1.214, -9, 7, -4, 0), (1.42, -4, 9, -4, 0),
    )
    tracks += legs([(0, 0, 0), (.113, -17, 43), (.201, -36, 95), (.286, -31, 74),
                    (.397, 2, 11), (.472, 9, 1), (.657, 4, 7), (.768, 6, 5),
                    (.961, 15, 27), (1.114, 9, 39), (1.277, -6, 26), (1.42, -3, 28)])
    tracks += rotate([0, .114, .206, .299, .394, .471, .642, .727, .9, 1.075, 1.214, 1.42],
                     chest=[0, -8, -16, -8, 3, 8, 6, 7, 0, -8, -6, -5],
                     head=[0, -6, -8, 6, 11, 12, 12, 9, 4, 6, 5, 3],
                     upper_arm_l=[0, 10, 16, 21, 22, 19, 26, 38, 55, 37, 14, 11],
                     forearm_l=[0, -13, -27, -29, -27, -18, -20, -26, -33, -19, -10, -6],
                     hand_l=[0, 8, 13, 14, 8, 3, -3, -7, -15, -12, -2, -3])
    tracks += follow([0, .132, .261, .404, .524, .647, .811, 1.0, 1.203, 1.42], CLOTH_LAG,
                     hair=[0, 3, 7, -9, -6, 1, -6, 4, -3, 0], hair_mid=[0, 5, 4, -8, -10, 2, -7, 6, -4, 0],
                     hair_tail=[0, 7, 5, -5, -9, -2, -5, 6, -5, 0], braid=[0, 9, 8, -14, -9, 1, -7, 18, -5, 0],
                     braid_tip=[0, 5, 9, -7, -15, 4, -8, 12, -4, 0], robe=[0, 5, 3, -5, -6, -1, -4, 5, -3, 0],
                     hem_r=[0, 4, -2, -10, -11, -4, -8, 5, -5, 0], hem_l=[0, 4, 2, 8, 9, 4, 6, -4, 2, 0],
                     cords=[0, 6, -9, -16, 5, 2, -14, -9, 12, 0], tassels=[0, 3, -7, -12, 7, -4, -9, 6, 15, 0])
    tracks += blood_mass([(0, 0, 0, 1, 1, 0), (.231, 3, 8, .98, 1.03, -3),
                          (.429, -4, -7, 1.04, .97, 3), (.692, 2, 6, .97, 1.04, -4),
                          (.899, -2, -3, 1.02, .98, 2), (1.159, 3, 8, .98, 1.02, -3),
                          (1.42, 0, 0, 1, 1, 0)])
    tracks += beads("drop_l", (.086, -46, -12, .11), (.31, -88, 18, .59),
                    (.69, -64, 51, .52), (.971, -32, 26, .07))
    tracks += beads("drop_r", (.469, 42, -16, .08), (.702, 72, 21, .53),
                    (1.036, 89, -21, .71), (1.282, 35, -41, .12))
    return clip(1.42, tracks)


def solar_wedge():
    # Hold at .45 while any combat copy exists. One reversible track handles
    # the final copy disappearing and the power arriving in either order.
    tracks = [
        # The gold profile is already painted on the open side of the hand.
        channel("turn_axis", "scale", [(0, [1, 1])]),
        channel("turn_face", "rotate", [(0, 0)]),
        outfit("weapon", [(0, "silver"), (.15, "auric"), (.536, "lit")]),
        channel("grip", "rotate", [(0, 0), (.105, -11, "wind"), (.182, 12, "hit"),
                                    (.324, -2.75), (.45, 0)]),
        outfit("sunlight", [(0, None), (.498, "sunlight")]),
        # Blink is an independent opaque layer above both iris colours.
        outfit("iris", [(0, None), (.498, "eyes_gold")]),
        channel("iris", "alpha", [(0, 0), (.498, 0), (.638, 1)], slot=True),
        channel("sun_axis", "scale", [(0, [.02, .08]), (.498, [.02, .08], "wind"),
                                      (.548, [.22, .67], "hit"), (.725, [1, 1.07]),
                                      (.895, [1, 1])]),
        channel("sunlight", "alpha", [(0, 0), (.498, 0), (.566, 1)], slot=True),
    ]

    # Both flashes converge on the crossguard. The second runs with the
    # growing point, leaving the fully extended blade free of glare.
    def flash(name, keys, attachments):
        tracks.extend([
            outfit(name, [(0, None)] + [(t, "glint" if show else None)
                                       for t, show in attachments]),
            channel(name, "translate", [(t, [x, y]) for t, x, y, *_ in keys]),
            channel(name, "rotate", [(t, angle) for t, *_, angle, alpha in keys]),
            channel(name, "scale", [(t, [w, h]) for t, _, _, w, h, *_ in keys]),
            channel(name, "alpha", [(t, alpha) for t, *_, alpha in keys], slot=True)
        ])

    spans = [(.02, True), (.428, False), (.458, True), (.964, False)]
    flash("sun_cross", [
        (.02, -88, -155, .06, .08, -38, 0), (.102, -25, -55, 1.22, .65, -33, .75),
        (.152, 8, 13, 3.6, 2.35, -28, 1), (.238, -9, -13, 2.36, .79, -22, .91),
        (.428, -84, -116, .05, .06, 5, 0), (.458, 120, 138, .02, .02, -41, 0),
        (.512, 4, 8, 1.43, 1.16, -36, .92), (.574, 0, 0, 4.4, 2.16, -30, 1),
        (.69, 0, 0, 2.15, 1.15, -25, .75), (.964, 0, 0, .03, .03, -10, 0)
    ], spans)
    flash("sun_ray", [
        (.02, 58, 91, .03, .05, 38, 0), (.095, 5, 12, .4, .52, 49, .7),
        (.15, 1, 9, 4.76, 1.67, 56, 1), (.245, 42, 67, 1.23, .71, 65, .89),
        (.428, 126, 141, .05, .03, 75, 0), (.458, -84, -116, .02, .03, 34, 0),
        (.507, 0, 0, 1.78, .63, 43, 1), (.554, -23, -29, 3.43, 1.55, 53, 1),
        (.648, -51, -65, 4.06, .88, 54, .76), (.964, -138, -180, .02, .02, 55, 0)
    ], spans)
    tracks += accent("sun_glint", .528, .69, 1.06, (-367, -486), (-403, -534), (2.26, 2.7), -26)
    return clip(1.06, tracks)


def guard():
    tracks = [blink((.584, .652)), gesture((.022, "gather_l"), (.081, "palm_l"),
                                          (.454, "gather_l"), (.623, "hand_l"))]
    tracks += legs([(0, 0, 0), (.092, -13, 22), (.165, -39, 33), (.32, -25, 28),
                    (.57, 5, 3), (.795, 0, 0)])
    # The near arm counterbalances the thrust of the open palm.
    tracks += rotate([0, .089, .151, .207, .332, .461, .571, .681, .795],
                     chest=[0, -4, -9, 2, -3, 1, -4, 1, 0],
                     head=[0, 2, 5, -9, -3, -5, 1, -1, 0],
                     upper_arm_r=[0, -12, -46, -40, -42, -31, -15, -4, 0],
                     forearm_r=[0, 18, 39, 45, 41, 35, 20, 6, 0],
                     hand_r=[0, -13, -11, -17, -15, -12, -8, -5, 0])
    tracks += rotate([0, .117, .167, .335, .467, .68, .795],
                     upper_arm_l=[0, 6, 14, 13, 6, -1, 0],
                     forearm_l=[0, -18, -47, -50, -14, 0, 0], hand_l=[0, 5, 26, 32, 5, 1, 0])
    tracks += rotate([0, .125, .248, .412, .666, .795],
                     hair=[0, 5, -4, -1, 2, 0], hair_mid=[0, 3, -2, -4, 2, 0],
                     hair_tail=[0, 1, -1, -5, 4, 0], braid=[0, 12, -10, 1, 4, 0],
                     braid_tip=[0, 9, -6, -4, 5, 0], robe=[0, 6, -2, -4, 1, 0],
                     hem_r=[0, 7, 1, -6, 2, 0], hem_l=[0, 6, 1, -4, 2, 0],
                     cords=[0, 10, -7, -2, 3, 0], tassels=[0, 6, -3, -8, 5, 0])
    tracks += surge()
    return clip(.795, tracks, event=("guard_brace", .155))


def hurt():
    tracks = [blink((.043, .271)), gesture((.076, "gather_l"), (.432, "hand_l"))]
    tracks += legs([(0, 0, 0), (.115, -64, 12), (.248, -40, 36),
                    (.475, 1, 8), (.702, 0, 0)])
    tracks += rotate([0, .105, .26, .478, .702],
                     chest=[0, 11, -6, -2, 0], head=[0, 4, -8, 2, 0],
                     upper_arm_r=[0, -20, 5, -4, 0], forearm_r=[0, 12, 5, -5, 0],
                     hand_r=[0, -12, -15, 4, 0], upper_arm_l=[0, -17, -6, 6, 0],
                     forearm_l=[0, -16, -20, 7, 0], hand_l=[0, 21, 12, -7, 0])
    tracks += rotate([0, .121, .257, .422, .586, .702],
                     hair=[0, 0, 4, -3, 1, 0], hair_mid=[0, 4, -6, -3, 2, 0],
                     hair_tail=[0, 6, -3, -7, 2, 0], braid=[0, 9, -7, -5, 3, 0],
                     braid_tip=[0, 14, -5, -6, 5, 0], robe=[0, 8, 2, -4, 2, 0],
                     hem_r=[0, 8, 3, -5, -2, 0], hem_l=[0, 7, 4, -4, 2, 0],
                     cords=[0, 16, -9, -5, 3, 0], tassels=[0, 10, -2, -10, 3, 0])
    tracks += blood_mass([(0, 0, 0, 1, 1, 0), (.12, 10, 13, .85, .92, -9),
                    (.255, -4, 7, .58, .49, 6), (.444, 1, 10, .9, 1.08, 4),
                    (.702, 0, 0, 1, 1, 0)])
    tracks += beads("drop_r", (.028, 18, 9, .11), (.138, 93, 29, .83),
                    (.266, 119, -10, .76), (.476, 45, -41, .07))
    return clip(.702, tracks)


def collapse():
    switch = .614
    tracks = [outfit("eyes", [(0, None), (.072, "eyes_closed")]),
              outfit("blood", [(0, "blood"), (.45, None)]),
              outfit("folded", [(0, None), (switch, "folded")])]
    for layer in ("leg_l", "leg_r", "robe"):
        tracks.append(outfit(layer, [(0, layer), (switch, None)]))
    tracks += legs([(0, 0, 0), (.115, -37, 7), (.327, -45, 41), (.44, -54, 90),
                    (.52, -57, 209), (.598, -53, 370), (switch, -52, 399), (.68, -51, 464),
                    (.79, -54, 433), (.965, -61, 452), (1.53, -64, 452)], switch, {
        # The rear boot rolls over first. The far foot follows behind the
        # hanging hem as weight moves from the toes to the knees.
        "r": [(0, 0, 0, 0), (.385, 0, 0, 0), (.465, -12, -9, -19),
              (.536, -95, -8, -56), (.59, -132, 28, -95), (switch, -131, 38, -107)],
        "l": [(0, 0, 0, 0), (.43, 0, 0, 0), (.51, -58, -56, -24),
              (.562, -167, -93, -45), (.59, -209, -79, -50), (switch, -245, -48, -54)],
    })
    tracks.append(channel("robe", "scale", [(0, [1, 1]), (.46, [1, 1]), (.52, [1.025, 1.04]),
                                             (.595, [.944, .779]), (switch, [.942, .72])]))
    tracks += [channel("hem_r", "translate", [(0, [0, 0]), (.512, [0, 0]), (switch, [44, 25])]),
               channel("hem_l", "translate", [(0, [0, 0]), (.528, [0, 0]), (switch, [15, -74])])]
    tracks += rotate([0, .138, .385, .545, .68, .885, 1.213, 1.53],
                     chest=[0, 8, -5, -9, -17, -11, -20, -19],
                     head=[0, 6, -11, -8, -13, -6, -16, -15],
                     upper_arm_r=[0, -16, -13, -14, -11, -14, -10, -10],
                     forearm_r=[0, 8, 15, 7, 14, 8, 10, 11],
                     hand_r=[0, -7, -17, -22, -18, -21, -19, -19],
                     upper_arm_l=[0, -13, -12, -19, -21, -27, -27, -27],
                     forearm_l=[0, -16, -20, -23, -26, -23, -28, -28],
                     hand_l=[0, 12, 3, -2, -7, -18, -23, -24])
    tracks += rotate([0, .166, .42, .63, .784, .987, 1.318, 1.53],
                     hair=[0, 1, 8, -5, 11, 5, 12, 11], hair_mid=[0, 3, 3, -8, 12, 7, 10, 10],
                     hair_tail=[0, 8, -1, -11, 6, 5, 3, 3], braid=[0, 7, 10, -2, 15, 7, 12, 11],
                     braid_tip=[0, 9, 3, -8, 12, -4, 8, 7], robe=[0, 5, -3, 15, 12, 0, 0, 0],
                     hem_r=[0, 7, -8, 0, 0, 0, 0, 0], hem_l=[0, 8, 1, 0, 0, 0, 0, 0],
                     cords=[0, 11, -5, -12, 18, 3, 8, 7], tassels=[0, 8, -8, -19, 14, 6, 7, 6])
    tracks += blood_mass([(0, 0, 0, 1, 1, 0), (.143, -8, 27, .84, 1.09, 9),
                          (.27, 15, 14, .72, .81, -7), (.363, 32, -67, .42, .68, -5),
                          (.45, 67, -211, .09, .12, -1)])
    tracks += effect("fall", "bead", [
        (.17, -6, 15, .1, .13), (.317, -36, -52, .69, .84),
        (.418, 18, -161, .54, .91), (.534, 126, -254, .06, .09),
    ], ease=None)
    return clip(1.53, tracks)


def shop():
    tracks = [blink((1.493, 1.629), (4.015, 4.146), resting="eyes_shop")]
    for side in "lr":
        for joint in ("upper_arm_", "forearm_", "hand_"):
            tracks.append(outfit(joint + side, [(0, joint + side + "_shop")]))
    tracks += [outfit(slot, [(0, None)]) for slot in ("weapon", "fingers_r", "blood", "iris", "rim_l")]
    tracks += legs([(0, -16, 6), (1.94, -23, 3), (3.63, -11, 10), (5.6, -16, 6)])
    tracks += rotate([0, .86, 1.52, 2.37, 3.66, 4.21, 5.6],
                     chest=[-1, -.2, .8, .5, -2.7, -2.4, -1],
                     head=[-4, -5, -6, -5.5, -2, -3, -4],
                     upper_arm_l=[8.8, 8.2, 7.9, 7.5, 9.1, 9.5, 8.8])
    # Shift the rotation centres to the seams of the two resting paintings.
    def pivot(joint, cx, cy, turn):
        _, x, y = JOINTS[joint]
        dx, dy = cx - x, y - cy
        tracks.append(channel(joint, "rotate", turn))
        tracks.append(channel(joint, "translate", [
            (t, [dx * (1 - cos(a)) + dy * sin(a), dy * (1 - cos(a)) - dx * sin(a)])
            for t, angle in turn for a in [radians(angle)]]))

    pivot("forearm_r", 512, 470, [(0, 0), (.87, -2.8), (1.46, .7), (1.89, -1.8), (2.62, .6),
                                  (3.74, 1.9), (4.36, -1.3), (5.6, 0)])
    pivot("hand_l", 642, 668, [(0, -2), (1.29, -1), (2.73, -4), (4.18, -3), (5.6, -2)])
    tracks += rotate([0, .92, 2.048, 3.83, 4.865, 5.6],
                     hair=[-.4, 1, -.8, 1.85, 0, -.4], hair_mid=[-.5, .7, -.4, 2, .8, -.5],
                     hair_tail=[0, .9, -1.1, 1.8, 1.7, 0], braid=[1, -1.8, .8, 4, .6, 1],
                     braid_tip=[.7, -.8, .5, 2, 1, .7], robe=[1, 1.4, .4, -.8, 0, 1],
                     hem_r=[2, 1.3, .8, -.9, .8, 2], hem_l=[.6, 1, .5, -.4, .4, .6],
                     cords=[1, -.5, .8, 1.8, -.1, 1], tassels=[.8, -.9, .4, 1.7, .6, .8])
    result = clip(5.6, tracks, loop=True)
    result["drawOrder"] = [{"t": 0, "offsets": [{"slot": "braid", "offset": -6}]}]
    return result


def low_health():
    tracks = [blink((.93, 1.15), (2.997, 3.127))]
    tracks += legs([(0, -14, 27), (.94, -20, 39), (1.56, -11, 19),
                    (2.37, -17, 34), (3.05, -12, 21), (3.88, -14, 27)])
    tracks += rotate([0, .94, 1.56, 2.37, 3.05, 3.88],
                     chest=[-7, -10, -4, -9, -6, -7], head=[2, -2, 4, -1, 2, 2],
                     upper_arm_r=[5, 8, 4, 7, 6, 5], forearm_r=[5, 3, 4, 4, 5, 5],
                     hand_r=[-12, -13, -9, -15, -12, -12], upper_arm_l=[-5, -4, 0, -4, -1, -5],
                     forearm_l=[-12, -19, -10, -14, -9, -12], hand_l=[14, 17, 8, 13, 9, 14])
    tracks += rotate([0, 1.22, 1.8, 2.6, 3.34, 3.88],
                     hair=[5, 7, 2, 5, 3, 5], hair_mid=[2, 3, 0, -1, 1, 2],
                     hair_tail=[-2, 2, 1, -2, 0, -2], braid=[4, 8, 1, 6, 2, 4],
                     braid_tip=[1, 4, -1, 2, 1, 1], robe=[3, 5, 1, 4, 2, 3],
                     hem_r=[0, 2, -3, 2, -1, 0], hem_l=[1, 4, 0, 2, 0, 1],
                     cords=[-3, 4, -5, 3, -4, -3], tassels=[1, 4, -2, 3, -2, 1])
    tracks += blood_mass([(0, -3, 0, .74, .78, 4), (.47, 1, 8, .66, .83, -5),
                    (1.02, -3, -4, .65, .52, 7), (1.51, -3, 11, .73, .91, -7),
                    (2.16, 2, 4, .8, .72, 5), (2.48, -4, 2, .65, .62, -5),
                    (2.93, 2, 9, .73, .86, 5), (3.44, 1, 3, .8, .7, -6),
                    (3.88, -3, 0, .74, .78, 4)])
    tracks += beads("drop_l", (1.62, -32, -17, .06), (2.11, -64, -38, .49),
                    (2.61, -83, -121, .7), (2.96, -105, -253, .09))
    return clip(3.88, tracks, loop=True)


def make(package):
    clips = {
        "idle_loop": idle(),
        "watch_loop": stances.ready("gold"),
        "dawn_loop": stances.ready("light"),
        "low_health_loop": low_health(),
        "blink_loop": clip(6.12, [blink((1.725, 1.84), (4.987, 5.105), hold=6.12)], loop=True),
        "attack": cuts.sequence(),
        "cast": cast(),
        "blood_flight": clip(.89, flight()),
        "guard": guard(),
        "offer": invocations.offer(),
        "focus": invocations.focus(),
        "invoke": invocations.invoke(),
        "consecrate": invocations.consecrate(),
        "eclipse": invocations.eclipse(),
        "flood": invocations.flood(),
        "pray": invocations.pray(),
        "exalt": exalt(),
        "solar_wedge": solar_wedge(),
        "hurt": hurt(),
        "die": collapse(),
        "relaxed_loop": shop(),
    }
    write_spec(package / "erenil.rig.json", skeleton(package))
    write_spec(package / "erenil.motion.json", ease_turns(animation(clips)))
    write_spec(package / "review.json", {
        "schema": "rig-review/1", "id": "erenil", "title": "Erenil", "revision": "1",
        "model": "build/skeleton.model.json", "animations": [{"id": name} for name in clips],
    })


if __name__ == "__main__":
    make(Path(sys.argv[1]))
