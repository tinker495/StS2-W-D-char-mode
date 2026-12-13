"""Solve the melee attacks and assemble the shared Track 0 attack windows."""

import math

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator

from author_rig import FAR_HAND_ROLL, TRAIL_STEPS, channel, face, shortest, weapon_flip_tracks
from garment import support_garment
from kinematics import Pose, add, delta, heading, turn
from sampling import Phrasing, bake, mix, sample_times, smooth


DURATION = 1.05
IMPACT = .54
CATCH = .31
RELEASE = .705
TURN_IN = .268
TURN_OUT = .742
REVERSED_TIP = (238.0, 122.4)
FRONT_TIP = (334, 108)
LEVEL_SHAFT = -96.5

# Seconds and offsets in the 1152 × 1728 base painting. The front grip follows
# the wood between catches. Both soles roll about their painted low points.
CHANNELS = (
    "dx", "down", "lean", "head", "gx", "lift", "shaft",
    "front", "lead", "leading", "back", "trail", "trailing",
)
#    time    hip x, y    torso, head    grip x, y, turn    lead x, lift, turn    rear x, lift, turn
THRUST = (
    (0.000,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0),
    (0.045,    8,    8,   -4,    3,  -17,  -26,    8,    0,    0,    0,    0,    0,    0),
    (0.085,    7,   14,   -4,    4,  -40,  -48,   14,    0,    0,    0,    0,    0,    0),
    (0.156,  -37,   40,   10,   -6,  -78,  -26,  -32,    0,    0,    0,    0,    0,    0),
    (0.215,  -89,   59,   18,  -11,    4,   48,  -74,    0,    0,    0,    0,    0,    0),
    (0.254, -105,   61,   16,   -8,  140,   62,  -90,   -5,   24,   -5,    0,    0,    0),
    (0.295, -115,   51,   13,   -9,  196,   44,  -93,  -14,   62,  -17,    0,    0,    0),
    (0.310, -122,   50,   12,   -8,  186,   49,  -94,  -20,   79,  -19,    0,    0,    0),
    (0.354, -148,   67,    6,   -3,  121,   77,  -98,  -45,  103,  -20,    0,    0,    0),
    (0.399, -176,  121,   -4,    5,   85,  126, -100,  -52,   78,  -14,    0,    0,    0),
    (0.426, -174,  157,  -16,   11,  132,  158,  -98,  -28,   60,   -4,    0,    0,    0),
    (0.453, -116,  175,  -26,   16,  214,  164,  -95,   45,   46,    4,    0,    0,    0),
    (0.480,   22,  173,  -35,   20,  385,  142,  -94,  174,   43,    9,    0,    0,    0),
    (0.503,  181,  166,  -41,   22,  550,  117,  -94,  337,   37,    5,    7,    0,   -9),
    (0.523,  311,  163,  -45,   24,  722,  101,  -94,  432,    5,    0,   45,    2,  -26),
    (0.540,  375,  165,  -47,   25,  827,  117,  -95,  460,    0,    0,   88,   11,  -34),
    (0.550,  376,  165,  -47,   25,  827,  117,  -95,  460,    0,    0,   89,   11,  -34),
    (0.578,  377,  166,  -47,   25,  827,  117,  -95,  460,    0,    0,  101,   10,  -32),
    (0.607,  391,  179,  -48,   27,  805,  125,  -96,  460,    0,    0,  136,    4,  -23),
    (0.639,  368,  178,  -42,   25,  774,  150,  -99,  460,    0,    0,  135,    0,  -20),
    (0.672,  292,  158,  -29,   19,  607,  170, -105,  454,    9,    0,   88,   20,  -13),
    (0.705,  183,  115,  -10,    9,  442,  130, -106,  391,   87,   -3,   32,    9,   -5),
    (0.740,   75,   60,    5,   -2,  255,   65,  -94,  280,  119,   -9,    0,    0,    0),
    (0.778,   10,   32,   11,   -7,  176,   31,  -65,  205,  136,  -13,    0,    0,    0),
    (0.820,  -31,   44,   10,   -7,   48,   34,  -32,   87,  111,   -5,    0,    0,    0),
    (0.871,  -46,   70,    0,    1,  -58,   39,   -4,    0,    0,    0,    0,    0,    0),
    (0.914,  -27,   47,   -5,    4,  -44,   10,    8,    0,    0,    0,    0,    0,    0),
    (0.977,    5,    7,    2,   -1,    0,   -8,    3,    0,    0,    0,    0,    0,    0),
    (1.050,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0),
)

