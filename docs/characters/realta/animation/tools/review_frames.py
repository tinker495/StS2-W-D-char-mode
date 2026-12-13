"""Build complete-frame review sheets and playback GIFs from native captures.

All inputs are explicit arguments. An optional baseline is another capture made
with the same tool/camera; no earlier draft, official capture or local cache is
required. Outputs aid human review and are not image acceptance oracles.
"""
import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from inspection_report import write_inspection


def read_capture(folder):
    metadata = json.loads((folder / "capture.json").read_text(encoding="utf-8"))
    paths = [folder / f"{index:04d}.png" for index in range(metadata["frame_count"])]
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        raise ValueError(f"Missing native frames: {missing[:3]}")
    return metadata, paths


def composite(path, size, background):
    result = Image.new("RGB", tuple(size), background)
    if path is not None:
        with Image.open(path) as source:
            image = source.convert("RGBA")
            if image.size != tuple(size):
                raise ValueError(f"Frame size disagrees with capture metadata: {path}")
            result.paste(image, (0, 0), image.getchannel("A"))
    return result


def save_strip(path, pictures, fps, rate):
    times = [round(i * 1000 / (fps * rate)) for i in range(len(pictures) + 1)]
    pictures[0].save(path, save_all=True, append_images=pictures[1:],
                     duration=[b - a for a, b in zip(times, times[1:])], loop=0, quality=92, method=2)
    for picture in pictures:
        picture.close()


def strip_labels():
    try:
        return ImageFont.truetype("malgunbd.ttf", 15), ("수정 전", "수정 후")
    except OSError:
        return ImageFont.load_default(), ("A", "B")


def write_recoil(destination, sources, rate):
    camera = sources[-1][0]
    recoil = camera["recoil"]
    if any(meta.get("recoil") != recoil for meta, _ in sources):
        raise ValueError("Capture both sides with the same -HurtAt, or use -BaselinePackage.")
    w, h = camera["size"]
    font, labels = strip_labels()
    pictures = []
    for i in range(recoil["count"]):
        frame = Image.new("RGB", ((w + 2) * len(sources) - 2, 2 * h + 36), (17, 25, 38))
        draw = ImageDraw.Draw(frame)
        stages = ("공격", "피격", "대기") if labels[0] != "A" else ("attack", "hurt", "idle")
        stage = stages[0] if i < recoil["interrupt"] else stages[1] if i < recoil["idle"] else stages[2]
        for col, (_, paths) in enumerate(sources):
            x = col * (w + 2)
            elapsed = (i - recoil["interrupt"]) / camera["fps"]
            label = labels[col] if len(sources) == 2 else camera["take"]
            draw.text((x + 14, 6), f"{label}   {stage}   {elapsed:+.3f}s", fill="#d7dde5", font=font)
            for row, facing in enumerate((1, -1)):
                path = paths[0].parent / "recoil" / f"{facing}-{i:04d}.png"
                with composite(path, camera["size"], (38, 49, 66)) as view:
                    frame.paste(view, (x, 34 + row * (h + 2)))
        pictures.append(frame)
    save_strip(destination / "recoil.webp", pictures, camera["fps"], rate)


