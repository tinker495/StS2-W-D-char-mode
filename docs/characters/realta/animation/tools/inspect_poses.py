"""Select matched pictures using only the skeleton and poses read by the native capture."""
from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from functools import cache
from pathlib import Path

from review_plan import LABELS, landmarks, read, write

# A material may straddle several slots. The hair comparison needs the lock
# painted into the face as well as both independent rear pieces.
LAYERS = {
    "단발과 얼굴": "head hair_l hair_r eyes mouth",
    "목의 털 깃": "collar",
    "모자": "hat hat_back",
    "왼팔": "upper_arm_l pauldron_l forearm_l hand_l cuff_lip_l wrap_l",
    "오른팔": "upper_arm_r pauldron_r forearm_r hand_r cuff_lip_r",
    "허리와 치마": "torso pelvis coat_back coat_front",
    "치마": "coat_back coat_front",
    "허리띠": "pelvis",
    "주머니": "pouch",
    "견갑": "pauldron_r pauldron_l",
    "상의와 소매": "torso breastplate upper_arm_r upper_arm_l",
    "다리": "thigh_r thigh_l shin_r shin_l boot_r boot_l",
    "빗자루": "weapon weapon_head_front weapon_head ribbon ribbon_long ribbon_short",
}
# Keep file names ASCII, independent from the reviewer's language.
LAYER_KEYS = {title: f"p{i:02d}" for i, title in enumerate(LAYERS)}
PAIRS = [
    ("머리와 깃", "단발과 얼굴", "목의 털 깃", "head", "chest"),
    ("모자와 머리", "모자", "단발과 얼굴", "hat_tip", "head"),
    ("소매와 허리", "왼팔", "허리와 치마", "forearm_l", "pelvis"),
    ("허리선", "허리띠", "치마", "pelvis", "coat_l"),
    ("가죽끈", "주머니", "허리띠", "pouch", "pelvis"),
    ("견갑 안쪽", "견갑", "상의와 소매", "pauldron_r", "chest"),
    ("무릎과 치마", "치마", "다리", "shin_l", "pelvis"),
    ("오른손과 자루", "오른팔", "빗자루", "hand_r", "shaft_axis"),
    ("왼손과 자루", "왼팔", "빗자루", "hand_l", "shaft_axis"),
    ("왼손과 무릎", "왼팔", "다리", "hand_l", "shin_l"),
]
SLOT_TITLES = {"hand_r": "오른손", "hand_l": "왼손", "wrap_l": "감싼 손가락", "order": "그리기 순서"}
HAND_PAIRS = {pair[3]: pair for pair in PAIRS if pair[4] == "shaft_axis"}
CONTACT_HAND = {"hand_r": "hand_r", "hand_l": "hand_l", "wrap_l": "hand_l", "order": "hand_r"}
TAKE_LABELS = {
    "thrust": "찌르기", "downslash": "내려베기", "upslash": "올려베기",
    "throw_straight": "직선 투척", "throw_fall": "투척 내려베기", "throw_rise": "투척 올려베기",
    "spell": "마력 베기",
}


@cache
def binding_offset():
    # The hand slides along the wood. Reconstruct the ferrule from the two
    # rigid weapon pivots instead of extending the grip line past either end.
    # (438, 1154) is the painted center of the binding above the bristles.
    layout = read(Path(__file__).resolve().parent.parent / "rigc/layout.json")
    setup = {b["name"]: complex(*b["pivot"]) for b in layout["bones"]}
    return (complex(438, 1154) - setup["weapon"]) / (setup["blade_roll"] - setup["weapon"])