DOWNSLASH = (
    (0.000,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0),
    (0.050,   -9,    9,    3,   -2,  -12,  -18,    8,    0,    0,    0,    0,    0,    0),
    (0.088,  -19,   18,    6,   -3,  -32,  -30,   10,    0,    0,    0,    0,    0,    0),
    (0.160,  -50,   52,    9,   -6,  -67,   31,  -41,    0,    0,    0,    0,    0,    0),
    (0.225,  -77,  120,   -4,    0,    9,  159,  -84,    0,    0,    0,    0,    0,    0),
    (0.266,  -89,  164,  -15,   11,  220,  214,  -97,    0,    0,    0,    0,    0,    0),
    (0.296, -100,  185,  -21,   16,  257,  232, -101,    0,    0,    0,    0,    0,    0),
    (0.320,  -98,  164,  -17,   12,  254,  207, -100,    5,   20,   -5,    0,    2,   -8),
    (0.355,  -63,   46,   -5,    0,  248,   73,  -90,    4,  152,  -19,    0,   10,  -25),
    (0.395,    0, -137,    8,  -11,  298,  -81,  -70,   26,  334,  -20,  -54,  167,  -39),
    (0.429,   73, -201,    5,  -11,  379, -151,  -59,   75,  394,  -21,  -92,  308,  -45),
    (0.452,  126, -186,   -4,   -3,  437, -169,  -61,  155,  377,  -11,  -97,  384,  -54),
    (0.476,  184, -125,  -16,    5,  525, -158,  -71,  273,  311,    1,  -84,  369,  -55),
    (0.500,  241,  -34,  -29,   11,  634,  -70,  -87,  382,  195,    5,  -66,  282,  -51),
    (0.524,  300,   76,  -41,   19,  721,   72, -108,  436,   77,    4,  -49,  201,  -47),
    (0.540,  329,  150,  -44,   23,  762,  142, -119,  440,    0,    0,  -25,  142,  -42),
    (0.550,  329,  151,  -44,   23,  762,  142, -119,  440,    0,    0,  -23,  134,  -42),
    (0.580,  330,  152,  -44,   24,  762,  142, -119,  440,    0,    0,  -16,  111,  -40),
    (0.609,  336,  193,  -45,   26,  745,  176, -123,  440,    0,    0,   19,   28,  -25),
    (0.646,  308,  171,  -32,   19,  682,  178, -118,  440,    0,    0,   60,    0,  -15),
    (0.682,  249,  143,  -17,    9,  536,  150, -111,  437,    0,    0,   60,   14,    1),
    (0.705,  191,  102,   -7,    2,  451,  100, -100,  394,   72,   -1,   40,   23,    0),
    (0.751,   92,   55,    7,   -3,  263,   70,  -84,  308,  124,  -10,    0,    0,    0),
    (0.812,    1,   44,    9,   -6,   61,   20,  -41,  137,  126,    7,    0,    0,    0),
    (0.865,  -30,   64,    3,   -3,  -35,   29,  -15,   19,   27,    6,    0,    0,    0),
    (0.903,  -32,   60,   -4,    2,  -47,   27,    7,    0,    0,    0,    0,    0,    0),
    (0.973,   -7,    8,   -2,    1,  -10,  -11,    3,    0,    0,    0,    0,    0,    0),
    (1.050,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0),
)

