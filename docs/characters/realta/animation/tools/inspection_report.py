"""Keep native observations and reviewer navigation separate from product acceptance."""
from __future__ import annotations

import csv
import json
import math
import os
import shutil
from pathlib import Path
from urllib.parse import quote

from inspect_poses import CONTACT_HAND, HAND_PAIRS, LAYER_KEYS, PAIRS, SLOT_TITLES
from review_plan import read

HERE = Path(__file__).resolve().parent


def weighted_points(mesh, bones):
    # The sitting glove and bracer use complementary sections of the same
    # painting. Their cut is keyed by source UV, not by vertex index.
    vertices, uvs = mesh["vertices"], mesh["uvs"]
    if len(vertices) == len(uvs):
        return {}
    cursor, points = 0, {}
    for i in range(0, len(uvs), 2):
        count = int(vertices[cursor])
        cursor += 1
        weights = []
        for _ in range(count):
            joint, x, y, mass = vertices[cursor:cursor + 4]
            cursor += 4
            weights.append((bones[int(joint)]["name"], x, y, mass))
        points[tuple(uvs[i:i + 2])] = weights
    return points


def wrist_edge(spine, clip):
    if clip != "relaxed_loop":
        return []
    # Bone projection does not account for an animated deform timeline.
    animation = spine["animations"][clip]
    if animation.get("deform") or animation.get("attachments"):
        return []
    skin = next(s for s in spine["skins"] if s["name"] == "default")
    meshes = [skin["attachments"][name].get("rest") for name in ("forearm_l", "hand_l")]
    if not all(meshes) or not meshes[0].get("path") or meshes[0]["path"] != meshes[1].get("path"):
        return []
    left, right = [weighted_points(m, spine["bones"]) for m in meshes]
    return [(left[k], right[k]) for k in left.keys() & right.keys()]


def edge_reading(edge, sample):
    def world(weights):
        u, v = 0.0, 0.0
        for joint, x, y, mass in weights:
            px, py = sample["pivots"][joint]
            xx, xy, yx, yy = sample["bases"][joint]
            u += mass * (px + xx * x + yx * y)
            v += mass * (py + xy * x + yy * y)
        return u, v

    if edge and all(sample["active"].get(name) == "rest" for name in ("forearm_l", "hand_l")):
        return [len(edge), max(math.dist(world(a), world(b)) for a, b in edge)]
    return None


def capture_data(manifest, spine, output, states, wrists):
    camera = read(manifest)
    folder = manifest.parent / "details"
    plan, shots = read(folder / "plan.json"), read(folder / "observed.json")
    variant, clip = camera["variant"], camera["clip"]
    edge = wrist_edge(spine, camera["resolved_clip"])
    for sample in camera["samples"]:
        distance = edge_reading(edge, sample)
        if distance:
            wrists.writerow([variant, clip, "grid", sample["time"], *distance])

    index = {}
    for pose, sample in zip(plan["poses"], shots["poses"], strict=True):
        for layer in ["full", *pose["layers"]]:
            path = folder / f"{pose['id']}-{layer}.png"
            if not path.is_file():
                raise FileNotFoundError(path)
        centers = {bone: [round((origin + pos * camera["scale"]) * shots["scale"], 2)
                          for origin, pos in zip(camera["origin"], point)]
                   for bone, point in sample["pivots"].items()}
        pose.update(centers=centers, actual=sample["time"], active=sample["active"], order=sample["order"])
        distance = edge_reading(edge, sample)
        if distance:
            pose["wrist"] = distance
            wrists.writerow([variant, clip, "detail", sample["time"], *distance])
        index[pose["id"]] = pose

    for case in plan.get("proximity", []):
        case["center"] = [(o + p * camera["scale"]) * shots["scale"]
                          for o, p in zip(camera["origin"], case.pop("point"))]

    for span in plan["spans"]:
        mid = index[span["mid"]]
        slot = span["slot"]
        span["drawing"] = mid["active"].get(slot)
        observed = [(i, s["active"].get(slot)) for i, s in enumerate(camera["samples"])
                    if span["start"] <= s["time"] < span["end"]]
        states.writerow([variant, clip, slot, span["start"], span["end"], span["art"],
                         " ".join(map(str, span["grid"])), " ".join(str(i) for i, _ in observed),
                         " ".join(art or "-" for _, art in observed),
                         mid["actual"], span["drawing"], span["mid"]])
    relative = quote(Path(os.path.relpath(folder, output)).as_posix())
    # A sheet holds fewer samples when the earlier capture is displayed beside it.
    pages = sorted(int(p.stem.split("-")[1]) for p in (output / variant / clip).glob("dark-*.png"))
    return dict(variant=variant, clip=clip, name=camera["resolved_clip"], path=relative,
                size=[n * shots["scale"] for n in camera["size"]], duration=camera["duration"],
                scale=camera["scale"] * shots["scale"], pages=pages, frames=camera["frame_count"],
                package=camera["package"], fps=camera["fps"], engine=camera["engine"],
                start=camera.get("start", 0), proximity=plan.get("proximity", []),
                sequence_labels=plan.get("sequence_labels", []),
                comparison=(output / variant / clip / "comparison.webp").is_file(),
                recoil=(output / variant / clip / "recoil.webp").is_file(),
                **{k: plan[k] for k in ("label", "poses", "spans", "sequences", "changes", "contacts")})