def write_comparison(destination, sources, options):
    camera = sources[-1][0]
    fps = camera["fps"]
    count = min(len(frames) for _, frames in sources)
    start = math.ceil(options.from_sec * fps)
    end = min(count, math.ceil(options.to_sec * fps)) if options.to_sec is not None else count
    if start >= end:
        raise ValueError(f"No common frames in the selected interval for {destination.name}")
    size = camera["size"]
    w, h = size
    box = None
    if options.zoom > 1:
        # Lock the camera to both recordings. Tracking each shoulder separately
        # would erase precisely the movement the reviewer wants to see.
        points = [sample["pivots"][options.focus] for meta, _ in sources
                  for sample in meta["samples"][start:end]]
        corner = []
        for axis, extent in enumerate(size):
            values = [p[axis] for p in points]
            center = camera["origin"][axis] + camera["scale"] * (min(values) + max(values)) / 2
            width = round(extent / options.zoom)
            edge = max(0, min(extent - width, round(center - width / 2)))
            corner.append((edge, edge + width))
        box = (corner[0][0], corner[1][0], corner[0][1], corner[1][1])

    font, labels = strip_labels()
    pictures = []
    for i in range(start, end):
        frame = Image.new("RGB", (2 * w + 2, h + 34), (17, 25, 38))
        draw = ImageDraw.Draw(frame)
        for col, (_, paths) in enumerate(sources):
            x = col * (w + 2)
            with composite(paths[i], size, (38, 49, 66)) as view:
                frame.paste(view.resize(size, Image.Resampling.LANCZOS, box) if box else view, (x, 34))
            draw.text((x + 14, 6), labels[col], fill=("#d7dde5", "#8be0d2")[col], font=font)
            stamp = (f"{i / fps:.3f}초    {options.rate:g}배속    {options.zoom:g}배 확대" if labels[0] != "A"
                     else f"{i / fps:.3f}s    {options.rate:g}x    zoom {options.zoom:g}x")
            draw.text((x + w - 14 - draw.textlength(stamp, font=font), 6), stamp, fill="#d7dde5", font=font)
        pictures.append(frame)
    pictures[len(pictures) // 2].save(destination / "comparison.png")
    save_strip(destination / "comparison.webp", pictures, fps, options.rate)


def build_review(folder, destination, baseline, options):
    metadata, frames = read_capture(folder)
    previous = []
    if baseline is not None:
        before, previous = read_capture(baseline)
        for field in ("variant", "clip", "fps", "size", "origin", "scale", "renderer"):
            if before[field] != metadata[field]:
                raise ValueError(f"Incompatible comparison {field}: {baseline} / {folder}")
        if (before.get("take") or "") != (metadata.get("take") or ""):
            raise ValueError("Use matching attack takes, or use -BaselinePackage to recapture the earlier take.")
    destination.mkdir(parents=True, exist_ok=False)
    sources = [(metadata, frames)]
    if previous:
        sources.insert(0, (before, previous))
        write_comparison(destination, sources, options)
    if metadata.get("recoil"):
        write_recoil(destination, sources, options.rate)
    width, height = metadata["size"]
    fps = metadata["fps"]
    dark = (34, 39, 48)
    playback = [composite(path, metadata["size"], dark) for path in frames]
    # GIF durations use centiseconds. Distribute rounding across the sequence.
    durations = [10 * (round((n + 1) * 100 / fps) - round(n * 100 / fps)) for n in range(len(frames))]
    playback[0].save(destination / "playback.gif", save_all=True, append_images=playback[1:],
                     duration=durations, loop=0, optimize=False)
    for image in playback:
        image.close()
    samples_per_page = 3 if baseline is not None else 6
    columns = 2 if baseline is not None else 3
    count = max(len(frames), len(previous))
    for theme, color in (("dark", dark), ("light", (235, 235, 235))):
        for start in range(0, count, samples_per_page):
            items = []
            for index in range(start, min(start + samples_per_page, count)):
                groups = [("before", previous), ("after", frames)] if baseline is not None else [("current", frames)]
                for label, sequence in groups:
                    path = sequence[index] if index < len(sequence) else None
                    suffix = "" if path is not None else " (no frame)"
                    time = metadata.get("start", 0) + index / fps
                    items.append((path, f"{label} {index:04d}  t={time:.4f}s{suffix}"))
            rows = (len(items) + columns - 1) // columns
            sheet = Image.new("RGB", (columns * width, rows * (height + 24)), color)
            drawing = ImageDraw.Draw(sheet)
            for cell, (path, label) in enumerate(items):
                x, y = (cell % columns) * width, (cell // columns) * (height + 24)
                drawing.text((x + 8, y + 5), label, fill="white" if theme == "dark" else "black")
                sheet.paste(composite(path, metadata["size"], color), (x, y + 24))
            sheet.save(destination / f"{theme}-{start:04d}.png")
            sheet.close()
    print(f"{metadata['variant']}/{metadata['clip']}: {count} frame positions, sheets and GIF -> {destination}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path, help="Capture root containing variant/clip/capture.json")
    parser.add_argument("output", type=Path, help="New review directory")
    parser.add_argument("--baseline", type=Path, help="Optional previous capture root")
    parser.add_argument("--from-sec", type=float, default=0, help="Relative to the selected take")
    parser.add_argument("--to-sec", type=float, help="Exclusive end in seconds")
    parser.add_argument("--zoom", type=float, default=1)
    parser.add_argument("--focus", default="chest", help="Bone at the center of the shared crop")
    parser.add_argument("--rate", type=float, default=0.25)
    args = parser.parse_args()
    if not 1 <= args.zoom <= 8 or not .05 <= args.rate <= 4 or args.from_sec < 0:
        parser.error("Use 1–8x zoom, 0.05–4x playback speed and a nonnegative start.")
    captures = sorted(args.frames.glob("*/*/capture.json"))
    if not captures:
        parser.error("No native captures found")
    if args.output.exists():
        parser.error("Use a fresh review output directory")
    for manifest in captures:
        relative = manifest.parent.relative_to(args.frames)
        baseline = args.baseline / relative if args.baseline is not None else None
        build_review(manifest.parent, args.output / relative, baseline, args)
    if any(args.frames.glob("*/spine.json")):
        write_inspection(args.frames, args.output)
    print("REVIEW_COMPLETE")


if __name__ == "__main__":
    main()