UPSLASH = (
    (0.000,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0),
    (0.055,    2,    5,    4,   -3,  -11,  -12,    9,    0,    0,    0,    0,    0,    0),
    (0.085,    0,    7,    7,   -4,  -22,  -30,   12,    0,    0,    0,    0,    0,    0),
    (0.160,  -33,   18,   15,   -9,  -57,    1,  -39,    0,    0,    0,    0,    0,    0),
    (0.225,  -61,   32,   14,   -8,   -8,   86,  -85,    0,    0,    0,    0,    0,    0),
    (0.269,  -89,   54,    9,   -4,  161,   95, -100,   -8,   18,   -4,    0,    0,    0),
    # Keep the brush at the near elbow. Delay the dip until the raised knee
    # clears the far glove so both hands can stay on the shaft.
    (0.308, -121,   87,    7,   -6,  176,  108, -101,   -9,   35,  -11,    0,    0,    0),
    (0.350, -136,  137,    1,   -2,  170,  146, -102,    4,   56,  -12,    0,    0,    0),
    (0.392, -119,  177,  -12,    9,  220,  181, -105,   60,   44,   -8,    0,    0,    0),
    (0.424,  -67,  190,  -24,   16,  306,  205, -111,  166,   39,    1,    0,    0,    0),
    (0.460,   42,  192,  -35,   21,  452,  225, -121,  294,   23,    6,    0,    0,    0),
    (0.486,  140,  186,  -36,   23,  545,  220, -120,  343,    0,    0,    0,    0,    0),
    (0.506,  210,  162,  -32,   21,  618,  185, -115,  343,    0,    0,    0,    0,   -3),
    (0.525,  258,  136,  -27,   17,  670,  137, -107,  343,    0,    0,   10,    0,  -11),
    (0.540,  276,  115,  -21,   14,  695,   96,  -96,  343,    0,    0,   25,    0,  -19),
    (0.567,  279,  114,  -20,   14,  695,   95,  -96,  343,    0,    0,   25,    0,  -20),
    (0.587,  280,   90,  -10,    9,  676,   63,  -77,  343,    0,    0,   51,    5,  -23),
    (0.619,  264,   78,    4,    2,  600,   26,  -61,  343,    0,    0,   62,   10,  -26),
    (0.647,  226,   87,   11,   -4,  519,   24,  -51,  343,    0,    0,   59,    8,  -23),
    (0.674,  186,  108,   15,   -6,  447,   36,  -46,  343,    0,    0,   35,    5,  -12),
    (0.705,  135,  112,   13,   -5,  394,   62,  -44,  298,   37,   -3,    0,    0,    0),
    (0.738,   79,  108,    5,    0,  350,   65,  -44,  245,   61,   -7,    0,    0,    0),
    (0.770,   31,  110,   -3,    4,  217,   96,  -41,  193,   67,   -6,    0,    0,    0),
    (0.815,   -4,   86,   -6,    5,   84,   78,  -25,   71,   61,    3,    0,    0,    0),
    (0.860,  -23,   52,   -1,    1,  -41,   33,   -3,    4,   11,    5,    0,    0,    0),
    (0.897,  -23,   32,    4,   -3,  -46,   -1,   11,    0,    0,    0,    0,    0,    0),
    (0.965,    4,    2,    2,   -1,   -1,  -10,    4,    0,    0,    0,    0,    0,    0),
    (1.050,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0),
)