def write_inspection(frames, output):
    clips = []
    with (output / "intervals.csv").open("w", encoding="utf-8-sig", newline="") as states, \
            (output / "wrist.csv").open("w", encoding="utf-8-sig", newline="") as wrists:
        slots, edges = csv.writer(states), csv.writer(wrists)
        slots.writerow(["variant", "clip", "slot", "start", "end", "key", "grid_frames", "native_frames", "native_art",
                        "native_midpoint", "drawing", "pose"])
        edges.writerow(["variant", "clip", "source", "native_time", "shared_uvs", "max_world_distance"])
        for source in sorted(frames.glob("*/spine.json")):
            spine = read(source)
            for manifest in sorted(source.parent.glob("*/capture.json")):
                clips.append(capture_data(manifest, spine, output, slots, edges))
    if not clips:
        raise ValueError("No recorded timelines for inspection")
    with (output / "proximity.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        table = csv.writer(stream)
        table.writerow(["scene", "clip", "take", "phase", "landmark", "take_seconds", "track_seconds",
                        "axis_distance_px", "assembled", "body", "broom"])
        for clip in clips:
            for case in clip["proximity"]:
                paths = [f"{clip['path']}/{case['pose']}-{key}.png"
                         for key in ("full", LAYER_KEYS[case["layer"]], LAYER_KEYS["빗자루"])]
                table.writerow([clip["variant"], clip["clip"], case["take"], case["phase"], case["name"],
                                case["local"], case["time"], round(case["distance"], 3), *paths])
    shutil.copyfile(HERE.parents[1] / "base.png", output / "painting.png")
    contacts = frames / "contacts.csv"
    if contacts.exists():
        shutil.copyfile(contacts, output / "contacts.csv")
    payload = dict(clips=clips, slots=SLOT_TITLES, pairs=PAIRS, layers=LAYER_KEYS,
                   handPairs={key: PAIRS.index(HAND_PAIRS[hand]) for key, hand in CONTACT_HAND.items()},
                   canvas=read(HERE.parent / "rigc/layout.json")["canvas"],
                   contacts=contacts.exists(), preview=(frames / "preview-seams").is_dir())
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    template = (HERE / "inspection.html").read_text(encoding="utf-8")
    (output / "index.html").write_text(template.replace("{{CAPTURES}}", data), encoding="utf-8")
    print(f"Inspection: {len(clips)} native captures -> {output / 'index.html'}")
