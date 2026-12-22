"""Erenil's combat phrases. All positions are relative to the same resting pose."""

from math import cos, radians, sin

from keyframes import (CLOTH_LAG, accent, beads, blink, blood_mass, clip, follow, gesture,
                       grasp, legs, offering, rotate, sword_arm)


IMPACT = .375
DURATION = 1.1


def step(stride, height, toe, land, heel):
    # Set the front sole before contact. The back heel turns around the toe
    # instead of sliding the sole back while the hips are over the bent knee.
    def pivot(t, angle):
        a = radians(angle)
        return (t, 38 - 38*cos(a) - 96*sin(a), 96 + 38*sin(a) - 96*cos(a), angle)

    return {
        "l": [(0, 0, 0, 0), (land - .158, 0, 0, 0),
              (land - .083, stride * .38, -height, toe),
              (land - .027, stride * .91, -.37 * height, toe * .52),
              (land, stride, 0, 0), (.63, stride, 0, 0),
              (.764, .71 * stride, -.69 * height, -toe * .43),
              (.872, stride * .12, -.45 * height, 1.2), (.939, 0, 0, 0),
              (DURATION, 0, 0, 0)],
        "r": [pivot(0, 0), pivot(land - .054, 0), pivot(.388, -heel),
              pivot(.483, -.9 * heel), pivot(.682, 0), pivot(DURATION, 0)]
    }


# The supporting arm balances the lean. Keep its wrist open through the crest.
def rise():
    return (
        [(0, 0, 0), (.132, -42, 38), (.207, -31, 84), (.29, 61, 111),
         (.369, 124, 88), (.414, 132, 78), (.531, 113, 51), (.674, 47, 69),
         (.83, 4, 26), (.935, -8, 14), (1.035, -3, 1), (DURATION, 0, 0)],
        step(107, 57, 9, .322, 15),
        [0, .139, .222, .297, .375, .406, .503, .664, .835, .968, DURATION],
        dict(chest=[0, 5, -10, -27, -26, -25, -14, -8, 3, -.8, 0],
             head=[0, -9, 2, 18, 21, 22, 15, 3, -4, 1, 0],
             upper_arm_r=[0, -32, -49, 18, 105, 109, 115, 69, 6, -7, 0],
             forearm_r=[0, -6, -9, -9, 25, 26, 32, 43, 23, -3, 0],
             hand_r=[0, -39, -40, -45, -34, -30, -23, -39, -23, 3, 0],
             carry=[0, 62, 63, 56, 73, 74, 75, 65, 0, 0, 0],
             upper_arm_l=[0, 4, 14, 31, 44, 46, 39, 21, 3, -3, 0],
             forearm_l=[0, 3, 5, 8, 10, 10, 8, -2, -4, 2, 0],
             hand_l=[0, -9, -7, -7, -18, -20, -23, -10, -2, 2, 0]),
        []
    )


def plunge():
    return (
        [(0, 0, 0), (.113, -19, 27), (.222, -8, 2), (.293, 24, 30),
         (.375, 98, 92), (.457, 115, 131), (.569, 94, 120), (.713, 18, 55),
         (.868, -13, 18), (.978, -3, 10), (DURATION, 0, 0)],
        step(74, 49, 6, .327, 12),
        [0, .11, .212, .278, .324, .375, .411, .512, .68, .859, .98, DURATION],
        dict(chest=[0, -4, 8, 7, -5, -26, -28, -32, -12, 3, -1, 0],
             head=[0, -4, -8, -6, 0, 18, 20, 19, 7, -4, 1, 0],
             upper_arm_r=[0, 59, 89, 92, 103, 100, 96, 80, 44, 5, -5, 0],
             forearm_r=[0, 10, 53, 55, 40, 4, 1, -10, -15, 17, 4, 0],
             hand_r=[0, -40, -18, -12, -18, -42, -43, -45, -43, -16, 0, 0],
             carry=[0, 62, 70, 73, 73, 73, 72, 67, 65, 0, 0, 0],
             upper_arm_l=[0, 3, 6, 11, 19, 34, 37, 34, 18, -4, 1, 0],
             forearm_l=[0, -6, -12, -11, -6, 4, 6, 7, 2, -3, 2, 0],
             hand_l=[0, 5, 0, -3, -4, -8, -9, -5, -4, 4, -1, 0]),
        []
    )


