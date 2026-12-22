"""Check the complete raw rig-c contact matrix at delivery rates."""

# Human requester: wjdrb (2026-12-15). An Erenil wrist gap survived peak-sheet
# review. Require all raw gapOpen frames across every clip at 12/24/60 fps.

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

from rigc_package_checks import frame_path, load_json, load_report

ROOT = Path(__file__).resolve().parents[1]
RATES = (12, 24, 60)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def inspect_pair(pair, count):
    label = f"{pair['a']}:{pair['b']}"
    contact = pair["jointContact"]["frames"]
    check([f["index"] for f in contact] == list(range(count)), f"{label} incomplete contact samples")
    check(pair["status"] in ("read", "skip"), f"{label} invalid seam status")
    check(0 <= pair["banded"] <= pair["drawn"] <= count, f"{label} invalid coverage")
    check(all(f["status"] in ("joined", "separated", "unavailable") for f in contact),
          f"{label} unknown contact status")
    gap = pair["gapOpen"]
    # gapOpen.frames is sparse. Only jointContact carries a record for each frame.
    indices = [entry["index"] for entry in gap["frames"]]
    check(sorted(set(indices)) == indices and all(0 <= i < count for i in indices),
          f"{label} invalid gap frames")
    check(isinstance(gap["spans"], list) and (indices or (gap["worst"] is None and not gap["spans"])),
          f"{label} inconsistent gapOpen summary")
    return {
        "pair": label,
        "gapOpen": gap["frames"],
        "separated": [f["index"] for f in contact if f["status"] == "separated"],
        "manual": [f["index"] for f in contact if f["status"] == "unavailable"],
        "unbanded": count - pair["banded"],
    }


def inspect_run(run, build, clip, fps, requested):
    record = load_report(run / "render-run.json", "rigc-run/2")
    inputs = {item["role"]: item for item in record["inputs"]}
    for role, name in (("skeleton", "skeleton.json"), ("atlas", "skeleton.atlas"),
                       ("model", "skeleton.model.json")):
        item = inputs[role]
        check(item["sha256"] == digest(build / name), f"stale {name}")
    outputs = {item["path"]: item["sha256"] for item in record["outputs"]}

    def verify(file):
        key = file.relative_to(run).as_posix()
        check(outputs[key] == digest(file), f"changed output {key}")

    verify(run / "frames.json")
    manifest = load_report(run / "frames.json", "rigc-frames/1")
    [frames] = manifest["sets"]
    count = frames["written"]
    check(count == frames["sampled"] == 1 + math.floor(frames["duration"] * fps + .5)
          and frames["stride"] == 1 and count > 0, "incomplete frame sequence")
    viewport = manifest["viewport"]
    check(max(viewport["pixelWidth"], viewport["pixelHeight"]) == 1024, "wrong render resolution")
    directory = run / frames["dir"]
    check(directory.resolve().parent == run.resolve(), "invalid frame directory")
    for index in range(count):
        verify(frame_path(directory, index))
    verify(directory / "folds.json")
    verify(directory / "seam.json")
    folds = load_report(directory / "folds.json", "rigc-folds/1")
    seams = load_report(directory / "seam.json", "rigc-seam/1")
    for data in (frames, folds, seams):
        check(data["animation"] == clip and data["fps"] == fps, "clip or rate mismatch")
    pairs = [inspect_pair(pair, count) for pair in seams["pairs"]]
    check(sorted(item["pair"] for item in pairs) == sorted(requested), "requested seam list mismatch")
    folded = [mesh["slot"] for mesh in folds["meshes"] if mesh["frames"] or mesh["worst"] is not None]
    return {"clip": clip, "fps": fps, "frames": count, "folded": folded, "pairs": pairs}