class Attack:
    order = ((.110, "tucked"), (.895, None))
    eyes = [(0, "neutral"), (.085, "attack"), (.804, "neutral")]

    # Before the catch and after release the free arm must not chase the wood.
    reach = Phrasing(
        [0, .052, .085, .16, .23, .285, .31, .375, .430, .462, .488, .512, .528, .540, .556, .598, .650, .705, .765, .865, .965, 1.05],
        upper=[0, -1.3, -3.2,  -13, -25, -36,  -39, -39,  -39,  -39,  -35,  -27,  -21,  -18,  -17,  -17,  -17,  -16,  -13,   -6,  -.6,   0],
        elbow=[0, 2.8,    7,   21,  42,  59,   64,  64,   64,   64,   60,   50,   41,   37,   35,   35,   34,   32,   24,   11,    1,   0],
        palm=[0,   0,   -1,   -3,  -6,  -8,   -8,  -8,   -8,   -8,   -7,   -5,   -3,   -3,   -3,   -3,   -3,   -3,   -2,    2,    0,   0],
    )
    offhand = Phrasing(
        [0, .185, .232, .274, .296, .310, .705, .731, .766, .805, 1.05],
        bend=[0, 0, -11, -9, 2, 12, 12, -10, -6, 0, 0],
    )

    # Keep the freed glove on an arc in front of the shoulder. A straight path
    # to rest would pass through the shoulder and invert the elbow in projection.
    release_arc = Phrasing([.705, .718, .737, .760, .788, .814, .848, .885, .925, .950],
        upper_arm_l=[84, 82, 73, 51, 28, 11, -4, -6, 1, 2],
        forearm_l=[181, 181, 164, 125, 82, 49, 19, 6, 5, 3],
        hand_l=[161, 161, 151, 122, 82, 44, 9, -3, 6, 3])

    flare = {
        "thrust": Phrasing([.19, .254, .31, .354, .399, .426, .453, .48, .503, .54, .578, .607, .639, .672, .705, .74, .778, .82],
            knee=[90, 140, 198, 244, 259, 273, 284, 304, 301, 291, 281, 279, 271, 266, 255, 217, 191, 113],
            rise=[-66, -114, -144, -151, -170, -182, -183, -180, -179, -166, -165, -159, -157, -144, -135, -127, -124, -89],
            fall=[-45, -65, -96, -119, -120, -113, -120, -116, -107, -101, -90, -106, -119, -125, -132, -122, -104, -74]),
        "downslash": Phrasing([.19, .245, .302, .340, .366, .408, .449, .485, .530, .568, .610, .645, .690, .745, .79, .85],
            knee=[113, 160, 195, 254, 285, 270, 245, 201, 197, 216, 243, 226, 183, 195, 156, 95],
            rise=[-75, -135, -164, -180, -179, -142, -143, -149, -145, -159, -183, -158, -108, -126, -94, -52],
            fall=[-51, -60, -96, -119, -120, -113, -120, -116, -107, -105, -110, -99, -101, -108, -79, -47]),
        "upslash": Phrasing([.21, .28, .35, .396, .43, .452, .475, .496, .51, .54, .565, .62, .674, .735, .82],
            knee=[120, 186, 213, 249, 257, 256, 272, 287, 276, 229, 189, 126, 166, 196, 160],
            rise=[-84, -132, -167, -193, -179, -164, -174, -177, -156, -90, -84, -58, -77, -118, -95],
            fall=[-34, -71, -118, -149, -150, -139, -124, -110, -106, -87, -85, -74, -89, -94, -50])
    }

    def __init__(self, actor, name, rows):
        self.actor = actor
        self.canvas = actor.canvas
        self.bones = actor.bones
        self.name = name
        self.tip = FRONT_TIP if name == "upslash" else REVERSED_TIP
        self.beats = [row[0] for row in rows]
        columns = dict(zip(CHANNELS, zip(*(row[1:] for row in rows)), strict=True))
        reach = [self.reach.at(t) for t in self.beats]
        for key in ("upper", "elbow", "palm"):
            columns[key] = [pose[key] for pose in reach]
        self.phrase = Phrasing(self.beats, **columns)
        self.soles = {
            name: hull - self.bones["foot_" + name[-1]]["pivot"]
            for name, _, hull in actor.ground.items if name in ("boot_l", "boot_r")
        }

    def feet(self, p, t, k):
        for side, dx, lift, deg in [
            ("l", k["front"], k["lead"], k["leading"]),
            ("r", k["back"], k["trail"], k["trailing"]),
        ]:
            ankle = "foot_" + side
            points = self.soles["boot_" + side]
            x, y = self.bones[ankle]["pivot"]
            rad = math.radians(deg)
            depth = max(math.cos(rad) * points[:, 1] - math.sin(rad) * points[:, 0])
            # The lead sole starts on a different floor plane in the standing painting.
            base = 32 * smooth((t - .285) / .10) * (1 - smooth((t - .68) / .18)) if side == "l" else 0
            target = (x + dx, y + max(points[:, 1]) - depth + base - lift)
            p.solve_two("thigh_" + side, "shin_" + side, ankle, target)
            p.orient(ankle, deg)

    def pose(self, t):
        k = self.phrase.at(t)
        p = Pose(self.canvas)
        p.moves["pelvis"] = (k["dx"], k["down"])
        p.angles.update(pelvis=k["lean"] * .25, chest=k["lean"] * .75, head=k["head"])
        self.feet(p, t, k)
        self.arms(p, t, k)
        self.follow(p, t, k)
        self.drape(p, t, k)
        return self.actor.articulate_pauldrons(p)

    def weapon_arm(self, p, t, k, slide):
        axis = turn(delta(self.actor.front_grip, self.actor.rear_grip), LEVEL_SHAFT)
        tucked = smooth((t - .105) / .088) * (1 - smooth((t - .88) / .09))
        # The wrist rolls over the grip while the fingers slide. Leaving it
        # underneath would fold the glove back into the bracer on the sweep.
        roll = smooth((t - .128) / .104) * (1 - smooth((t - .772) / .126))
        reach = k["gx"], k["lift"] + k["gx"] * axis[1] / axis[0]
        # Register the thumb notch to the shaft as the wrist passes below.
        underarm = smooth((t - .244) / .039) * (1 - smooth((t - .724) / .040))
        hand = k["shaft"] + 225 * roll + 93 * underarm
        flex = smooth((t - .17) / .048) * (1 - smooth((t - .79) / .06))
        flex *= 1 - .32 * 4 * underarm * (1 - underarm)
        self.actor.slide_grip(p, reach, hand, k["shaft"], slide, tucked, flex * (.68 - .30 * underarm))
        self.actor.roll_elbow(p, smooth((t - .045) / .18) * (1 - smooth((t - .845) / .18)))
        # The breadth of the fist narrows through the two edge views.
        # Local X carries the shaft contact and keeps its full length.
        turn_distance = min(abs(t - TURN_IN), abs(t - TURN_OUT))
        if turn_distance < .032:
            p.scales["hand_r"] = (1, .86 + .14 * smooth(turn_distance / .032))

    def arms(self, p, t, k):
        # Choke back on the wood while bringing it down. The slide finishes
        # before the front fist closes, and only resumes after it lets go.
        slide = smooth((t - .095) / .205) * (1 - smooth((t - RELEASE) / .265))
        self.weapon_arm(p, t, k, slide)
        p.angles.update(upper_arm_l=k["upper"], forearm_l=k["elbow"])
        caught = smooth((t - .159) / .133) * (1 - smooth((t - RELEASE - .015) / .12))
        # Counter the attachment's local turn to keep the painted knuckles
        # registered to the wood as the wrist rolls underneath.
        grip_angle = k["shaft"] + FAR_HAND_ROLL
        hand_angle = mix(p.frame("forearm_l")[1] + k["palm"], grip_angle, caught)
        offset = turn((self.canvas.palm_reach, 0), self.canvas.rotation["hand_l"] + hand_angle)
        locked_wrist = delta(p.transform("weapon", self.actor.front_grip), offset)
        free_wrist = p.frame("hand_l")[0]
        if t < CATCH:
            # Reach to the catch before the moving timber arrives. Chasing its
            # earlier position would tuck the elbow hard against the shoulder.
            guide = (821, 947)
            joined = smooth((t - .249) / .043)
            locked_wrist = tuple(mix(a, b, joined) for a, b in zip(guide, locked_wrist))
        elif t > RELEASE:
            # Let the open hand fall away instead of following the climbing
            # shaft toward the face after release.
            leave = smooth((t - RELEASE - .012) / .073)
            locked_wrist = tuple(mix(a, b, leave) for a, b in zip(locked_wrist, free_wrist))
        wrist = tuple(mix(a, b, caught) for a, b in zip(free_wrist, locked_wrist))
        # The far clavicle drops under the small pauldron at the coil reversal.
        # Solve to the same wood mark after the sleeve has settled into place.
        shoulder_load = smooth((t - .40) / .032) * (1 - smooth((t - .462) / .038))
        if shoulder_load:
            p.moves["upper_arm_l"] = (0, 5 * shoulder_load)
        p.solve_two("upper_arm_l", "forearm_l", "hand_l", wrist)
        p.orient("hand_l", hand_angle)
        if self.name == "upslash" and RELEASE < t < .944:
            strength = smooth((t - RELEASE) / .013) * (1 - smooth((t - .876) / .068))
            arc = self.release_arc.at(t)
            free = {n: p.frame(n)[1] for n in arc}
            for n in ("upper_arm_l", "forearm_l", "hand_l"):
                p.orient(n, free[n] + strength * shortest(arc[n] - free[n]))
        p.moves["sleeve_l"] = turn((-28 * caught, 10 * caught), -p.angles["forearm_l"])
        p.scales["sleeve_l"] = (1 + .09 * caught, 1 + .08 * caught)
        p.angles["fingers_l"] = self.offhand.at(t)["bend"]

    def follow(self, p, t, k):
        self.actor.follow(p, self.phrase, t, k)
        # The weight moves underneath the loose cloth first. The two ribbon
        # tails have different trailing lengths through the fast reversal.
        hip_travel = k["dx"] - self.phrase.at(t - .065)["dx"]
        shaft_travel = k["gx"] - self.phrase.at(t - .052)["gx"]
        settle = smooth((DURATION - t) / .09)
        for cloth, factor in (("coat_back", .055), ("coat_r", .075), ("coat_l", .10), ("hair_l", .018)):
            p.angles[cloth] -= factor * hip_travel * settle
        p.angles["ribbon_long"] += .042 * shaft_travel * settle
        p.angles["ribbon_short"] += .029 * shaft_travel * settle
        p.angles["pouch"] -= .055 * hip_travel * settle
        # Both tails drop under gravity as the shaft returns past the
        # cheek. The long tail catches the wind a fraction later.
        drop = smooth((t - .695) / .09) * (1 - smooth((t - .804) / .12))
        p.angles["ribbon"] += 7 * drop
        p.angles["ribbon_long"] += 14 * drop
        p.angles["ribbon_short"] += 9 * drop
        p.angles["ribbon_long_tip"] += 10 * smooth((t - .73) / .085) * (1 - smooth((t - .83) / .14))

        before = self.phrase.at(t - .06)
        f = smooth((DURATION - t) / .12)
        lean = before["lean"] - k["lean"]
        fall = before["down"] - k["down"]
        stride = before["dx"] - k["dx"]
        p.angles["hat_tip"] += (-.049 * fall + .16 * lean) * f
        p.angles["hat_tip"] = 27 * math.tanh(p.angles["hat_tip"] / 27)
        p.angles["hair_r"] += (.048 * fall - .023 * stride) * f
        p.angles["hair_l"] += (-.064 * fall + .02 * stride) * f
        # The far lock runs into the back of the hat on a fast landing.
        if p.angles["hair_l"] > 20:
            p.angles["hair_l"] = 20 + 9 * math.tanh((p.angles["hair_l"] - 20) / 9)
        for name, drag in (("ribbon_long", .08), ("ribbon_short", .05),
                           ("ribbon_long_tip", .10), ("ribbon_short_tip", .06)):
            p.angles[name] += drag * fall * f

    def fit_coat(self, p, k):
        # Give the knees a clean opening on the way up. The back and both
        # front panels share the same seam so they compress together.
        compress = smooth((k["down"] - 118) / 110)
        if compress:
            for name in ("coat_l", "skirt_hem_l", "coat_r", "skirt_hem_r", "coat_back"):
                p.scales[name] = (1 - .14 * compress, 1)
        support_garment(p)
        for name in ("coat_l", "coat_r"):
            x, y = p.moves[name]
            if name == "coat_r":
                x -= .56 * max(x - 145, 0)
            p.moves[name] = (x, y + .92 * max(-150 - y, 0))

    def drape(self, p, t, k):
        self.fit_coat(p, k)
        opening = smooth((t - .28) / .10) * (1 - smooth((t - .73) / .12))
        x, y = p.moves["skirt_hem_l"]
        p.moves["skirt_hem_l"] = (x + 38 * opening, y - 55 * opening)
        x, y = p.moves["coat_l"]
        p.moves["coat_l"] = (x + 11 * opening, y)
        band = smooth((t - .201) / .086) * (1 - smooth((t - .745) / .09))
        if band:
            key = self.flare[self.name].at(t)
            x, y = p.moves["coat_l"]
            p.moves["coat_l"] = (mix(x, key["knee"], band), mix(y, key["rise"], band))
            x, y = p.moves["skirt_hem_l"]
            p.moves["skirt_hem_l"] = (x, mix(y, key["fall"], band))
            p.angles["coat_l"] *= 1 - .57 * band
            p.angles["skirt_hem_l"] *= 1 - .40 * band
        if self.name == "thrust":
            # Carry the narrow edging over the knee while the near half streams back.
            release = smooth((t - .342) / .123) * (1 - smooth((t - .59) / .147))
            for bone in ("coat_l", "skirt_hem_l"):
                p.angles[bone] *= 1 - .88 * release
            x, y = p.moves["skirt_hem_l"]
            p.moves["skirt_hem_l"] = (x + 38 * release, y - 26 * release)
        if self.name == "downslash":
            # The trailing leg lifts clear of the near coat at the apex.
            kick = smooth((t - .336) / .092) * (1 - smooth((t - .603) / .086))
            x, y = p.moves["skirt_hem_r"]
            p.moves["skirt_hem_r"] = (x - 20 * kick, y - 131 * kick)
            x, y = p.moves["coat_r"]
            p.moves["coat_r"] = (x - 84 * kick, y - 36 * kick)
            p.angles["coat_r"] -= 4 * kick
            p.angles["skirt_hem_r"] -= 2 * kick

    thrust_fx_phrase = Phrasing(
        [0, .453, .495, .515, .530, .540, .560, .600, .650, 1.05],
        streak_sx=   [.26, .28,  .92, 1.27, 1.42, 1.51, 1.55, 1.28, .80, .80],
        streak_sy=   [.28, .34, 1.17, 1.41, 1.54, 1.47, 1.08,  .42, .05, .05],
        streak_drift=[0, 0, 7, 13, 16, 21, 80, 158, 201, 201],
        flash_sx=    [.08, .08, .08, .23,  .77, 1.43, 1.67, 1.91, 1.92, 1.92],
        flash_sy=    [.06, .06, .06, .15,  .85, 1.38, 1.18,  .56,  .08,  .08],
        flash_drift= [0, 0, 0, 0, 0, 0, 29, 86, 103, 103],
    )

    def thrust_light(self, times, poses):
        # The line narrows and passes through the point as the wrist stops.
        axis = turn(delta(self.actor.front_grip, self.actor.rear_grip), LEVEL_SHAFT)
        length = math.hypot(*axis)
        ux, uy = axis[0] / length, axis[1] / length
        impact = poses[times.index(IMPACT)].transform("weapon", self.tip)
        for t, p in zip(times, poses):
            point = p.transform("weapon", self.tip) if t < IMPACT else impact
            fx = self.thrust_fx_phrase.at(t)
            streak, flash = fx["streak_drift"], fx["flash_drift"]
            p.place("thrust_streak", add(point, (ux * streak, uy * streak + 8)))
            p.place("thrust_flash", add(point, (ux * flash, uy * flash)))
            p.angles["thrust_streak"] = p.angles["thrust_flash"] = heading(axis)
            p.scales["thrust_streak"] = (fx["streak_sx"], fx["streak_sy"])
            p.scales["thrust_flash"] = (fx["flash_sx"], fx["flash_sy"])
        return light("thrust_streak", "thrust_streak", [
            (.453, 0), (.504, .81), (.536, .97), (.568, .78), (.609, .25), (.643, 0)
        ]) + light("thrust_flash", "thrust_flash", [
            (.507, 0), (.530, .58), (.540, 1), (.558, .94), (.593, .43), (.633, 0)
        ])

    slash_flash = Phrasing(
        [.45, .47, .496, .515, .536, .54, .555, .569, .585, .61, .642, .66],
        size=[.25, .25, .28, .31, .85, 1.18, 1.06, .86, .55, .24, .05, .01],
        glow=[.18, .18, .19, .22, .81, 1.00, .85, .56, .24, .07, .03, .01],
    )

    downstroke = [(.454, 0), (.48, .35), (.519, .69), (.54, .90), (.57, .57), (.604, .13), (.621, 0)]

    flash_alpha = [(.509, 0), (.54, 1), (.557, .94), (.589, .49), (.621, .09), (.64, 0)]

    def slash_light(self, times, poses, *lead_in):
        down = self.name != "upslash"
        tip = np.round([p.transform("weapon", self.tip) for p in poses], 2)

        def at(t):
            return np.array([np.interp(t, times, v) for v in tip.T])

        impact = at(IMPACT)
        for t, p in zip(times, poses):
            fx = self.slash_flash.at(t)
            # Carry the flash a short distance along the incoming tangent.
            end = min(IMPACT, max(.47, t))
            d = at(end) - at(end - .041)
            travel = 56 * smooth((t - IMPACT) / .076)
            p.place("cut_flash", tuple(impact + d * (travel / np.linalg.norm(d))))
            p.orient("cut_flash", heading(d))
            p.scales["cut_flash"] = (1.22 * fx["size"], .9 * fx["glow"])
        wake = (self.downstroke if down else
                [(.455, 0), (.485, .38), (.531, .83), (.54, .94), (.567, .84), (.60, .79),
                 (.628, .55), (.666, .12), (.693, 0)])
        tracks = light("cut_arc", "cut_light", *lead_in, wake)
        tracks += light("cut_flash", "cut_flash", self.flash_alpha)
        mesh = self.actor.rig["skins"]["default"]["cut_arc"]["cut_light"]
        pivot = self.bones["cut_arc"]["pivot"]
        keys = bent_streak(np.column_stack((times, tip)), mesh, pivot, down, wake[0][0], wake[-1][0])
        return tracks, keys

    def deformations(self, trail):
        if trail:
            yield "cut_arc", "cut_light", trail

    def offhand_tracks(self):
        return [
            channel("cuff_lip_l", "attachment", [(0, None), (.207, "lip"), (CATCH, None), (RELEASE, "lip"), (.779, None)], slot=True),
            channel("hand_l", "attachment", [(0, "hand_l"), (.207, "catch"), (CATCH, "grip"),
                    (RELEASE, "catch"), (.779, "hand_l")], slot=True),
            channel("wrap_l", "attachment", [(0, None), (.286, "catch"), (CATCH, "grip"),
                    (RELEASE, "catch"), (.726, None)], slot=True),
        ]

    def compile(self):
        beats = self.beats + [TURN_IN, TURN_OUT, *self.offhand.times]
        times = sample_times(DURATION, 192, beats)
        poses = [self.pose(t) for t in times]
        # The spell needs a quiet casting pose, then a short accent on contact.
        cry, close = {
            "thrust": (.442, .68), "downslash": (.427, .68),
            "upslash": (.466, .68), "spell": (.494, .617),
        }[self.name]
        grips = melee_hand_tracks() + self.offhand_tracks()
        extras = face(self.eyes, [(0, "neutral"), (.139, "closed"), (cry, "attack"),
                                  (close, "closed"), (.86, "neutral")])
        if self.name != "upslash":
            extras += weapon_flip_tracks(.145, .82)
        if self.name == "thrust":
            effects, deform = self.thrust_light(times, poses), []
        else:
            effects, deform = self.slash_light(times, poses)
        return bake(times, poses, beats) + extras + grips + effects, deform