def sundown():
    return (
        [(0, 0, 0), (.102, -23, 34), (.222, -53, 17), (.273, -22, 25),
         (.342, 72, 78), (.375, 119, 107), (.423, 131, 119), (.503, 147, 143),
         (.626, 98, 110), (.797, 11, 36), (.965, -7, 17), (DURATION, 0, 0)],
        step(151, 71, 8, .33, 17),
        [0, .105, .214, .276, .326, .375, .412, .52, .683, .847, .976, DURATION],
        dict(chest=[0, -11, 9, 11, -5, -27, -28, -34, -17, 2, -1, 0],
             head=[0, -1, -5, -11, -4, 19, 19, 21, 10, -5, 1, 0],
             upper_arm_l=[0, 9, 2, 4, 18, 32, 38, 36, 21, 0, -2, 0],
             forearm_l=[0, -3, -13, -14, -5, 5, 7, 7, 2, -3, 2, 0],
             hand_l=[0, 3, 1, -1, -4, -7, -9, -5, -3, -1, 2, 0]),
        sword_arm(
            (0, 0, 0, 0, 0), (.076, 29, 14, -49, -1), (.132, 64, 42, -62, -6),
            (.167, 75, 44, -42, 35), (.214, 86, 50, -25, 69), (.276, 89, 52, -20, 73),
            (.326, 99, 39, -24, 77), (.375, 95, 0, -43, 74), (.412, 91, -8, -43, 73),
            (.52, 87, 0, -34, 71), (.663, 85, 7, -26, 62), (.736, 67, 42, -61, 25),
            (.775, 57, 37, -64, -6), (.818, 27, 23, -57, -1), (.897, -3, 8, -16, 0),
            (.976, -8, 1, -6, 0), (1.1, 0, 0, 0, 0),
        )
    )


def daybreak():
    return (
        [(0, 0, 0), (.146, -49, 35), (.214, -24, 77), (.31, 42, 74),
         (.375, 84, 66), (.449, 99, 45), (.543, 86, 18), (.682, 54, 39),
         (.863, 4, 32), (.961, -8, 12), (DURATION, 0, 0)],
        step(89, 46, 6, .305, 12),
        [0, .139, .235, .313, .375, .409, .542, .706, .848, .97, DURATION],
        dict(chest=[0, 6, -12, -19, -15, -13, 4, -5, -7, .3, 0],
             head=[0, -13, 3, 13, 16, 15, 2, 4, 6, -3, 0],
             upper_arm_l=[0, 6, 18, 34, 43, 44, 29, 17, 7, -3, 0],
             forearm_l=[0, 2, 6, 7, 8, 7, 4, 1, -3, 1, 0],
             hand_l=[0, -9, -8, -13, -24, -25, -25, -9, 1, 2, 0]),
        sword_arm(
            (0, 0, 0, 0, 0), (.139, -33, -7, -21, 64), (.235, -35, -7, 32, 69), (.277, 2, 4, 22, 69),
            (.313, 72, 20, -45, 69), (.375, 91, 26, -25, 75), (.409, 97, 29, -26, 76),
            (.542, 99, 46, -22, 75), (.706, 66, 49, -38, 64), (.76, 52, 57, -59, 25),
            (.788, 47, 49, -64, -7), (.834, 24, 23, -52, -2), (.898, 2, 5, -12, 0),
            (.97, -6, -1, -5, 0), (1.1, 0, 0, 0, 0),
        )
    )


def price():
    # Leave one full beat for contact even at double speed on a 24 Hz display.
    # The eyes leave first, leading the turn into the swing.
    return (
        [(0, 0, 0), (.098, -18, 19), (.179, -15, 42), (.234, -9, 57),
         (.305, 38, 82), (.375, 118, 78), (.459, 121, 51), (.615, 65, 42),
         (.798, -3, 38), (.953, -9, 9), (DURATION, 0, 0)],
        step(114, 49, 7, .335, 14),
        [0, .074, .124, .16, .202, .246, .29, .331, .375, .415, .52, .677, .865, .988, DURATION],
        dict(chest=[0, 1, -5, -9, -10, -11, -14, -20, -24, -20, -9, -3, -7, 1, 0],
             head=[0, -7, -13, -15, -13, -10, 2, 14, 19, 20, 14, 4, 1, -1, 0],
             upper_arm_l=[0, 6, 1, -4, -4, -4, 7, 19, 37, 41, 31, 14, 7, -3, 0],
             forearm_l=[0, -14, -20, -18.8, -18.8, -18.8, -14, 11, 4, 3, -2, -5, 2, 3, 0],
             hand_l=[0, 4, 5, 11.8, 11.8, 11.8, 7, -6, -10, -16, -14, -6, -2, -2, 0]),
        sword_arm(
            (0, 0, 0, 0, 0), (.046, 10, 29, -56, -5), (.072, 21, 76, -69, -9),
            (.095, 34, 97, -61, 31), (.124, 44, 96, -80, 55), (.16, 42, 93.5, -74.6, 55),
            (.202, 16, 117.1, -69.2, 55), (.246, -13, 134, -53.1, 55), (.29, -29, 99, -13, 64),
            (.331, 28, 36, -16, 68), (.375, 99, 26, -38, 77), (.415, 101, 31, -33, 76),
            (.52, 104, 33, -25, 75), (.677, 65, 54, -40, 64), (.726, 57, 58, -56, 28),
            (.761, 54, 52, -63, -5), (.82, 32, 26, -64, -2), (.865, 11, 18, -34, 0),
            (.988, -6, -2, 4, 0), (1.1, 0, 0, 0, 0),
        )
    )