def active_pairs(skeleton, clip, requested):
    # rig-c refuses a seam against an empty slot. Only an authored removal
    # for the entire clip certifies absence of an otherwise required prop.
    tracks = skeleton["animations"][clip].get("slots", {})
    hidden = set()
    for slot, timeline in tracks.items():
        keys = timeline.get("attachment", [])
        if keys and keys[0].get("time", 0) == 0 and all(key.get("name") is None for key in keys):
            hidden.add(slot)
    active = [pair for pair in requested if hidden.isdisjoint(pair.split(":"))]
    check(active, f"{clip} no visible contacts requested")
    return active


def render_run(output, build, clip, fps, requested, physics):
    run = output / f"raw{fps}" / clip
    run.parent.mkdir(exist_ok=True)
    # Splat a string array so PowerShell cannot bind rig-c's --out as -OutVariable.
    wrapper = "$toolArgs = [string[]]$args; & ./.tools/rig-c/setup/run.ps1 @toolArgs; exit $LASTEXITCODE"
    args = ["pwsh", "-NoProfile", "-CommandWithArgs", wrapper, "rigc", "render", "--candidate", str(build),
            "--animation", clip, "--fps", str(fps), "--max", "1024", "--folds",
            "--seam", ",".join(requested), "--out", str(run)]
    if physics and clip.endswith("_loop"):
        args += ["--preroll", "1"]
    with open(run.with_name(clip + ".log"), "wb") as log:
        subprocess.run(args, cwd=ROOT, check=True, stdout=log, stderr=subprocess.STDOUT)
    return inspect_run(run, build, clip, fps, requested)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--seam", required=True, help="Comma-separated slot_a:slot_b pairs")
    parser.add_argument("--out", type=Path, help="New directory for the raw renders")
    parser.add_argument("--jobs", type=int, default=3)
    args = parser.parse_args()
    build = args.package.resolve() / "build"
    skeleton = load_json(build / "skeleton.json")
    animations = list(skeleton["animations"])
    check(animations and all(clip and Path(clip).name == clip and clip != ".." for clip in animations),
          "expected named, single-directory animation IDs")
    slots = {slot["name"] for slot in skeleton["slots"]}
    requested = args.seam.split(",")
    check(len(set(requested)) == len(requested), "duplicate seam")
    for pair in requested:
        names = pair.split(":")
        check(len(names) == 2 and len(set(names)) == 2 and set(names) <= slots, f"invalid pair {pair}")
    physics = any(c["type"] == "physics" for c in skeleton.get("constraints", []))
    output = (args.out or ROOT / "artifacts" / f"rigc-seams-{uuid4().hex[:10]}").resolve()
    output.mkdir(parents=True, exist_ok=False)
    print(output, flush=True)
    runs, errors = [], []
    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        active = {clip: active_pairs(skeleton, clip, requested) for clip in animations}
        pending = {(clip, fps): executor.submit(render_run, output, build, clip, fps, active[clip], physics)
                   for fps in RATES for clip in animations}
        for (clip, fps), future in pending.items():
            key = f"{clip}@{fps}"
            try:
                report = future.result()
            except (ValueError, OSError, TypeError, KeyError, subprocess.CalledProcessError) as problem:
                errors.append(f"{key} incomplete: {problem}")
                continue
            report["hidden"] = [pair for pair in requested if pair not in active[clip]]
            runs.append(report)
            if report["folded"]:
                errors.append(f"{key} folded {report['folded']}")
            for pair in report["pairs"]:
                for metric in ("gapOpen", "separated"):
                    if pair[metric]:
                        errors.append(f"{key} {pair['pair']} {metric} {pair[metric]}")
            print(f"{key} {report['frames']} frames", flush=True)
    pairs = [pair for run in runs for pair in run["pairs"]]
    totals = {name: sum(len(pair[name]) for pair in pairs) for name in ("gapOpen", "separated", "manual")}
    totals["unbanded"] = sum(pair["unbanded"] for pair in pairs)
    totals["frames"] = sum(run["frames"] for run in runs)
    result = {"totals": totals, "errors": errors, "runs": runs}
    (output / "coverage.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(totals)
    if totals["manual"] or totals["unbanded"]:
        print("Review unavailable contacts and unbanded samples visually. See coverage.json and raw frames.")
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