def melee_hand_tracks():
    return [
        channel("forearm_l", "attachment", [(0, "grasp")], slot=True),
        channel("hand_r", "attachment", [(0, "hand_r"), (.156, "side"), (.174, "roll"),
                (.194, "hang"), (.25, "turn"),
                (TURN_IN, "thrust"), (TURN_OUT, "turn"), (.764, "hang"),
                (.812, "roll"), (.839, "side"), (.862, "hand_r")], slot=True),
        channel("cuff_lip_r", "attachment", [(0, None), (.156, "lip"), (.862, None)], slot=True),
    ]


def light(slot, attachment, *pulses):
    # Detach between pulses so a brush can change shape while it is hidden.
    visible, intensity = [(0, None)], [(0, [0])]
    for pulse in pulses:
        visible.extend([(pulse[0][0], attachment), (pulse[-1][0], None)])
        intensity.extend((t, [alpha]) for t, alpha in pulse)
    return [channel(slot, "attachment", visible, slot=True),
            channel(slot, "alpha", intensity, slot=True)]


def bent_streak(points, mesh, pivot, down, first, last):
    """Resample the painted tip path by distance so pausing at the hit never pinches the ribbon."""
    active = points[(points[:, 0] >= first - .032) & (points[:, 0] <= (IMPACT if down else .647))]
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(active[:, 1:], axis=0), axis=1))]
    progress = PchipInterpolator(active[:, 0], length)
    # Very close samples give unstable normals as the blade stops.
    anchors = [0]
    for i, d in enumerate(length[1:-1], 1):
        if d > length[anchors[-1]] + 120 and length[-1] - d > 85:
            anchors.append(i)
    anchors.append(len(length) - 1)
    curve = CubicSpline(length[anchors], active[anchors, 1:], bc_type="natural")
    rest = np.array([[v[0]["x"], v[0]["y"]] for v in mesh["weights"]])
    columns = np.rint(np.array(mesh["uvs"][::2]) * TRAIL_STEPS).astype(int)
    offsets = 2 * np.array(mesh["uvs"][1::2]) - 1
    result = []
    for t in sorted({first, last, IMPACT, *(round(float(s), 6) for s in np.arange(first, last, .005))}):
        end = progress(min(t, active[-1, 0]))
        start = progress(max(t - (.071 if down else .104), active[0, 0]))
        d = np.linspace(min(start, end - 68), end, TRAIL_STEPS + 1)
        slope = curve(d, 1)
        tangent = slope / np.linalg.norm(slope, axis=1)[:, None]
        normal = np.stack([-tangent[:, 1], tangent[:, 0]], axis=1)
        middle = curve(d)
        width = (96 if down else 115) * (.44 + .56 * smooth((t - first) / .042))
        width *= 1 - .8 * smooth((t - (last - .065)) / .065)
        # Taper the lower turn before it touches the floor.
        width *= 1 - .65 * np.clip((middle[:, 1] - 1380) / 155, 0, 1)
        rows = middle[columns] + (normal * width[:, None])[columns] * offsets[:, None]
        local = np.column_stack((rows[:, 0] - pivot[0], pivot[1] - rows[:, 1]))
        result.append({"t": t, "vertices": np.round((local - rest).ravel(), 4).tolist()})
    return result