def shaft_neighbours(window, scale, impact):
    """Rank projected approaches separately while both hands hold the shaft."""
    nearest = {}
    for sample in window:
        if not sample["active"].get("weapon") or "blade_roll" not in sample["pivots"]:
            continue
        p = {key: complex(*xy) for key, xy in sample["pivots"].items()}
        socket = p["blade_roll"]
        ferrule = p["weapon"] + (socket - p["weapon"]) * binding_offset()
        shaft = socket - ferrule
        if not shaft:
            continue
        phase = "전체"
        if impact is not None:
            before = sample["time"] < impact
            if sample["active"].get("wrap_l"):
                phase = "양손 · 타격 전" if before else "양손 · 타격 후"
            else:
                phase = "준비" if before else "회수"
        targets = [("얼굴", "단발과 얼굴", (p["head"] + p["lid_l"] + p["lid_r"]) / 3)]
        for side, name in (("r", "오른"), ("l", "왼")):
            shoulder = p["upper_arm_" + side]
            # There is no armpit bone. Follow the inside of the moving
            # upper arm toward the torso, independently of the shoulder cap.
            inside = (3 * shoulder + p["forearm_" + side] + p["chest"]) / 5
            targets.extend([(name + "쪽 어깨", name + "팔", shoulder),
                            (name + "쪽 겨드랑이", name + "팔", inside),
                            (name + "쪽 무릎", "다리", p["shin_" + side])])
        for name, layer, point in targets:
            fraction = min(1, max(0, ((point - ferrule) / shaft).real))
            distance = abs(point - (ferrule + fraction * shaft)) * scale
            key = name, phase
            if key not in nearest or distance < nearest[key]["distance"]:
                nearest[key] = dict(name=name, phase=phase, layer=layer, time=sample["time"],
                                    point=[point.real, point.imag], distance=distance)
    return sorted(nearest.values(), key=lambda case: case["distance"])


def intervals(timeline, initial, duration):
    keys = [(key.get("time", 0), key.get("name")) for key in timeline if key.get("time", 0) < duration]
    if not keys or keys[0][0] > 0:
        keys.insert(0, (0.0, initial))
    for (start, art), (end, _) in zip(keys, keys[1:] + [(duration, None)]):
        if end > start:
            yield start, end, art


def read_contacts(directory, frames):
    manual = defaultdict(list)
    with (frames / "contacts.csv").open("w", newline="", encoding="utf-8-sig") as stream:
        table = csv.writer(stream)
        table.writerow(["animation", "frame", "time", "a", "b", "status", "reason"])
        for path in sorted(directory.glob("*/frames.json")):
            for clip in read(path)["sets"]:
                name = clip["animation"]
                report = read(path.parent / clip["dir"] / "seam.json")
                for pair in report["pairs"]:
                    values = {s["index"]: s for s in pair.get("jointContact", {}).get("frames", [])}
                    a, b = pair["a"], pair["b"]
                    for index in range(clip["written"]):
                        sample = values.get(index, {"status": "missing", "reason": "missing contact sample"})
                        time = sample.get("time", index / clip["fps"])
                        table.writerow([name, index, time, a, b, sample["status"], sample.get("reason")])
                        if sample["status"] != "joined":
                            manual[name].append({"time": time, "a": a, "b": b, "status": sample["status"],
                                                 "reason": sample.get("reason")})
    return manual


