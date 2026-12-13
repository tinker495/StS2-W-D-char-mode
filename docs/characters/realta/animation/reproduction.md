# Rebuild and inspect the Realta Spine rigs

Begin at the repository root with the [development environment](/README.md#새-pc에서-준비하기) and the [local rig-c toolchain](/docs/agents/rig-c-local.md). The source build uses PowerShell, the repository's locked `rig-c` and Bun profile, Python with NumPy, SciPy, OpenCV and Pillow, the configured MegaDot executable (for resource import), and `<Sts2Path>/SlayTheSpire2.exe` (for `template_release` `libspine_godot` `SpineSprite` checks and frame capture). [Authoring files](/docs/characters/realta/animation-sources.md#inputs-and-ownership)

## Author and apply the rigs

```powershell
powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\dev.ps1 anim all -Variant both
```

Source mode performs these steps in order:

1. [build.ps1](rigc/build.ps1) unpacks the combat/merchant parts from [atlas.txt](rigc/atlas.txt) + [realta_skeleton.png](/Sts2WD/animations/realta/combat/realta_skeleton.png) (applying any explicit `-SeedParts <ignored-dir>` PNG overrides) and compiles the eight combat/merchant motions, then unpacks [select_atlas.txt](rigc/select_atlas.txt) + [realta_select_atlas.png](/Sts2WD/animations/realta/select/realta_select_atlas.png) and compiles the character-select overlay rig. [review_plan.py](tools/review_plan.py) derives each `review.json` from the compiled model, event keys and named poses. The revision covers the model and atlas pixels so a paint-only change also updates the review.
2. `dev.ps1 anim` gates the compiled `rig-c` output with `rigc render --folds` at 24 fps for every requested clip (including `select` when `-Clip all` is used, adding `--preroll 1` on looping clips when physics constraints exist), stopping before tracked runtime assets change if any triangle folds.
3. [import_game_rig.py](/scripts/realta/import_game_rig.py) invokes [export_spine42.py](/scripts/export_spine42.py) to emit Spine `4.2.43` `.spjson`, `.spatlas`, and 4px-aligned `.png` files into `Sts2WD/animations/realta/combat/` and `Sts2WD/animations/realta/select/`, syncing [atlas.txt](rigc/atlas.txt) and [select_atlas.txt](rigc/select_atlas.txt). MegaDot then imports the updated resources.
4. `anim` runs [check_rig.gd](/tests/rig-checks.md), [realta_instance_isolation.gd](/tests/README.md) and [realta_layer_order.gd](/tests/realta_layer_order.gd) on `<Sts2Path>/SlayTheSpire2.exe` via `Invoke-WithLocalSpineExtension` (which writes a temporary git-ignored `<project>/local_spine.gdextension` pointing to `<Sts2Path>/libspine_godot.windows.template_release.x86_64.dll` and removes it on exit). Report any specification conflict with exact evidence under [test ownership](/docs/agents/test-ownership.md).
5. [render_clip.gd](tools/render_clip.gd) steps `SpineSprite` deterministically (`UpdateMode_Manual`) at 24 fps with a fixed camera, followed by [review_frames.py](tools/review_frames.py) dark/light contact sheets and playback GIFs. The `attack` frame extends the `640×420` view to `832×420` on the right to keep the flight and turn visible at the same scale. Full attack captures cover all seven takes across `7.35 s`. A [combat trigger](/docs/characters/realta/animation-api.md#selecting-an-attack) plays only one `1.05 s` window.

To seed new or replaced part PNGs into `realta_skeleton.png` while keeping tracked `rigc/` free of loose PNGs, pass `-SeedParts <ignored-dir>` to `dev.ps1 anim` or [build.ps1](rigc/build.ps1). When adding a brand-new atlas PNG for the first time, run `.\dev.ps1 import` → `python -X utf8 scripts/check_install_package.py --sync-params` → `.\dev.ps1 import` so its `.import` sidecar acquires Tier 1 BPTC (`path.bptc`) metadata.

## Compare native playback

Use `dev.ps1 anim attack -Take spell -PreviewSeams` to iterate on one pose. The native camera follows the mounted controller's `thrust`, `downslash`, `upslash`, `throw_straight`, `throw_fall`, `throw_rise` or `spell` window. The clip clock stays absolute for matching Spine keys. The 12 fps preview observes the entire selected source clip because all seven attacks share one timeline. The standalone camera shows the authored path. A live creature supplies the target for [combat projection](/docs/characters/realta/animation-api.md#selecting-an-attack). Only the requested window is reshot in detail. The CSV covers the selected clips, including both resolved idle loops with `idle -Variant both`. Keep [full package inspection](#inspect-overlaps-and-handoffs) for delivery.

An explicit `Sts2Path` in the [local project settings](/local.props.example) avoids the Windows registry lookup on restricted hosts. Use `dev.ps1 doctor` to distinguish path discovery problems from missing dependencies.

```powershell
powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\dev.ps1 anim attack -Variant both -OutputDirectory artifacts/attack-before
powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\dev.ps1 anim attack -Variant both -OutputDirectory artifacts/attack-after -Baseline artifacts/attack-before/frames
```

For two mounted builds, supply the earlier and current PCK paths as `$before` and `$after`. Separate native processes prevent a cached resource from appearing on both sides.

```powershell
./dev.ps1 anim attack -Take upslash -CaptureFps 60 -BaselinePackage $before -PackagePath $after -FromSec 0.308 -ToSec 0.66 -Zoom 1.8 -Focus upper_arm_r -HurtAt 0.483333
```

The left and right sides of `comparison.webp` show the earlier and current captures on a shared camera at quarter speed by default. `comparison.png` shows the middle sample. The interval is relative to the selected take with an exclusive end. `-PlaybackRate` controls replay independently of sampling. For an existing `-Baseline`, match the take, camera and frame rate. A full frame sequence keeps the original timing even when the comparison is cropped.

`-HurtAt` adds `recoil.webp` at a take-relative time. The two rows replay the interruption and return to idle with opposite skeleton facings. The separate pass preserves uninterrupted frames for [motion review](/docs/agents/cutout-motion-review.md). These files remain accessible in `review/<scene>/<clip>/` when local HTML access is restricted.

## Inspect overlaps and handoffs

Open `review/index.html` in the output directory. Keep `frames/` next to `review/` because the HTML links directly to the native PNGs. Each scene supplies its own mounted skeleton and native clock. The main pass keeps the 24 fps camera and the optional baseline comparison. A second pass uses the same field of view at three times the resolution to compare the assembled pose with each side of an overlap.

- **자루 근접** compares the assembled pose, the body part and the broom at the nearest sampled approach to each shoulder, inner upper arm, face and knee. The two-handed melee grip is split at impact so a harmless overlap during preparation cannot hide a crossing in the swing. `review/proximity.csv` links the three images and gives both clocks. Distances use native capture pixels and the finite centerline from the binding to the socket. Projected landmarks approximate anatomy. Judge depth and contact from the visible contours.
- **파츠 분리** shows the same area in all three images. Compare the named crossings, the start and recovery, and the furthest sampled distance between each pair of bone origins in each take. This distance helps locate candidates. Verify the painted contours directly.
- **교체 전후** brackets each hand, finger overlay and draw-order change by up to one millisecond per side. **짧은 구간** isolates drawings with no nominal 24 fps sample. [inspect_poses.py](tools/inspect_poses.py) takes an extra midpoint even if a drawing lasts less than a frame. Follow **같은 시각에 손과 자루 분리하기** to examine the central drawing and the prop separately. Compare `review/intervals.csv` with `details/observed.json` for the grid, actual frames, drawings and native times.
- **주요 자세** compares preparation, the central pose and follow-through. Add **원화 함께 보기** to compare the full-body scale. Expand **실제 표시 순서** to read active slots from front to back at the selected or central pose. The layer-order test exercises actual interruptions into recoil, the return to idle and the seated exception in both facings. The isolated pictures show individual clip times.
- **검토 표시** records a reviewer’s progress within the current tab. Copy the address to return to that pose. These notes do not affect test results.

For the authored joint contacts, run the full package check with the seam pairs from [review_plan.py](tools/review_plan.py).

```powershell
powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\dev.ps1 anim all -Variant both -InspectSeams
```

The [package diagnostics](/scripts/check-rigc-package.ps1) cover all authored combat and merchant clips at 12 fps. `review/contacts.csv` retains every observation. **접합부** links the samples needing review to isolated native slots for the selected clips. A terminal sample can be clamped to the clip end or wrap to the loop start. Check the displayed playback time. The seated bracer and glove split one drawing, so [inspection_report.py](tools/inspection_report.py) also projects shared UV vertices through the sampled bone transforms into `review/wrist.csv`. This measurement leaves unavailable contact readings intact.

## Publish and render the PCK

```powershell
powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\dev.ps1 publish
powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File .\dev.ps1 anim all -Variant both -PackagePath artifacts/mods/Sts2WD/Sts2WD.pck
```

Package mode mounts `artifacts/mods/Sts2WD/Sts2WD.pck` inside a clean host directory (`import_s3tc_bptc=true` + temporary `<host>/local_spine.gdextension`) and renders `combat.tscn` and `merchant.tscn` directly from the packed `.spjson`, `.spatlas`, and `.bptc.ctex` entries. The same viewer uses the timeline read from the PCK. Omit `-InspectSeams` here because the loose parts and 4.3 authoring model belong to the source build.

## Live transitions

Verify Track 0 action-to-idle mix transitions (`attack`, `guard`, `hurt`, `cast` → `idle_loop`), Track 1 `blink_loop` suspension during actions and automatic restoration on `idle_loop`, Spine events (`attack_hit` at `0.54 s`, `guard_brace` at `0.18 s`, `cast_release` at `0.25 s`, `weapon_release` at `0.12 s`), settled `die` hold (`1.66`–`2.20 s`), and `FlipX` mirroring against the [Spine dispatch contract](/docs/characters/realta/animation-api.md).
