"""Bake Realta's combat, blink and merchant performances from the registered painting."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from attacks import attack_timeline
from author_rig import (
    CanvasRig, FAR_HAND_ROLL, NEAR_GRIP_AXIS, REST_FOREARM, REST_PALM,
    channel, face, motion, save_json, shortest, slot_order, spark_tracks,
)
from garment import support_garment
from kinematics import Ground, Pose, add, delta, heading, turn
from sampling import Phrasing, bake, mix, sample_times, smooth
from spell_attack import SpellAttack
from throws import glaive_throws


def breath(t, period, lag=0):
    phase = 2 * math.pi / period
    return 0.5 * (math.cos(-lag * phase) - math.cos((t - lag) * phase))


def wave(t, period, lag=0):
    phase = 2 * math.pi / period
    return math.sin((t - lag) * phase) - math.sin(-lag * phase)


class Performance:
    def __init__(self, canvas, images):
        self.canvas = canvas
        self.bones = canvas.bones
        self.ground = Ground(canvas, images)
        self.rig = canvas.build(images)
        self.slots = [item["name"] for item in self.rig["slots"]]
        self.rig["events"] = {
            "attack_hit": {},
            "guard_brace": {},
            "cast_release": {},
            "weapon_release": {},
        }

    def planted(self, pose):
        for side in ("r", "l"):
            upper, lower, foot = (f"{prefix}_{side}" for prefix in ("thigh", "shin", "foot"))
            ankle = self.bones[foot]["pivot"]
            pose.solve_two(upper, lower, foot, ankle)
            pose.orient(foot, 0.0)

    def grip(self, pose, dx, dy, hand, shaft, slide=0.0, slide_x=None):
        base = self.bones["weapon"]["pivot"]
        shifted_wood = turn((0.111*slide if slide_x is None else slide_x,slide), shaft)
        wanted = add(base, (dx, dy))
        clearance = min(.75, .7*math.sqrt(abs(dx)+abs(dy)+abs(shaft)))
        safe_y = self.ground.lowest_grip(shaft) + shifted_wood[1] - clearance
        wanted = (wanted[0], min(safe_y, wanted[1]))
        pose.aimed_grip(hand, wanted, shaft)
        if slide:
            actual = pose.frame("weapon")[0]
            pose.place("weapon", delta(actual, shifted_wood))

    def free_hand(self, pose, dx, dy, turn_angle, bend=None):
        at = self.bones["hand_l"]["pivot"]
        pose.solve_two("upper_arm_l", "forearm_l", "hand_l", add(at, (dx, dy)), bend=bend)
        pose.orient("hand_l", turn_angle)
        # Let the fur roll over the outside of the folded elbow without
        # shifting the wrist from the two-link solution.
        fold = smooth((pose.angles["forearm_l"] - 8) / 58)
        pose.moves["sleeve_l"] = turn((-30 * fold, 10 * fold), -pose.angles["forearm_l"])

    def idle(self, t):
        p = Pose(self.canvas)
        # Warp the phase so inhalation is quicker than exhalation while
        # position and velocity still agree across the loop boundary.
        phase = t + .135 * (1 - math.cos(math.tau * t / 2.6))
        inhale = breath(phase, 2.6)
        shift = wave(t, 2.6)
        p.moves["pelvis"] = (-6.5 * inhale, 3.8 * inhale)
        p.moves["chest"] = (2.4 * shift, -13.2 * inhale)
        p.angles.update(
            pelvis=-.55 * inhale, chest=1.9 * inhale, head=-2.4 * breath(phase, 2.6, .12),
            hat=.9 * breath(phase, 2.6, .21), hat_tip=-3.4 * wave(t, 2.6, .30),
            hair_r=2.8 * wave(t, 2.6, .17), hair_l=-2.5 * wave(t, 2.6, .24),
            upper_arm_l=2.0 * inhale, forearm_l=-3.6 * breath(phase, 2.6, .09),
            hand_l=3.0 * breath(phase, 2.6, .18), pouch=-1.8 * wave(t, 2.6, .16),
            coat_r=.84 * wave(t, 2.6, .22), coat_l=-.8 * wave(t, 2.6, .28),
            coat_back=.6 * wave(t, 2.6, .32), ribbon=.82 * wave(t, 2.6, .18),
            ribbon_long=2.6 * wave(t, 2.6, .32), ribbon_short=2.3 * wave(t, 2.6, .24),
            ribbon_long_tip=-4.8 * wave(t, 2.6, .50), ribbon_short_tip=-3.9 * wave(t, 2.6, .39),
        )
        self.planted(p)
        self.grip(p, -5.5 * inhale, -7.5 * inhale, -1.7 * inhale, 1.85 * breath(phase, 2.6, .10))
        return p

    # The first nod settles into the glove. A longer look across the
    # counter follows the next breath. Both ends coast into the same pose.
    shop_nods = Phrasing(
        [0, .52, .88, 1.24, 1.62, 1.96, 2.38, 2.82, 3.46, 4.35, 4.82, 5.13, 5.53, 6.14, 6.53, 7.23, 7.62, 8],
        nod=[0, 3.8, 1.1, 2.3, .1, 1.3, -3.9, -2, .4, 6.8, 6.2, 3.4, 4.1, -4.8, -3.5, .9, -.8, 0],
    )
    shop_taps = Phrasing(
        [0, .83, 1.09, 1.25, 1.44, 1.64, 1.94, 2.35, 3.40, 4.3, 5.15, 5.43, 5.58, 5.91, 6.3, 7.42, 8],
        lift=[0, 0, .84, 0, .60, 0, .17, 0, 0, .35, 0, 1, 0, .22, 0, 0, 0],
    )

    def relaxed(self, t):
        p = Pose(self.canvas)
        # Sway through two unequal breaths while the boots carry the weight.
        phase = t + .31 * wave(t, 8) + .11 * (1 - math.cos(math.pi * t / 2))
        inhale = breath(phase, 4)
        sway = wave(t, 8, .26)
        nod = self.shop_nods.at(t)["nod"]
        early = self.shop_nods.at((t - .086) % 8)["nod"]
        late = self.shop_nods.at((t - .213) % 8)["nod"]
        lift = self.shop_taps.at(t)["lift"]
        p.moves["pelvis"] = (-30 + 1.6 * sway, 322 - 1.7 * inhale)
        p.moves["chest"] = (2.2 * sway, -6 * inhale + .4 * nod)
        p.angles.update(
            pelvis=24 - .32 * sway,
            chest=-43.5 + 2 * inhale + .62 * sway + .23 * early,
            head=7.5 + nod - .6 * sway,
            hat=.48 * (early - nod) + .13 * early,
            hat_tip=.68 * (late - early) - .38 * early + .74 * wave(t, 4, .24),
            hair_r=2.5 + .72 * (early - nod) + 1.44 * wave(phase, 4, .12),
            hair_l=-2.8 + .89 * (late - nod) - 1.35 * wave(phase, 4, .23),
            coat_r=1.2 + .4 * wave(phase, 4, .26),
            coat_l=-1.4 - .55 * wave(phase, 4, .31),
            coat_back=-.8 - .37 * wave(phase, 4, .42),
            pouch=.6 * wave(phase, 4, .29),
        )
        # Keep both toes planted under the low crouch.
        for side, shift_x, lift_y, pitch in (("r", 34, -18, -14.0), ("l", -22, -20, -16.0)):
            upper, lower, foot = (f"{prefix}_{side}" for prefix in ("thigh", "shin", "foot"))
            ankle = self.bones[foot]["pivot"]
            p.solve_two(upper, lower, foot, (ankle[0] + shift_x, ankle[1] + lift_y))
            p.orient(foot, pitch)
        for part in ("coat_back", "coat_r", "coat_l", "skirt_hem_r", "skirt_hem_l"):
            p.scales[part] = (0.67, 1.0)
        support_garment(p)
        # The raised far thigh needs more clearance beneath the fitted hip.
        # Limit the panel lift where the knees approach the fixed waist.
        for part, x_scale, y_scale, y_min in (
            ("coat_r", 0.85, 0.30, -28.0),
            ("coat_l", 0.79, 0.35, -42.0),
            ("skirt_hem_r", 0.90, 0.45, -45.0),
            ("skirt_hem_l", 0.85, 0.45, -45.0),
        ):
            mx, my = p.moves.get(part, (0.0, 0.0))
            p.moves[part] = (mx * x_scale, max(y_min, my * y_scale))

        # Counter-rotate around the knuckles touching the jaw. The fist can
        # roll without skidding into the mouth as she looks up.
        chin = p.transform("head", (722, 642))
        wrist = -132.4 + .65 * (p.frame("head")[1] + 12) + .72 * (early - nod)
        contact = turn((22, -52), wrist + 132.4)
        p.solve_two("upper_arm_r", "forearm_r", "hand_r", delta(chin, contact), bend=1)
        p.orient("hand_r", wrist)

        self.rest_on_knee(p, phase, inhale, sway, lift)

        # The suspended broom has its own slow swing. Motion reaches the
        # ribbon tips after the knot, independently of the breathing rhythm.
        drift = t - .24 * wave(t, 8, .6)
        position = (322 + 4 * wave(drift, 4, .1), 745 - 19 * breath(drift, 4, .39))
        p.place_broom(-7.5 + 1.6 * wave(t, 8, .46) + .78 * wave(drift, 4, .18), position)
        p.angles.update(
            ribbon=1.8 + 1.55 * wave(drift, 4, .21),
            ribbon_long=3.2 + 2.63 * wave(drift, 4, .38) + 1.05 * wave(t, 2, .1),
            ribbon_short=-1.4 + 2.1 * wave(drift, 4, .31) + .94 * wave(t, 2, .03),
            ribbon_long_tip=2.5 * wave(drift, 4, .61) + 2.7 * wave(t, 2, .32),
            ribbon_short_tip=2.1 * wave(drift, 4, .49) + 2.2 * wave(t, 2, .24),
        )
        return p

    def rest_on_knee(self, p, phase, inhale, sway, lift):
        knee = p.frame("shin_l")[0]
        # The sleeve folds behind the fur. The elbow bears weight just
        # inside the knee, so breathing only rocks the supported bracer.
        elbow = add(knee, (-179 + .55 * sway, -82 - 1.4 * inhale))
        p.angles["pauldron_l"] = -15
        p.moves["upper_arm_l"] = (-6, 0)
        shoulder = p.frame("upper_arm_l")[0]
        sleeve = delta(add(elbow, (-28, 0)), shoulder)
        p.orient("upper_arm_l", heading(sleeve) - self.canvas.rotation["upper_arm_l"])
        p.place("forearm_l", elbow)
        tilt = 1.05 - .76 * inhale + .15 * sway
        roll = tilt + .6 * wave(phase, 4, .26) + .38 * lift
        wrist = add(elbow, turn(REST_FOREARM, tilt))
        p.orient("forearm_l", heading(REST_FOREARM) + tilt - self.canvas.rotation["forearm_l"])
        p.place("hand_l", wrist)
        p.orient("hand_l", heading(REST_PALM) + roll - self.canvas.rotation["hand_l"])
        p.place("fingers_l", add(wrist, turn(REST_PALM, roll)))
        p.angles["fingers_l"] = -1.4 + 3.7 * lift + .5 * wave(phase, 4, .32)

    @staticmethod
    def merchant_details():
        # Her thoughtful gaze narrows on the way down and lingers through the
        # second nod. Keep the same brows until the painted closed lashes meet.
        eyes = [(0, "ponder"), (2.32, "closed"), (2.455, "ponder"),
                (6.08, "closed"), (6.292, "ponder")]
        lids = [
            (0, [1, 1]), (1.96, [1, .94]), (2.226, [1, .87], "push"),
            (2.32, [1, .34]), (2.455, [1, .34], "catch"), (2.63, [1, .94]),
            (4.17, [1, 1]), (4.79, [1, 1]), (5.61, [1, .93]), (5.972, [1, .87], "push"),
            (6.08, [1, .34]), (6.292, [1, .34], "catch"), (6.522, [1, .94]), (8, [1, 1]),
        ]
        return face(eyes, [(0, "ponder")]) + [
            channel("hand_r", "attachment", [(0, "chin")], slot=True),
            channel("forearm_l", "attachment", [(0, "rest")], slot=True),
            channel("hand_l", "attachment", [(0, "rest")], slot=True),
            channel("lid_r", "scale", lids),
            channel("lid_l", "scale", lids),
        ]

    # One fist lands just ahead of the broom ferrule. The other catches the
    # middle of the wood. These are material points in the original painting.
    front_grip = (388.5, 790)
    rear_grip = (432.5, 1104)

    def slide_grip(self, pose, reach, hand, shaft, slide, tucked, flex):
        # Resolve a straighter wrist at the same shaft position. Let the
        # knuckles carry the remainder of the roll, anchored on the wood.
        if flex:
            grip = add(self.bones["shaft_axis"]["pivot"], reach)
            pose.solve_two("upper_arm_r", "forearm_r", "shaft_axis", grip, bend=1)
            neutral = pose.frame("forearm_r")[1]
            twist = min(25, max(-25, flex * shortest(hand - neutral)))
            hand -= twist
            twist = min(103, shaft + NEAR_GRIP_AXIS - hand) * smooth(flex / .31)
            hinge = delta(self.bones["fingers_r"]["pivot"], self.bones["shaft_axis"]["pivot"])
            pose.moves["fingers_r"] = delta(turn(hinge, twist), hinge)
            pose.angles["fingers_r"] = twist
        # A linear unwind sinks the brush through the floor on interruption.
        # Mix the slide and its reciprocal axis scale. The wood itself
        # inherits no scale and keeps a constant length between the hands.
        pose.scales["shaft_axis"] = (1 / (1 + 1.35 * tucked), 1)
        dx, dy = delta(self.rear_grip, self.bones["weapon"]["pivot"])
        # The painted shaft bows out by 2.6 px halfway between registrations.
        x = dx * slide + 10.4 * slide * (1 - slide)
        self.grip(pose, *reach, hand, shaft, slide=dy * slide, slide_x=x)

    def roll_elbow(self, pose, roll):
        # Bring the near elbow toward the viewer as the shaft comes across
        # the chest. The wrist and its registration on the wood stay fixed.
        if not roll:
            return
        upper, lower, hand = "upper_arm_r", "forearm_r", "hand_r"
        shoulder = pose.frame(upper)[0]
        original_elbow = pose.frame(lower)[0]
        wrist, hand_angle = pose.frame(hand)
        pose.solve_two(upper, lower, hand, wrist, bend=1)
        if roll < 1:
            other_elbow = pose.frame(lower)[0]
            elbow = tuple(mix(a, b, roll) for a, b in zip(original_elbow, other_elbow))
            # Both IK solutions share a wrist. The projected elbow passes
            # between them as the arm rolls through camera depth.
            parent_scale = 1.0
            for bone, child, first, last in ((upper, lower, shoulder, elbow), (lower, hand, elbow, wrist)):
                rest = delta(self.bones[child]["pivot"], self.bones[bone]["pivot"])
                projected = delta(last, first)
                pose.orient(bone, heading(projected) - heading(rest))
                scale = math.hypot(*projected) / math.hypot(*rest)
                local_scale = scale / parent_scale
                pose.scales[bone] = (local_scale, local_scale)
                parent_scale = scale
            pose.scales[hand] = (1 / parent_scale, 1 / parent_scale)
        pose.orient(hand, hand_angle)
        # Split the overhand roll from the bend. A single local rotation can
        # cross 180 degrees on the return and send the elbow the other way
        # when Spine mixes to another action.
        pose.angles["elbow_roll_r"] = 90 * roll
        pose.angles[lower] = shortest(pose.angles[lower] - pose.angles["elbow_roll_r"])

    hurt_phrase = Phrasing(
        [0, .048, .092, .14, .20, .29, .40, .54, .68, .8],
        dx=   [0, -8, -24, -38, -42, -32, -17,  -2,  2, 0],
        down= [0,  2,   9,  21,  34,  30,  17,   4,  1, 0],
        lean= [0,  7,  14,  13,   9,   4,  .4,  -2, .4, 0],
        head= [0, -3,   3,  10,   8,   2,  -4,   1, .5, 0],
        gx=   [0, -6, -22, -48, -73, -66, -32,   3, -2, 0],
        gy=   [0, -2, -19, -39, -56, -29,  -7,  -5, -2, 0],
        shaft=[0, -1,   2,  10,  17,  13,   4,  -3, .7, 0],
        hand= [0, -1,   3,   9,  15,   9,   3,  -2,  1, 0],
        free= [0,  3,  11,  18,  21,  14,   1,  -4, .6, 0],
    )

    def hurt(self, t):
        k = self.hurt_phrase.at(t)
        p = Pose(self.canvas)
        p.moves["pelvis"] = (k["dx"],k["down"])
        drag = self.hurt_phrase.at(t - .05)["free"] * smooth((.8 - t) / .09)
        p.angles.update(pelvis=.15*k["lean"], chest=.85*k["lean"], head=k["head"],
                        upper_arm_l=k["free"], forearm_l=.85*drag, hand_l=-1.25*drag)
        self.planted(p)
        self.grip(p,k["gx"],k["gy"],k["hand"],k["shaft"])
        self.follow(p, self.hurt_phrase, t, k)
        return p

    guard_catch = .14
    guard_release = .465
    guard_phrase = Phrasing(
        [0, .032, .060, .090, .116, .140, .164, .180, .192, .225, .257, .302, .380, .425, .465, .518, .58, .643, .685, .72],
        dx=   [0,   -9,  -24,  -22,   -5,   13,   41,   51,   43,  -28,  -32,  -12,   -5,   -7,   -9,   -2,    6,    2,    0, 0],
        down= [0,    7,   23,   41,   67,   79,   88,   93,   95,  123,  131,  118,  108,   98,   78,   49,   19,   -3,   -1, 0],
        lean= [0,    2,  4.5,    2,   -3,  -10,  -13,  -14,  -12,   -1,   -3,   -7, -8.2,   -8,   -7,   -4,    1,  1.5,   .2, 0],
        head= [0,   -1,   -3,   -3,    0,    3,    5,    6,    5,   -6,   -5,    1,    3,    4,    3,    1,    0,   -1,    0, 0],
        gx=   [0,  -49,  -18,  155,  316,  396,  462,  493,  491,  376,  388,  416,  429,  415,  383,  254,   74,   -9,   -3, 0],
        gy=   [0,   -8,   21,   75,   94,   88,   73,   64,   64,   93,   99,   90,   82,   98,   96,   90,   21,  -15,   -6, 0],
        shaft=[0,    7,    1,  -25,  -47,  -52,  -50,  -48,  -48,  -39,  -42,  -47,  -48,  -49,  -51,  -46,  -22,    4,    2, 0],
    )
    guard_impact = Phrasing(
        [0, .168, .180, .196, .222, .263, .72],
        width=[.10, .10, .81, 1.00, 1.17, 1.38, 1.38],
        height=[.10, .10, .88, 1.00, .76, .25, .25],
    )

    close_hand = Phrasing(
        [0, .069, .098, .119, .140, .465, .493, .545, .564, .72],
        bend=[0, 0, -9, -6, 10, 10, -8, 0, 0, 0],
    )

    def guard(self, t):
        k = self.guard_phrase.at(t)
        p = Pose(self.canvas)
        p.moves["pelvis"] = (k["dx"], k["down"])
        p.angles.update(pelvis=.22 * k["lean"], chest=.78 * k["lean"], head=k["head"])
        self.planted(p)
        # The lower fist brings the shaft across the body. Both registrations
        # stay on the same wood through impact, compression and recovery.
        slide = smooth((t - .036) / .10) * (1 - smooth((t - self.guard_release) / .176))
        rolled = smooth((t - .033) / .083) * (1 - smooth((t - .521) / .104))
        hand = k["shaft"] + 225 * rolled
        self.slide_grip(p, (k["gx"], k["gy"]), hand, k["shaft"], .80 * slide, slide, .68 * rolled)
        roll = smooth((t - .007) / .079) * (1 - smooth((t - .559) / .139))

        reach = smooth((t - .036) / .090) * (1 - smooth((t - self.guard_release - .014) / .128))
        angle = mix(p.frame("forearm_l")[1], k["shaft"] + FAR_HAND_ROLL, reach)
        offset = turn((self.canvas.palm_reach, 0), self.canvas.rotation["hand_l"] + angle)
        mark = delta(p.transform("weapon", self.front_grip), offset)
        ready = p.frame("hand_l")[0]
        if t < self.guard_catch:
            approaching = smooth((t - .083) / .045)
            mark = tuple(mix(a, b, approaching) for a, b in zip((961, 814), mark))
        elif t > self.guard_release:
            leaving = smooth((t - self.guard_release - .012) / .048)
            mark = tuple(mix(a, b, leaving) for a, b in zip(mark, (974, 829)))
        target = tuple(mix(a, b, reach) for a, b in zip(ready, mark))
        p.solve_two("upper_arm_l", "forearm_l", "hand_l", target)
        p.orient("hand_l", angle)
        p.angles["fingers_l"] = self.close_hand.at(t)["bend"]
        p.moves["sleeve_l"] = turn((-20 * reach, 12 * reach), -p.angles["forearm_l"])
        p.scales["sleeve_l"] = (1 + .08 * reach, 1 + .09 * reach)
        self.follow(p, self.guard_phrase, t, k)
        # The tails clear the face before they snap back on compression.
        drift = smooth((t - .058) / .054) * (1 - smooth((t - .512) / .078))
        flutter = smooth((t - .164) / .05) * (1 - smooth((t - .226) / .105))
        p.angles["ribbon"] -= 21 * drift
        p.angles["ribbon_long"] -= 17 * drift + 16 * flutter
        p.angles["ribbon_short"] -= 9 * drift + 7 * flutter
        p.angles["ribbon_long_tip"] -= 21 * flutter

        # The contact streak is fixed between the two hands, with a short
        # impulse that is spent before the knees return from the load.
        impact = self.guard_impact.at(t)
        if .14 <= t <= .302:
            p.place("sigil_root", p.transform("weapon", (406, 925)))
            p.angles["sigil_root"] = -28
            p.scales["sigil_root"] = (impact["width"], impact["height"])
        self.roll_elbow(p, roll)
        return p

    casting_fingertip = (1004, 1118)
    cast_phrase = Phrasing(
        [0, .07, .14, .20, .25, .30, .38, .50, .58, .76, .98, 1.16, 1.3],
        dx=   [0, -14, -26,   6,  28,  21,  17,  15,  13,   8,   3,  -.5, 0],
        down= [0,  12,  24,  18,  14,  17,  15,  12,  10,   6,   2,    0, 0],
        lean= [0,   5,   9,  -4, -13, -9.5, -10.5, -9, -7.5, -4, -1, .3, 0],
        head= [0,  -3,  -5,   2,   6,   4.5,   5,  4,  3.2, 1.8, .4,  0, 0],
        fx=   [0, -30, -55,  72, 156, 144, 149, 138, 128,  86,  34,  4, 0],
        fy=   [0, -48, -95, -143, -183, -169, -174, -163, -155,-113, -34, -3, 0],
        gx=   [0, -12, -24,   1,  28,  14,  14,  11,   7,   0,  -4,   0, 0],
        gy=   [0,  -7, -14, -26, -34, -31, -28, -24, -19, -11,  -3,   0, 0],
        shaft=[0,   7,  14, 16.5, 18, 16.5, 15.5, 13, 10.5, 6,  1.8, -.2, 0],
    )

    # The elbow leads. Snap the fingers up through release, catch the
    # recoil just after full extension and hold the line under the seal.
    point_phrase = Phrasing(
        [0, .07, .14, .19, .23, .25, .269, .33, .41, .58, .735, .83, .98, 1.16, 1.3],
        palm=[0, 19,  46,  57,  76,  85,   87,  74,  81,  77,   68,  53,  18,    2, 0],
    )

    sigil_phrase = Phrasing(
        [0, .09, .14, .21, .25, .26, .32, .42, .52, .58, .65, .72, .82, .90, 1.3],
        sx=       [.08, .08, .10, .38, .53, .56, .53, .56, .53, .53, .55, .57, .59, .61, .61],
        sy=       [.16, .16, .20, .78, 1.12, 1.18, 1.12, 1.18, 1.13, 1.13, 1.16, 1.20, 1.24, 1.26, 1.26],
        outer_rot=[0,     0, -40,  45,  110,  122,  156,  198,  234,  254,  276,  295,  316,  330,  330],
        inner_rot=[0,     0,  55, -55, -135, -150, -192, -248, -298, -326, -356, -384, -416, -436, -436],
        inner_s=  [1.0, 1.0, 1.0, 1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  .90,  .76,  .56,  .52,  .52],
        core_s=   [.40, .40, .45, .95, 1.28, 1.38, 1.04, 1.08,  .96,  .88,  .68,  .45,  .40,  .40,  .40],
        core_rot= [0,     0,  -8,   8,   18,   20,   26,   34,   40,   44,   48,   52,   55,   56,   56],
    )

    def _cast_body(self, t):
        k = self.cast_phrase.at(t)
        p = Pose(self.canvas)
        p.moves["pelvis"] = (k["dx"], k["down"])
        p.angles.update(pelvis=.18*k["lean"], chest=.82*k["lean"], head=k["head"])
        self.planted(p)
        self.grip(p, k["gx"], k["gy"], -k["shaft"]*.45, k["shaft"])
        self.free_hand(p, k["fx"], k["fy"], self.point_phrase.at(t)["palm"])
        self.follow(p, self.cast_phrase, t, k)
        # Arcane discharge wind kickback at cast release.
        blast = smooth((t - .23) / .06) * (1 - smooth((t - .34) / .34))
        p.angles["hat"] = p.angles.get("hat", 0) + 3.2 * blast
        p.angles["hat_tip"] = p.angles.get("hat_tip", 0) + 7.5 * blast
        p.angles["hair_r"] = p.angles.get("hair_r", 0) - 7.0 * blast
        p.angles["hair_l"] = p.angles.get("hair_l", 0) - 8.5 * blast
        p.angles["coat_r"] = p.angles.get("coat_r", 0) - 6.5 * blast
        p.angles["coat_l"] = p.angles.get("coat_l", 0) - 5.5 * blast
        p.angles["coat_back"] = p.angles.get("coat_back", 0) - 5.0 * blast
        p.angles["ribbon"] = p.angles.get("ribbon", 0) - 4.0 * blast
        p.angles["ribbon_long"] = p.angles.get("ribbon_long", 0) - 10.5 * blast
        p.angles["ribbon_short"] = p.angles.get("ribbon_short", 0) - 8.5 * blast
        return p

    def cast(self, t):
        p = self._cast_body(t)
        s = self.sigil_phrase.at(t)
        # The leading edge of the ring grows from the fingertips. Once
        # discharged it holds its own height through the hand's recoil.
        if t > .25 and not hasattr(self, "_cast_sigil_anchor"):
            self._cast_sigil_anchor = self._cast_body(.25).transform("hand_l", self.casting_fingertip)
        tip = p.transform("hand_l", self.casting_fingertip) if t <= .25 else self._cast_sigil_anchor
        growth = min(s["sx"] / .53, 1)
        drift = smooth((t - .25) / .64)
        p.place("sigil_root", add(tip, (116 * growth + 35 * drift, -40 * growth - 14 * drift)))
        p.angles["sigil_root"] = -5.0
        p.scales["sigil_root"] = (s["sx"], s["sy"])
        p.angles["sigil_outer"] = s["outer_rot"]
        p.angles["sigil_inner"] = s["inner_rot"]
        # Leave daylight between the counter-rotating circle and the four
        # diamond tips even when the seal projects to just over 50 pixels.
        inner = .65 * s["inner_s"]
        p.scales["sigil_inner"] = (inner, inner)
        p.angles["sigil_core"] = s["core_rot"]
        p.scales["sigil_core"] = (s["core_s"], s["core_s"])
        return p

    @staticmethod
    def follow(pose, phrase, t, current):
        # The loose edges answer the preceding movement and catch up after its peak.
        decay = smooth((phrase.times[-1] - t) / .1)
        early, middle, late = (phrase.at(t - dt) for dt in (.046, .076, .122))
        mantle = (middle["lean"] - current["lean"]) * decay
        hair = (early["lean"] + early["head"] - current["lean"] - current["head"]) * decay
        shaft = (early["shaft"] - current["shaft"]) * decay
        tail = (middle["shaft"] - current["shaft"]) * decay
        # A travelling bend follows the knot. Subtract the returning wave
        # so that the light tips carry through a reversal instead of sticking.
        flick = (late["shaft"] - middle["shaft"]) * decay
        pose.angles.update(
            hat=.32 * hair, hat_tip=.64 * mantle + .22 * hair,
            hair_r=.77 * hair, hair_l=.58 * mantle + .25 * hair,
            coat_r=.65 * mantle, coat_l=.53 * mantle, coat_back=.4 * mantle,
            pouch=.42 * mantle + .05 * (middle["dx"] - current["dx"]) * decay,
            ribbon=.09 * shaft, ribbon_long=.17 * tail, ribbon_short=.13 * tail,
            ribbon_long_tip=.36 * flick - .19 * tail, ribbon_short_tip=.26 * flick - .14 * shaft,
        )

    @staticmethod
    def articulate_pauldrons(pose):
        arm_r = shortest(pose.angles.get("upper_arm_r", 0.0))
        arm_l = shortest(pose.angles.get("upper_arm_l", 0.0))
        pose.angles.setdefault("pauldron_r", max(-22.0, min(14.0, 0.28 * arm_r)))
        pose.angles.setdefault("pauldron_l", max(-15.0, min(26.0, 0.30 * arm_l)))
        return pose

    # The first boot rolls onto its toe before the opposite knee catches up.
    # The greaves hold at the kneel and slide rearward as weight moves onto the arms.
    death_lower_phrase = Phrasing(
        [0, .08, .18, .29, .39, .48, .56, .68, .78, .92, 1.02, 1.14, 1.26, 1.38, 1.48, 1.56, 1.66, 2.2],
        lean=[0, 6, 2, -8, -16, -22, -24, -27, -28, -28, -31, -40, -51, -65, -74, -73, -72, -72],
        thigh_r=[0, 7, 17, 31, 41, 45, 43, 41, 42, 42, 39, 29, 8, -26, -53, -65, -62, -62],
        shin_r=[0, -3, -14, -35, -61, -75, -76, -76, -76, -76, -76, -76, -76, -76, -76, -76, -76, -76],
        boot_r=[0, -2, -13, -40, -73, -102, -106, -106, -106, -106, -106, -106, -106, -106, -106, -106, -106, -106],
        knee_r=[673, 700, 738, 785, 836, 866, 866, 866, 866, 866, 865, 846, 793, 730, 695, 674, 672, 672],
        thigh_l=[0, 4, 13, 27, 33, 32, 28, 24, 24, 24, 22, 12, -11, -49, -83, -96, -95, -95],
        shin_l=[0, -3, -16, -48, -77, -93, -100, -100, -100, -100, -100, -100, -100, -100, -100, -100, -100, -100],
        boot_l=[0, -2, -18, -61, -107, -120, -129, -129, -129, -129, -129, -129, -129, -129, -129, -129, -129, -129],
        knee_l=[833, 852, 881, 907, 937, 951, 970, 970, 970, 970, 968, 943, 881, 799, 755, 725, 721, 721],
        depth_r=[1, 1, .99, .96, .89, .83, .83, .83, .83, .83, .82, .82, .86, .96, 1, 1, 1, 1],
        depth_l=[1, 1, .96, .82, .80, .65, .77, .77, .75, .75, .73, .66, .63, .70, .79, .83, .84, .84],
    )

    # Fabric gathers at the waist before the white hem comes to rest across the calves.
    death_drape_phrase = Phrasing(
        death_lower_phrase.times,
        panel_pitch=[0, -0.01, -0, 0, -0.04, -7.66, -9.55, -10.83, -11.16, -11.16, -12.55, -20.2, -28.49, -39.49, -48.77, -64.32, -58.55, -58.55],
        panel_length=[1, 1, 0.976, 0.908, 0.786, 0.497, 0.555, 0.637, 0.64, 0.64, 0.69, 0.822, 0.907, 0.955, 0.984, 1.211, 1.128, 1.128],
        panel_width=[1, 1, 0.973, 0.897, 0.763, 0.67, 0.593, 0.555, 0.551, 0.551, 0.548, 0.534, 0.475, 0.399, 0.313, 0.129, 0.178, 0.178],
        panel_x=[0, 0.02, -1, -3.84, -8.65, 8.12, 13.11, 19.17, 19.8, 19.8, 25.15, 38.6, 34.15, 32.23, 34.04, 124.5, 86.04, 86.04],
        panel_y=[0, -0.02, 0.31, 1.3, 3.29, 48.58, 20.8, -5.47, -7.14, -7.14, -20.55, -61.55, -96.6, -108.74, -110.49, -98.41, -109.69, -109.69],
        hem_pitch=[0, -0.04, 0.16, 0.76, 2.07, 1.37, 2.48, 5.25, 4.93, 4.93, 5.48, -4.79, -4.22, -7.23, -11.55, -7.71, -9.99, -9.99],
        hem_length=[1, 1, 0.975, 0.905, 0.779, 0.173, 0.18, 0.273, 0.306, 0.306, 0.358, 0.557, 0.58, 0.536, 0.533, 0.544, 0.575, 0.575],
        hem_width=[1, 1, 0.969, 0.883, 0.731, 0.645, 0.554, 0.512, 0.513, 0.513, 0.511, 0.47, 0.476, 0.487, 0.454, 0.459, 0.453, 0.453],
        hem_x=[0, 0.29, -3.9, -15.76, -36.7, -34.95, -43.49, -54.56, -55.94, -55.94, -62.77, -66.79, -142.23, -208.33, -239.47, -284.18, -266.32, -266.32],
        hem_y=[0, -0.06, 0.94, 3.89, 9.77, 198.64, 197.52, 153.93, 133.8, 133.8, 112.66, -5.63, -39.8, -54, -95.87, -155.27, -154.1, -154.1],
        panel_spread=[0, 0.03, 0.68, 2.59, 6.25, 22.87, 32.61, 41.97, 43.86, 43.86, 53.54, 70.16, 92.44, 105.67, 109.44, 105.71, 101.12, 101.12],
        panel_drop=[0, -0.02, -1, -3.8, -8.84, -21.42, -23.32, -24.79, -22.7, -22.7, -23.23, -20.69, -2.02, 20.32, 35.79, 34.12, 24.45, 24.45],
        hem_spread=[0, 0.22, 1.24, 4.23, 9.87, 0.16, 2.25, 0.74, 0.7, 0.7, 0.2, 42.72, -4.61, -29.67, -12.39, 14.32, 10.08, 10.08],
        hem_drop=[0, -0.18, -0.83, -2.76, -6.65, 4.8, 6.58, 8.76, 9.6, 9.6, 10.11, -20.46, -3.15, 2.25, -6.29, -1.58, -3.32, -3.32],
        panel_turn=[0, -0, -0.25, -1.05, -2.89, -11.06, -13.74, -15.13, -15.81, -15.81, -17.33, -17.86, -18.97, -19.33, -17.3, -5.56, -6.67, -6.67],
        hem_turn=[0, -0.03, -0.11, -0.38, -1.04, -1.22, -0.58, 1.08, 0.32, 0.32, 0.69, -7.42, 1.45, 6.28, 3.79, -5.95, -2.86, -2.86],
    )

    # The far knee tucks into the front opening while the right side seam rounds the kneecap.
    death_skirt_phrase = Phrasing(
        [0, 0.08, 0.18, 0.29, 0.39, 0.48, 0.56, 0.68, 0.78, 0.92, 1.02, 1.14, 1.26, 1.38, 1.48, 1.56, 1.66, 2.2],
        rear_knee=[0, 0, -12, -52, -60, -76, -80, -77, -76, -76, -72, -60, -39, -9, 0, 0, 0, 0],
        far_panel=[0, 0, 15, 72, 74, 89, 83, 79, 79, 79, 77, 80, 65, 27, 5, 0, 0, 0],
        far_hem=[0, 0, 18, 42, 54, 83, 91, 86, 86, 86, 85, 75, 62, 30, 5, 0, 0, 0],
        near_panel=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -8, -26, -20, -20],
        near_hem=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -8, -45, -40, -40],
        near_lift=[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -7, -6, -6],
        leg_depth=[0, 0, 0, -0.07, -0.09, -0.08, -0.1, -0.1, -0.1, -0.1, -0.09, -0.06, -0.03, 0, 0, 0, 0, 0],
    )

    # The painted right facing rounds each kneecap before returning underneath the waist.
    death_facing_phrase = Phrasing(
        [0.0, 0.08, 0.18, 0.25, 0.29, 0.33333, 0.39, 0.44444, 0.48, 0.5, 0.56, 0.68, 0.78, 0.92, 1.02, 1.08333, 1.14, 1.16667, 1.19444, 1.22222, 1.26, 1.33333, 1.38, 1.44444, 1.48, 1.56, 1.66, 2.2],
        right_x=[0.0, 0.0, 19.8166, 47.4273, 46.4762, 33.942, -8.6874, 84.3402, 69.542, 48.9902, -28.5965, -58.4406, -48.7648, -48.8324, -65.8753, -73.855, -91.6322, -56.9547, -55.2672, -53.5148, -57.6242, -44.0135, -25.4498, -6.3031, 0.0, 0.0, 0.0, 0.0],
        right_y=[0.0, 0.0, -2.6657, -18.3677, -18.4432, -12.4267, 2.0995, -16.7918, -36.7971, -28.4088, -12.3527, -22.8388, -28.7522, -28.7554, -28.2908, -28.5142, -42.4773, -26.6984, -17.8869, -12.7564, -7.8093, -2.629, -1.0376, 0.2134, 0.0, 0.0, 0.0, 0.0],
        right_angle=[0.0, 0.0, -1.6591, -7.6525, -8.5119, -5.2944, -0.0779, -15.6708, -10.4271, -7.2919, 6.1008, 6.849, 9.5598, 9.5786, 11.4033, 10.5994, 11.8003, -0.1513, -0.6115, -0.2716, -0.0287, 1.7571, 0.5908, -0.3811, 0.0, 0.0, 0.0, 0.0],
        right_length=[0.0, 0.0, -0.0218, -0.0602, -0.0625, -0.071, -0.0599, 0.0556, 0.1535, 0.1425, 0.0927, 0.0933, 0.137, 0.1371, 0.1356, 0.122, 0.1412, 0.0387, 0.0164, 0.0062, -0.0212, -0.0223, -0.003, 0.0127, 0.0, 0.0, 0.0, 0.0],
        right_width=[0.0, 0.0, -0.0456, -0.1433, -0.1549, -0.1534, -0.0721, -0.2316, -0.2197, -0.1731, -0.0156, 0.1097, 0.0912, 0.0911, 0.0961, 0.0893, 0.0971, 0.1307, 0.1179, 0.0949, 0.1138, 0.0296, 0.0061, -0.0025, 0.0, 0.0, 0.0, 0.0],
        edge_x=[0.0, 0.0, -6.3037, -9.6846, -10.83, -15.5568, -18.7945, -27.3653, -30.7311, -29.238, -14.0435, -2.3302, -4.3199, -4.322, -1.7564, 5.0046, 22.4571, 20.0336, 15.3704, 10.1936, 6.3455, 2.3011, -2.4701, -2.6697, 0.0, 0.0, 0.0, 0.0],
        edge_y=[0.0, 0.0, -0.2915, 0.1131, 0.0827, 0.3857, -0.1099, -1.1114, -0.6432, -0.7897, -1.2677, -7.0047, -7.5491, -7.5562, -7.0746, -6.9678, -16.3591, -6.1408, -6.0845, -1.3143, -0.5342, 0.5834, -0.0327, -0.1289, 0.0, 0.0, 0.0, 0.0],
        edge_angle=[0.0, 0.0, -1.4662, -2.8166, -3.2981, -4.3908, -5.159, -3.6294, -2.1944, -2.2947, -2.3394, 1.5808, 0.305, 0.2958, 1.0204, 2.2975, -3.4721, -0.5109, -1.4583, -2.1524, -2.3292, -1.5553, -1.7248, -0.7521, 0.0, 0.0, 0.0, 0.0],
        edge_length=[0.0, 0.0, -0.0103, -0.0082, -0.0088, -0.006, -0.0105, -0.0214, -0.0122, -0.01, -0.0194, 0.0252, 0.0264, 0.0263, 0.0341, 0.037, 0.0514, 0.0837, 0.0714, 0.0369, 0.0222, 0.0087, -0.0049, -0.0016, 0.0, 0.0, 0.0, 0.0],
        edge_width=[0.0, 0.0, -0.0231, -0.0354, -0.0408, -0.0564, -0.0763, -0.1233, -0.1473, -0.1454, -0.0938, -0.0341, -0.0461, -0.0462, -0.0329, -0.0054, 0.0548, 0.0381, 0.0279, 0.0108, -0.0031, -0.0056, -0.0214, -0.0136, 0.0, 0.0, 0.0, 0.0],
    )

    def die_lower(self, pose, t):
        key = self.death_lower_phrase.at(t)
        coverage = self.death_skirt_phrase.at(t)
        pose.angles["pelvis"] = key["lean"]
        for side, floor_gap, catch in (("r", 1.0, .48), ("l", 17.0, .56)):
            thigh, shin, foot, boot = (name + "_" + side for name in ("thigh", "shin", "foot", "boot"))
            pose.orient(thigh, key[thigh])
            pose.orient(shin, key[shin])
            pose.orient(foot, key[boot])
            knee = pose.frame(shin)[0]
            # Measure the actual greave and shoe. The source foot starts on its own
            # painted depth plane and rolls onto the greave as the upper leg folds.
            rest_sole = next(hull for name, _, hull in self.ground.items if name == boot)
            plane = mix(float(rest_sole[:, 1].max()), self.ground.floor - floor_gap, smooth(t / catch))
            foot_depth = self.ground.bottom(pose, only=(shin, boot)) - knee[1]
            knee_x = key["knee_" + side] + (coverage["rear_knee"] if side == "l" else 0)
            target = (knee_x, plane - foot_depth)
            travel = delta(target, knee)
            if side == "r":
                pose.place("pelvis", add(pose.frame("pelvis")[0], travel))
            else:
                # The far hip recedes behind the near one as the three-quarter
                # waist tips onto its side; the knee and ankle retain their lengths.
                pose.place(thigh, add(pose.frame(thigh)[0], travel))

        # Compress only the depth projection of each thigh about its fixed knee.
        # An inverse scale on the shin preserves the size of its armor and boot.
        for side in ("r", "l"):
            thigh, shin = "thigh_" + side, "shin_" + side
            root = pose.frame(thigh)[0]
            knee = pose.frame(shin)[0]
            projection = key["depth_" + side] + (coverage["leg_depth"] if side == "l" else 0)
            offset = delta(knee, root)
            pose.place(thigh, (knee[0] - offset[0] * projection, knee[1] - offset[1] * projection))
            pose.scales[thigh] = (projection, projection)
            pose.scales[shin] = (1 / projection, 1 / projection)

        fabric = self.death_drape_phrase.at(t)
        facing = self.death_facing_phrase.at(t)
        # The painted fur extends a few pixels beyond its sampled mesh edge.
        fur_clearance = 3.5 * smooth((t - .28) / .20)
        for part, row, side in (
            ("coat_back", "panel", 0), ("coat_r", "panel", -1), ("coat_l", "panel", 1),
            ("skirt_hem_r", "hem", -1), ("skirt_hem_l", "hem", 1),
        ):
            angle = fabric[row + "_pitch"] + side * fabric[row + "_turn"]
            dx = fabric[row + "_x"] + side * fabric[row + "_spread"]
            dy = fabric[row + "_y"] + side * fabric[row + "_drop"] - fur_clearance
            long_scale = fabric[row + "_length"]
            across_scale = fabric[row + "_width"]
            if side == 1:
                anchor = "right" if row == "panel" else "edge"
                dx += coverage["far_" + row] + facing[anchor + "_x"]
                dy += facing[anchor + "_y"]
                # Trap the far fur corner under the thigh as the hips roll.
                # Carry its facing with it to keep the shared lining taut.
                dy -= (18 if row == "hem" else 8) * smooth((t - 1.38) / .26)
                angle += facing[anchor + "_angle"]
                long_scale += facing[anchor + "_length"]
                across_scale += facing[anchor + "_width"]
            elif side == -1:
                dx += coverage["near_" + row]
                dy += coverage["near_lift"] if row == "panel" else 0
            pose.orient(part, angle)
            pose.scales[part] = (long_scale, across_scale)
            pose.place(part, add(pose.frame("pelvis")[0], (dx, dy)))
        pose.garment_supported = True

    death_hat_phrase = Phrasing(
        [0, .085, .16, .25, .34, .43, .52, .61, .685, .72, .77, .82, .865, .91, .96, 1.02],
        # The head carries the cap at first. After .43 its path is entirely in floor coordinates.
        worn=[0, 3, 6, 2, -5, -8, -8, -8, -8, -8, -8, -8, -8, -8, -8, -8],
        turn=[0, 4, 2, -9, -25, -40, -61, -90, -121, -136, -151, -158.14, -160.8, -157.2, -158.33, -158.14],
        approach=[680, 670, 632, 546, 410, 267, 138, 44, 8, 0, 0, 0, 0, 0, 0, 0],
        clearance=[920, 880, 826, 758, 690, 612, 498, 326, 117, 0, 0, 0, 0, 0, 0, 0],
        tip=[0, -2, -6, 3, 10, 6, -1, -7, -10, -8, 5, 3, -2, 1, 0, 0],
    )

    drop_phrase = Phrasing(
        [.12, .20, .31, .42, .52, .62, .685, .718, .75, .794, .84, .89, .96, 1.03],
        turn=[-2, -4.8, -15, -34, -57, -79, -95.4, -102.075, -100.2, -102.075, -101.66, -102.075, -102.075, -102.075],
        travel=[0, .012, .125, .353, .695, .94, .994, 1, 1, 1, 1, 1, 1, 1],
        streamer_long=[0, 1, 3, 7, 11, 15, 21, 26, 31, 37, 42, 45.5, 45.8, 45.8],
        streamer_short=[0, -1, 2, 7, 13, 18, 24, 30, 38, 47, 55, 62, 67.8, 68.1],
    )

    def die_props(self, p, t):
        h = self.death_hat_phrase.at(t)
        p.angles.update(hat=h["worn"], hat_tip=h["tip"])
        leaving = smooth((t - .25) / .18)
        if leaving:
            at, worn_angle = p.frame("hat")
            angle = mix(worn_angle, h["turn"], leaving)
            p.orient("hat", angle)
            # The curved brim rolls first, then the folded crown takes the small rebound.
            # These are the two painted points on the supporting line at rest.
            resting = -158.14
            contact = (954, 436) if angle >= resting else (630, 306)
            radius = delta(contact, self.bones["hat"]["pivot"])
            rocking_x = turn(radius, resting)[0] - turn(radius, angle)[0]
            target_x = 1752 + rocking_x - h["approach"]
            depth = self.ground.bottom(p, only=("hat", "hat_back")) - at[1]
            target_y = self.ground.floor - depth - h["clearance"]
            p.place("hat", (mix(at[0], target_x, leaving), mix(at[1], target_y, leaving)))

        if t <= .12:
            return
        # The wrist solve owns the shared release frame: four pixels back, ten up, two degrees clockwise.
        # The bristles settle first. Both the bristles and the blade touch at the final painted angle.
        d = self.drop_phrase.at(t)
        release_x, release_y = add(self.bones["weapon"]["pivot"], (-4, -10))
        opening = self.ground.lowest_grip(-2) - release_y
        gap = opening * (1 - smooth((t - .12) / .08))
        # Roll down into the foreground. Keep the projected tip clear of
        # the supporting palm and both ends on the near boot's ground line.
        grip_x = mix(release_x, 181, d["travel"])
        p.scales["weapon"] = (1 - .28 * d["travel"], 1)
        p.orient("shaft_axis", d["turn"])
        depth = self.ground.bottom(p, only=("weapon",)) - p.frame("weapon")[0][1]
        p.place("weapon", (grip_x, self.ground.floor - depth - gap))
        # The knot turns on the wood as its two lengths settle; bending a short tail alone would kink it.
        knot = .20 * d["streamer_short"]
        p.angles.update(ribbon=knot, ribbon_long=d["streamer_long"] - knot, ribbon_short=d["streamer_short"] - knot)

    # The ribs lead the fall, pause on the weak brace, then roll over the
    # grounded forearm. The head trails both changes of support.
    death_phrase = Phrasing(
        [0, .08, .16, .29, .40, .50, .62, .75, .90, 1.02, 1.12, 1.25, 1.36, 1.45, 1.53, 1.66, 2.2],
        ribs=[0, 7, 2, -17, -39, -58, -67, -71, -72, -72, -73, -81, -94, -102, -100, -101, -101],
        skull=[0, 10, 7, -8, -25, -39, -43, -45, -48, -54, -65, -76, -82, -85, -88, -87, -87],
        wrist_r_x=[-177, -171, -165, -111, -63, -36, -19, -12, -12, -15, -20, -23, -12, 0, 8, 12, 12],
        wrist_r_y=[130, 126, 144, 192, 214, 224, 230, 232, 232, 230, 222, 210, 207, 188, 177, 172, 172],
        glove=[0, -3, 1, 23, 51, 74, 87, 94, 94, 96, 108, 128, 149, 160, 166, 164, 164],
        wrist_l_x=[118, 102, 84, 97, 137, 154, 108, 103, 103, 111, 129, 157, 178, 208, 225, 225, 225],
        wrist_l_y=[255, 243, 248, 238, 228, 220, 228, 236, 236, 220, 205, 155, 95, 38, 24, 22, 22],
        palm=[0, -5, -3, 9, 31, 54, 80, 90, 90, 90, 90, 90, 90, 90, 88, 90, 90],
        elbow=[0, -6, -13, -20, -22, -22, -22, -22, -22, -25, -34, -42, -55, -77, -105, -109, -109],
    )

    # The pouch swings from its strap and the free lock of hair drifts
    # down after impact. Neither carries a floor contact.
    fall_overlap = Phrasing(
        [0, .12, .34, .48, .58, .76, .95, 1.26, 1.44, 1.53, 1.65, 1.79, 1.98, 2.2],
        pouch=[0, -3,   7,  16,  -5,   4,   2,    9,   15,   -8,    5,   -2,   .8,   0],
        hair= [0,  0,   0,   0,   0,   0,   0,    0,    5,   11,   -6,    3,  -.8,   0],
    )

    def die(self, t):
        p = Pose(self.canvas)
        self.die_lower(p, t)
        k = self.death_phrase.at(t)
        p.orient("chest", k["ribs"])
        p.orient("head", k["skull"])
        lag = (self.death_phrase.at(t - .065)["skull"] - k["skull"]) * smooth((1.66 - t) / .10)
        rest = smooth((t - 1.16) / .36)
        overlap = self.fall_overlap.at(t)
        p.angles["pouch"] = overlap["pouch"]
        p.angles["hair_r"] = .50 * lag - 5 * rest + overlap["hair"]
        p.angles["hair_l"] = .65 * lag + 2 * rest

        # Once the cheek-side hair reaches the floor, let the ribs take the
        # remaining drop. Keep the knees, pelvis and both detached props in
        # their own floor planes instead of grounding the entire character.
        if t > 1.26:
            for _ in range(3):
                skull_edge = self.ground.bottom(p, only=("head", "hair_l"))
                clearance = self.ground.floor - 3 - skull_edge
                if clearance >= 0:
                    break
                chest = p.frame("chest")[1] - clearance / 3.5
                p.orient("chest", chest)
                p.orient("head", k["skull"])

        # Roll the near shoulder inward as the breastplate comes down. The
        # pauldron follows the same socket and the free wrist can clear the chin.
        roll = smooth((t - 1.12) / .38)
        for socket in ("upper_arm_r", "pauldron_r"):
            p.place(socket, add(p.frame(socket)[0], (8 * roll, 30 * roll)))

        # Take the first load on the far fingertips. Roll onto the palm
        # around the same index finger before the elbow gives way.
        far_shoulder = p.frame("upper_arm_l")[0]
        reach = add(far_shoulder, (k["wrist_l_x"], k["wrist_l_y"]))
        p.orient("hand_l", k["palm"])
        palm_depth = self.ground.bottom(p, only=("hand_l-ground",)) - p.frame("hand_l")[0][1]
        index_x = turn((-14, 137), k["palm"])[0]
        brace = smooth((t - .438) / .029)
        far_target = (mix(reach[0], 1146 - index_x, brace),
                      mix(reach[1], self.ground.floor - 13 - palm_depth, brace))
        p.solve_two("upper_arm_l", "forearm_l", "hand_l", far_target, bend=1)
        # As the shoulder passes the planted palm, tuck the upper arm back and
        # roll the weight onto its forearm. Both bone lengths remain intact.
        buckle = smooth((t - .96) / .33)
        if buckle:
            upper, lower = "upper_arm_l", "forearm_l"
            upper_world = p.frame(upper)[1]
            fore_world = p.frame(lower)[1]
            p.orient(upper, mix(upper_world, k["elbow"], buckle))
            elbow = p.frame(lower)[0]
            elbow_limit = self.ground.floor - 69
            if elbow[1] > elbow_limit:
                vector = delta(self.bones[lower]["pivot"], self.bones[upper]["pivot"])
                height = (elbow_limit - far_shoulder[1]) / math.hypot(*vector)
                arm_heading = -180 + math.degrees(math.asin(max(-1, min(1, height))))
                p.orient(upper, arm_heading - heading(vector))
                elbow = p.frame(lower)[0]
            fore = delta(self.bones["hand_l"]["pivot"], self.bones[lower]["pivot"])
            rise = max(-1, min(1, (far_target[1] - elbow[1]) / math.hypot(*fore)))
            fore_goal = -math.degrees(math.asin(rise)) - heading(fore)
            p.orient(lower, fore_world + buckle * shortest(fore_goal - fore_world))
        p.orient("hand_l", k["palm"])

        # The near glove leaves the thigh with the ribs. Its elbow folds back
        # beside the belt so the foreground gauntlet lands below the cheek.
        near_shoulder = p.frame("upper_arm_r")[0]
        near_target = add(near_shoulder, (k["wrist_r_x"], k["wrist_r_y"]))
        # Turn the back of the hand toward the viewer before taking weight.
        palm_roll = smooth((t - 1.04) / .35)
        glove_angle = mix(k["glove"], 180, palm_roll)
        p.orient("hand_r", glove_angle)
        glove_depth = self.ground.bottom(p, only=("hand_r-ground",)) - p.frame("hand_r")[0][1]
        # Round the hand-off from reach to contact. At full extension the
        # two-link solve has an infinite angular derivative and snaps shut.
        reach_y = near_shoulder[1] + 241
        floor_y = self.ground.floor - glove_depth
        cushion = max(0.0, 30 - abs(reach_y - floor_y))
        target_y = min(reach_y, floor_y) - cushion**2 / 120
        contact = smooth((t - 1.20) / .16)
        near_target = (near_target[0], mix(near_target[1], target_y, contact))
        p.solve_two("upper_arm_r", "forearm_r", "hand_r", near_target, bend=1)
        p.orient("hand_r", glove_angle)

        if t <= .12:
            hit = smooth(t / .12)
            self.grip(p, -4 * hit, -10 * hit, -3 * hit, -2 * hit)
        elif t < .29:
            chain = ("upper_arm_r", "forearm_r", "hand_r")
            free = [p.angles[bone] for bone in chain]
            self.grip(p, -4, -10, -3, -2)
            let_go = smooth((t - .12) / .17)
            for bone, goal in zip(chain, free):
                held = p.angles[bone]
                p.angles[bone] = held + let_go * shortest(goal - held)
        if t > 1.18:
            # The shoulder plates usually hinge with the arms. Once the arms
            # unload on the floor, both plates settle back against the collar.
            self.articulate_pauldrons(p)
            load = 1 - smooth((t - 1.18) / .34)
            for plate in ("pauldron_r", "pauldron_l"):
                p.angles[plate] *= load
        self.die_props(p, t)
        return p

    def assemble(self):
        # Recoil inherits setup order. The seated forearm needs its own
        # depth key because it rests on the raised knee for the whole loop.
        def draw_offsets(**pose):
            target = {name: i for i, name in enumerate(slot_order(self.slots, **pose))}
            return [{"slot": name, "offset": target[name] - i}
                    for i, name in enumerate(self.slots) if target[name] != i]

        clips = {}
        def solved(name, duration, maker, beats, extra_tracks, *, loop=False, draw=None, cues=None):
            # Both feet and palms have fixed contacts through a fast waist turn.
            # Resolve that counter-rotation before simplifying the linear keys.
            rate = {"guard": 192, "cast": 96, "die": 96}.get(name, 60)
            times = sample_times(duration, rate, beats)
            piece = {"duration":duration,"loop":loop,
                     "tracks": bake(times,[self.articulate_pauldrons(support_garment(maker(t))) for t in times],beats) + extra_tracks}
            if draw:
                piece["drawOrder"] = draw
            if cues:
                piece["events"] = [{"t":t,"name":n} for t,n in cues]
            clips[name] = piece
        # Track 0 idle_loop owns upright breathing; Track 1 blink_loop owns asynchronous blinking.
        solved("idle_loop", 2.6, self.idle, [1.06], face([(0, "neutral")]), loop=True)
        clips["blink_loop"] = {
            "duration": 3.6,
            "loop": True,
            "tracks": [
                channel("eyes", "attachment", [
                    (0, "neutral"), (1.776, "blinking"), (1.84, "closed"),
                    (1.975, "blinking"), (2.10, "neutral"), (3.6, "neutral"),
                ], slot=True),
            ] + [
                channel(f"lid_{side}", "scale", [
                    (0, [1, 1]), (1.776, [1, 1], "push"), (1.84, [1, .24]),
                    (1.975, [1, .24], "catch"), (2.10, [1, 1]), (3.6, [1, 1]),
                ])
                for side in ("r", "l")
            ],
        }
        clips["attack"] = attack_timeline(self, draw_offsets, [*glaive_throws(self), SpellAttack(self)])
        solved("guard", .72, self.guard, [*self.guard_phrase.times, *self.guard_impact.times, *self.close_hand.times],
               face([(0, "neutral"), (.048, "attack"), (.194, "hurt"), (.247, "attack"), (.56, "neutral")],
                    [(0, "neutral"), (.052, "closed"), (.152, "hurt"), (.279, "closed"), (.55, "neutral")]) + [
                   channel("forearm_l", "attachment", [(0, "grasp")], slot=True),
                   channel("hand_r", "attachment", [(0, "hand_r"), (.054, "side"), (.07, "roll"),
                           (.086, "hang"), (.103, "block"),
                           (.527, "hang"), (.555, "roll"), (.579, "side"), (.598, "hand_r")], slot=True),
                   channel("cuff_lip_r", "attachment", [(0, None), (.086, "lip"), (.555, None)], slot=True),
                   channel("cuff_lip_l", "attachment", [(0, None), (.069, "lip"), (self.guard_catch, None), (self.guard_release, "lip"), (.564, None)], slot=True),
                   channel("hand_l", "attachment", [(0, "hand_l"), (.069, "cup"), (self.guard_catch, "grip"),
                           (self.guard_release, "cup"), (.564, "hand_l")], slot=True),
                   channel("wrap_l", "attachment", [(0, None), (.126, "cup"), (self.guard_catch, "grip"),
                           (self.guard_release, "cup"), (.483, None)], slot=True),
                   channel("sigil_inner", "attachment", [(0, None), (.168, "staff_impact"), (.263, None)], slot=True),
                   channel("sigil_inner", "alpha", [(0, [0]), (.168, [0]), (.180, [1]), (.196, [.96]),
                           (.219, [.64]), (.263, [0])], slot=True),
               ],
               cues=[(.18, "guard_brace")])
        solved("hurt", .8, self.hurt, self.hurt_phrase.times,
               face([(0, "neutral"), (.035, "hurt"), (.39, "closed"), (.455, "attack"), (.60, "neutral")],
                    [(0, "neutral"), (.035, "hurt"), (.40, "closed"), (.62, "neutral")]))
        sigil_tracks = [
            channel("sigil_outer", "attachment", [(0, None), (.09, "sigil_outer"), (.92, None)], slot=True),
            channel("sigil_outer", "alpha", [(0, [0]), (.14, [0]), (.19, [.52]), (.23, [.95]), (.65, [.95]), (.90, [0]), (1.3, [0])], slot=True),
            channel("sigil_inner", "attachment", [(0, None), (.09, "sigil_inner"), (.92, None)], slot=True),
            channel("sigil_inner", "alpha", [(0, [0]), (.14, [0]), (.19, [.48]), (.24, [.95]), (.60, [.95]), (.82, [0]), (1.3, [0])], slot=True),
            channel("sigil_core", "attachment", [(0, None), (.14, "sigil_core"), (.74, None)], slot=True),
            channel("sigil_core", "alpha", [(0, [0]), (.14, [0]), (.22, [.85]), (.26, [1.0]), (.38, [.78]), (.55, [.70]), (.72, [0]), (1.3, [0])], slot=True),
        ]
        sigil_tracks.extend(spark_tracks(self.cast(.25).track_translation("sigil_root"), [
            (.242, .60, .26, (54, 126), (278, 243)),
            (.255, .51, .33, (82, 19), (421, 49)),
            (.275, .68, .21, (48, -93), (316, -164)),
        ]))
        solved("cast", 1.3, self.cast, [*self.cast_phrase.times, *self.point_phrase.times,
               *self.sigil_phrase.times, .12, .17, .765, .91, .92],
               face([(0, "neutral"), (.09, "closed"), (.165, "attack"), (.68, "neutral")],
                    [(0, "neutral"), (.09, "closed"), (.204, "attack"), (.50, "closed"), (.735, "neutral")]) + sigil_tracks + [
                   channel("forearm_l", "attachment", [(0, "grasp")], slot=True),
                   channel("cuff_lip_l", "attachment", [(0, None), (.07, "lip"), (.91, None)], slot=True),
                   channel("hand_l", "attachment", [(0, "hand_l"), (.07, "loosen"), (.12, "gather"),
                           (.17, "casting"), (.765, "gather"), (.83, "loosen"), (.91, "hand_l")], slot=True)],
               cues=[(.25,"cast_release")])
        solved("relaxed_loop", 8, self.relaxed, [i * .5 for i in range(1, 16)],
               self.merchant_details(), loop=True,
               draw=[{"t": 0, "offsets": draw_offsets(broom="hovering", crouched=True, knee_rest=True)}])
        solved("die",2.2,self.die,[*self.death_phrase.times, *self.death_lower_phrase.times, *self.fall_overlap.times,
                                 *self.death_hat_phrase.times, *self.drop_phrase.times, .438, .467],
               face([(0,"neutral"),(.08,"hurt"),(1.05,"fallen")]) + [
                   channel("cuff_lip_r", "attachment", [(0, None), (.12, "lip")], slot=True),
                   channel("cuff_lip_l", "attachment", [(0, None), (.338, "lip")], slot=True),
                   channel("hand_l", "attachment", [(0, "hand_l"), (.338, "ground")], slot=True),
                   channel("hand_r", "attachment", [(0, "hand_r"), (.12, "curl"), (.185, "open"),
                           (1.07, "reach"), (1.235, "ground")], slot=True),
                   channel("fingers_r", "rotate", [(0, 0), (.185, -20), (.29, 5), (.47, -5),
                           (.62, 8), (.81, -4), (.97, -1), (1.07, 15), (1.235, 0)]),
                   channel("fingers_r", "scale", [(0, [1, 1]), (.185, [.68, 1]), (.33, [1, 1]),
                           (1.07, [1.18, 1]), (1.235, [1, 1])]),
               ], draw=[
                   {"t": .12, "offsets": draw_offsets(broom="dropped", crouched=True)}],
               cues=[(.12,"weapon_release")])
        return clips


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layout", type=Path)
    parser.add_argument("--images", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    subject = Performance(CanvasRig(json.loads(args.layout.read_text(encoding="utf-8-sig"))), args.images)
    clips = subject.assemble()
    args.out.mkdir(parents=True, exist_ok=True)
    save_json(args.out / "realta.rig.json", subject.rig)
    save_json(args.out / "realta.motion.json", motion(clips))