def select_poses(capture, spine, contacts):
    clip = capture["resolved_clip"]
    animation = spine["animations"][clip]
    samples = capture["samples"]
    duration = round(capture["duration"], 6)
    first = round(capture.get("start", 0), 6)
    last = round(capture.get("end", duration), 6)
    selected = capture.get("take")
    events = animation.get("events", [])
    poses, spans, changes, sequences, sequence_labels = {}, [], [], [], []
    proximity = []
    layers = {LAYER_KEYS[k]: v.split() for k, v in LAYERS.items()}

    def shot(time, reason, areas=(), parts=()):
        time = round(time, 9)
        pose = poses.setdefault(time, {"id": f"{len(poses):04d}", "time": time, "reasons": [], "layers": []})
        if reason not in pose["reasons"]:
            pose["reasons"].append(reason)
        for part in [*parts, *(name for pair in areas for name in pair[1:3])]:
            layer = LAYER_KEYS[part]
            if layer not in pose["layers"]:
                pose["layers"].append(layer)
        return pose["id"]

    # Each attack is a separate entry in gameplay, even though capture walks
    # the entire track. A peak in one take cannot represent the others.
    takes = max(1, sum(event["name"] == "attack_hit" for event in events))
    labels = list(TAKE_LABELS.values()) if clip == "attack" else []
    for take in range(takes):
        start, end = round(duration * take / takes, 6), round(duration * (take + 1) / takes, 6)
        if start >= last or end <= first:
            continue
        window = [s for s in samples if start <= round(s["time"], 6) < end]
        beats = [e.get("time", 0) for e in events if start <= e.get("time", 0) < end]
        center = beats[0] if beats else (start + end) / 2
        if clip == "die":
            center = duration / 2
        take_label = labels[take] if take < len(labels) else LABELS.get(clip, clip)
        sequence_labels.append(take_label)
        sequences.append([shot((start + center) / 2, "준비"),
                          shot(center, "중심 자세", PAIRS),
                          shot((end + center) / 2, "후속 동작")])
        shot(start, "시작", PAIRS)
        shot(max(start, end - 1 / capture["fps"]), "끝 자세", PAIRS)
        if window:
            for pair in PAIRS:
                title, _, _, a, b = pair
                peak = max(window, key=lambda s: math.dist(s["pivots"][a], s["pivots"][b]))
                shot(peak["time"], f"{title} · 본 간격 최대", [pair])
            for case in shaft_neighbours(window, capture["scale"], center if clip == "attack" else None):
                label = case["name"] + " · 자루 최근접"
                case["pose"] = shot(case["time"], label, parts=(case["layer"], "빗자루"))
                case["local"] = round(case["time"] - start, 6)
                case["take"] = take_label
                proximity.append(case)
    for time, title in landmarks(clip, duration, events):
        if first <= time < last:
            shot(time, title, PAIRS)

    initial = {s["name"]: s.get("attachment") for s in spine["slots"]}
    for slot, title in SLOT_TITLES.items():
        if slot == "order":
            timeline = animation.get("drawOrder", [])
        else:
            timeline = animation.get("slots", {}).get(slot, {}).get("attachment", [])
        if not timeline:
            continue
        # Keep the two physical surfaces available at the exact displayed
        # state, including a finger overlay that only lasts between two ticks.
        hand_pair = HAND_PAIRS[CONTACT_HAND[slot]]
        sections = [(max(a, first), min(b, last), art)
                    for a, b, art in intervals(timeline, initial.get(slot), duration)
                    if a < last and b > first]
        for i, (start, end, art) in enumerate(sections):
            if slot != "order":
                midpoint = shot((start + end) / 2, f"{title} · 구간 중간", [hand_pair])
                # Keep the nominal sample grid separate from Spine's accumulated
                # float time. A key can fall on opposite sides of the two clocks.
                spans.append({"slot": slot, "art": art, "start": start, "end": end, "mid": midpoint,
                              "grid": [j for j in range(len(samples)) if start <= first + j / capture["fps"] < end]})
            if i:
                # Keep the two neighbours inside their own intervals, including
                # states shorter than a playback frame.
                previous, _, old = sections[i - 1]
                delta = min(.001, (start - previous) / 2, (end - start) / 2)
                ids = [shot(t, f"{title} · {phase}", [hand_pair] if t == start else []) for t, phase in
                       [(start - delta, "직전"), (start, "전환"), (start + delta, "직후")]]
                changes.append({"slot": slot, "from": old, "to": art, "time": start, "poses": ids})
    # Probe each unavailable sample at the reported time. A 12 fps terminal
    # frame may extend to the next tick beyond the native one-shot's duration.
    # The same source observations feed both scenes, each with its own pose IDs.
    contacts = [dict(case) for case in contacts if first <= case["time"] and (case["time"] < last or last == duration)]
    for case in contacts:
        key = shot(min(case["time"], duration), "접합부 확인")
        case["pose"] = key
        pose = poses[round(min(case["time"], duration), 9)]
        for slot in (case["a"], case["b"]):
            layer = "slot_" + slot
            layers[layer] = [slot]
            if layer not in pose["layers"]:
                pose["layers"].append(layer)
    return {
        "label": TAKE_LABELS.get(selected, LABELS.get(clip, clip)), "sequences": sequences,
        "sequence_labels": sequence_labels,
        "layers": layers, "contacts": contacts, "proximity": proximity,
        "poses": [poses[t] for t in sorted(poses)], "spans": spans,
        "changes": sorted(changes, key=lambda change: change["time"]),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("--seams", type=Path)
    args = parser.parse_args()
    frames = args.frames
    contacts = read_contacts(args.seams, frames) if args.seams else {}
    for source in sorted(frames.glob("*/spine.json")):
        skeleton = read(source)
        for manifest in sorted(source.parent.glob("*/capture.json")):
            capture = read(manifest)
            cases = contacts.get(capture["resolved_clip"], [])
            plan = select_poses(capture, skeleton, cases)
            folder = manifest.parent / "details"
            folder.mkdir()
            write(folder / "plan.json", plan)
            count = sum(1 + len(pose["layers"]) for pose in plan["poses"])
            print(f"{manifest.parent.relative_to(frames)}: {len(plan['poses'])} poses, {count} captures")
    print("PLAN_COMPLETE")