def attack_timeline(actor, draw_offsets, special_attacks):
    """Each native attack entry plays just one window. Shared endpoints keep interrupted poses mixable."""
    tracks, orders, events, deforms = {}, [], [], {}
    takes = [Attack(actor, "thrust", THRUST), Attack(actor, "downslash", DOWNSLASH),
             Attack(actor, "upslash", UPSLASH), *special_attacks]
    for i, take in enumerate(takes):
        start = round(i * DURATION, 9)

        def offset(keys):
            return [{**key, "t": round(key["t"] + start, 9)} for key in keys]

        motion, deform = take.compile()
        for lane in motion:
            key = (lane.get("slot"), lane.get("bone"), lane["property"])
            dest = tracks.setdefault(key, {**lane, "keys": []})["keys"]
            keys = offset(lane["keys"])
            if dest and lane["property"] == "rotate":
                # A later use of a shared flash must not turn it during a
                # take with no rotation keys of its own.
                if dest[-1]["t"] < start:
                    dest[-1]["ease"] = "stepped"
                # Continuing a full revolution across the cut avoids an entire
                # reverse spin in the last interpolation interval of a take.
                turns = round((dest[-1]["v"][0] - keys[0]["v"][0]) / 360)
                if turns:
                    for frame in keys:
                        frame["v"] = [frame["v"][0] + 360 * turns]
            if dest and dest[-1]["t"] == start:
                dest.pop()
            dest.extend(keys)
        orders.extend(offset([{"t": t, "offsets": draw_offsets(broom=broom) if broom else []}
                              for t, broom in take.order]))
        events.append({"t": round(start + IMPACT, 9), "name": "attack_hit"})
        for slot, attachment, keys in take.deformations(deform):
            deforms.setdefault((slot, attachment), []).extend(offset(keys))
    return {
        "duration": round(DURATION * len(takes), 9), "loop": False, "tracks": list(tracks.values()),
        "drawOrder": orders, "events": events,
        "deform": [{"slot": slot, "attachment": attachment, "keys": keys}
                   for (slot, attachment), keys in deforms.items()],
    }