def pulse(phrase):
    # The orb inherits the palm. A few pixels of inertia and a delayed lower
    # rim give it weight even when the nearer sleeve passes in front of it.
    lag = 1 if phrase in (plunge, sundown) else -1
    return [(0, 0, 0, 1, 1, 0), (.186, 3, lag * 5, .98, 1.025, -3),
            (.346, -5, -lag * 4, 1.03, .97, 3), (.461, -3, lag * 6, .975, 1.04, 4),
            (.627, 4, -lag * 5, 1.025, .98, -3), (.816, 1, lag * 4, .985, 1.02, -1),
            (DURATION, 0, 0, 1, 1, 0)]


def blade_phrase(phrase):
    hips, soles, beats, body, arm = phrase()
    if phrase == price:
        tracks = [blink(), gesture((.066, "palm_l"), (.71, "hand_l")),
                  offering(beats, [0, .16, .37, .38, .76, 1, .41, 0, 0, 0, 0, 0, 0, 0, 0])]
        tracks += grasp((.098, "oath"), (.29, "tight"), (.717, "loose"))
    else:
        tracks = [blink(), offering([0, DURATION], [0, 0]),
                  gesture((.104, "gather_l"), (.34, "palm_l"), (.678, "hand_l"))]
        if phrase == sundown:
            tracks += grasp((.167, "tight"), (.718, "loose"))
        elif phrase == daybreak:
            tracks += grasp((.076, "tight"), (.747, "loose"))
        else:
            tracks += grasp((.078 if phrase == rise else .062, "tight"),
                            ((beats[-4] + beats[-3]) / 2, "loose"))
    tracks += legs(hips, steps=soles)
    tracks += rotate(beats, **body) + arm
    # Cloth continues past the stop of the wrist. The strong downward stroke
    # catches the sash at the bottom, the rising stroke at the top.
    down = phrase in (plunge, sundown)
    pull = 1 if down else -1
    tracks += follow([0, .163, .292, .39, .523, .677, .855, .979, DURATION], CLOTH_LAG,
                     hair=[0, 4, -3, -12, -4, 6, -3, .8, 0],
                     hair_mid=[0, 4, -3, -9, -5, 9, -2, .6, 0],
                     hair_tail=[0, 4, 1, -9, -8, 8, -4, .3, 0],
                     braid=[0, 7, 3, -21, -3, 17, -6, 3, 0],
                     braid_tip=[0, 9, -4, -11, -4, 11, -8, 3, 0],
                     robe=[0, 6, -6, -8, -4*pull, 7, -1, -.8, 0],
                     hem_r=[0, 6, -8, -15, -6, 7, -6, .6, 0],
                     hem_l=[0, 6, 3, 5, 5*pull, 7, -2, 1, 0],
                     cords=[0, 19, -7, -23, -4*pull, 19, -10, 4, 0],
                     tassels=[0, 7, 3, -13, -9, 17, -4, 2, 0])
    tracks += blood_mass(pulse(phrase))
    tracks += beads("drop_r", (.264, 31, -13, .04), (.421, 79, 44, .69),
                    (.548, 113, 19, .77), (.694, 87, -21, .52), (.78, 36, -9, .13))
    tracks += beads("drop_top", (.29, -16, 38, .09), (.457, -25, 107, .48),
                    (.607, 21, 91, .59), (.712, 7, 42, .09))
    tracks += accent("edge", .312, IMPACT, .554, (67, 87), (-14, -22), (2.9, 1.9), -111)
    return clip(DURATION, tracks, event=("attack_hit", IMPACT))


# The native Attack command owns one track. Each window starts before the
# animator calculates its return to idle. The impact remains local to that take.
PHRASES = (rise, plunge, sundown, daybreak, price)


def sequence():
    result = {"duration": round(DURATION * len(PHRASES), 6), "loop": False, "events": []}
    lanes = {}
    for i, phrase in enumerate(PHRASES):
        offset = i * DURATION
        clip = blade_phrase(phrase)
        for event in clip["events"]:
            result["events"].append({"name": event["name"], "t": round(offset + event["t"], 6)})
        for track in clip["tracks"]:
            target = {name: v for name, v in track.items() if name != "keys"}
            lane = lanes.setdefault(tuple(target.items()), dict(target, keys=[]))["keys"]
            for key in track["keys"]:
                t = round(offset + key["t"], 6)
                if lane and lane[-1]["t"] == t:
                    lane.pop()
                lane.append(dict(key, t=t))
    result["tracks"] = list(lanes.values())
    return result
