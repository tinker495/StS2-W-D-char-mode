"""A common breathing cycle for all three standing paintings."""

from keyframes import CLOTH_LAG, clip, follow, legs, rotate


def ready(form):
    # The palm follows the elbow by another 71 ms. The longer silhouette
    # settles a little farther back over the same weight shift and planted feet.
    wrist = {
        "silver": [-2, 1, 0, -2, -4, -3, -3, -2],
        "gold": [-1, 2, 1, -1, -3, -2, -2, -1],
        "light": [-4, -1, -2, -4, -6, -6, -5, -4],
    }[form]
    tracks = legs([(0, -3, 28), (.68, -9, 21), (1.48, -12, 18), (2.088, -4, 28),
                    (2.72, 19, 57), (3.198, 21, 53), (3.878, 9, 38), (4.6, -3, 28)])
    tracks += follow([0, .851, 1.52, 2.168, 2.637, 3.158, 3.861, 4.6],
                     {"forearm_r": .107, "hand_r": .178, "carry": .225, "forearm_l": .11, "hand_l": .152},
                     chest=[-5, -4, -2, -6, -12, -11, -7, -5],
                     upper_arm_r=[-4, -5, -6, -4, -1, .5, -2, -4],
                     forearm_r=[9, 7, 6, 11, 17, 15, 11, 9],
                     hand_r=wrist, carry=[0] * 8,
                     upper_arm_l=[11, 12, 14, 14, 18, 17, 9, 11],
                     forearm_l=[-6, -8, -6, -2, 5, 4, -4, -6],
                     hand_l=[-3, -6, -7, -9, -9, -10, -2, -3])
    tracks += rotate([0, .942, 1.665, 2.216, 2.47, 2.86, 3.216, 3.951, 4.6],
                     head=[3, 2, 2, 3, -1, 1, 8, 5, 3])
    tracks += follow([0, .789, 1.547, 2.145, 2.709, 3.147, 3.819, 4.6],
                     {bone: lag * 2.8 for bone, lag in CLOTH_LAG.items()},
                     hair=[-1, -4, -2, 1, -2, 3, .1, -1], hair_mid=[-1, -3, -4, 1, -2, 4, 1, -1],
                     hair_tail=[0, -4, -4, 2, -2, 3, 2, 0], braid=[2, -2, -3, 2, 6, -1, 0, 2],
                     braid_tip=[2, -3, -2, 1, 3, 1, -2, 2], robe=[-1, -2, -2, 1, -2, 1, -1, -1],
                     hem_r=[-2, -5, -3, 0, -4, 3, -3, -2], hem_l=[1, -2, -1, 0, 2, -2, 2, 1],
                     cords=[1, -2, 0, 3, -5, 2, -2, 1], tassels=[1, -3, -1, 2, -3, 3, -2, 1])
    return clip(4.6, tracks, loop=True)
