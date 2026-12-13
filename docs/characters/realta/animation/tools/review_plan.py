"""Realta's inspection subjects are shared by the authoring package and the native camera."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

LABELS = {
    "idle_loop": "전투 대기", "blink_loop": "깜박임", "attack": "근접 공격 · 글레이브 투척 · 마력 베기",
    "guard": "방어", "hurt": "피격", "cast": "시전", "die": "쓰러짐", "relaxed_loop": "상점 대기",
    "animation": "선택 화면",
}
# These crossings do not have gameplay events. They supplement the live event keys.
POSES = {
    "idle_loop": [(.70, "귀 밑과 털 깃")],
    "attack": [(.45, "찌르기 무릎"), (1.45, "내려베기 옆머리"), (2.50, "올려베기 치마")],
    "guard": [(.14, "양손 접촉"), (.465, "왼손 해제")],
    "hurt": [(.29, "소매 안쪽"), (.48, "치마 겹침"), (.54, "팔 복귀")],
    "die": [(1.30, "견갑과 치마"), (1.66, "착지")],
    "relaxed_loop": [(4.35, "무릎 위의 왼손")],
}
EVENTS = {
    "attack_hit": "타격", "guard_brace": "방어 접촉", "weapon_release": "오른손 해제", "cast_release": "주문 방출",
}
SEAMS = (
    "upper_arm_l:forearm_l", "forearm_l:hand_l", "upper_arm_r:forearm_r", "forearm_r:hand_r",
    "head:hair_r", "head:hair_l", "collar:hair_r", "collar:hair_l", "collar:breastplate",
    "pelvis:pouch", "pelvis:coat_front", "thigh_l:shin_l", "thigh_r:shin_r", "shin_r:boot_r", "shin_l:boot_l",
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def landmarks(clip, duration, events):
    for time, title in POSES.get(clip, []):
        if time < duration:
            yield time, title
    for event in events:
        yield event.get("time", 0), EVENTS.get(event["name"], event["name"])


def publish_manifest(package, stem, title):
    build = package / "build"
    model_path = build / "skeleton.model.json"
    model = read(model_path)
    # A change to painted pixels can leave every keyed transform unchanged.
    revision = hashlib.sha256(model_path.read_bytes())
    for page in model["pages"]:
        revision.update((build / page["name"]).read_bytes())
    animations, checkpoints = [], []
    for animation in model["animations"]:
        name, duration = animation["name"], animation["duration"]
        animations.append({"id": name, "label": LABELS.get(name, name), "duration": duration})
        marks = landmarks(name, duration, animation.get("events", []))
        for index, (time, label) in enumerate(sorted(marks)):
            checkpoints.append({"id": f"{name}-{index}", "title": label, "workspace": "motion",
                                "animation": name, "time": time})
    write(package / "review.json", {
        "schema": "rig-review/1", "id": stem, "title": title, "revision": revision.hexdigest()[:16],
        "model": "build/skeleton.model.json", "motion": f"{stem}.motion.json",
        "authoring": [{"label": title, "path": f"{stem}.rig.json"}],
        "animations": animations, "checkpoints": checkpoints,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiled", type=Path)
    package = parser.parse_args().compiled
    publish_manifest(package, "realta", "레아르타 전투·상점 리그")
    publish_manifest(package / "select", "realta_select", "레아르타 선택 화면")
    (package / "seams.txt").write_text(",".join(SEAMS) + "\n", encoding="ascii")
