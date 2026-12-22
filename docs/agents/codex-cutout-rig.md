# Codex Image Tool → Godot Cutout Rig

Use this one-shot instruction when converting an approved standing image into a layered, articulated character. Read repository `AGENTS.md`, `ARTS.md`, the character art/asset specifications, and the `character-asset-pipeline` and `imagegen` skills first. Include this language rule in each task's shared preamble: agent instructions and implementation notes (including draft `NOTES.md`) are English; human-facing reports are Korean.

## Inputs and output scope

- `IDENTITY_IMAGE`: `docs/characters/<char>/base.png`.
- `POSE_IMAGE`: the target character's approved full-resolution standing/combat reference (`docs/characters/<char>/base.png` or the standing pose defined in `<char>-assets.md`). Existing combat/merchant edits start from the character's tracked production layout and part images (see `<char>`'s `animation-sources.md`, such as Realta's [production layout and part images](/docs/characters/realta/animation-sources.md#inputs-and-ownership)).
- `OUTPUT_DIRECTORY`: a fresh Git-ignored directory under `docs/characters/<char>/drafts/`.
- Goal: transparent parts, explicit ownership and rig manifests, native `SpineSprite` playback, and a comparison with official combat and scene variants. Resolve the trigger names and loaded clips separately. A single trigger can select a window within a longer track.
- Start with a reviewable standalone candidate. Promote assets or replace the runtime scene only when the user's requested scope authorizes application. Installation is a separate action.

## 1. Inspect the actual integration contract

Read the domain documentation before exploring code. Locate the character's visual scene property, the scene's required node names/types, layout markers, and the installed framework's animation interface. Record exact repository paths and members; distinguish observed contracts from assumptions.

Read the character's scene path, required `Node2D` layout markers (`Bounds`, `CenterPos`, `IntentPos`, `OrbPos`, `TalkPos`, `FormVfx`), `Visuals` container transform, and scene contract from the target's `animation-assets.md` (for example, Realta's [runtime asset guide](/docs/characters/realta/animation-assets.md)).

Trace attack, damage, death and return-to-idle dispatch before wiring clips. Follow [ADR-0008](/docs/adr/0008-native-spine-rigs-and-artifact-refresh.md) and the [local rig-c workflow](rig-c-local.md). In BaseLib 3.4.8, `HasSpineAnimation` puts the mounted combat sprite on the native animator path. See [Realta’s factory and trigger contract](/docs/characters/realta/animation-api.md) for retained children, the merchant conversion and the independent rest-site lighting bridge. A standalone render cannot establish that the game factory binds the same track.

## 2. Preserve visible pixels; generate only missing artwork

Use the exposed `image_gen` tool (currently `image_gen__imagegen`), not a terminal SDK runner. This mode needs neither `GEMINI_API_KEY` nor `OPENAI_API_KEY`. Do not install `google-genai`, invoke Gemini-dependent `split_character.py`, clone an unrelated pipeline by default, or silently switch to an API fallback.

Open both local inputs with `view_image` before generation. Pass their real paths through `referenced_image_paths`, with `transparent_background: true`. Use `num_last_images_to_include` only for conversation images without local paths; never combine the two input mechanisms.

Use the base as the identity and rendering anchor, and the selected combat image as the parting target. Preserve the setup pose, face, equipment construction, proportions, and palette. For an authorized clip that needs a distinct pose, such as seated rest or a grounded death pose, author a pose-specific drawing while preserving character identity.

First assign the existing image's visible pixels to named ownership masks. Keep all parts on the same source canvas and store masks, pivots, parents, and draw order in one manifest. Start the setup stack with the [anatomical arm order](/ARTS.md#51-combat-rest-and-merchant-standing-art) so every motion inherits the same depth across clothing, even when a clip has no explicit layer keys.

Inspect both sides of every newly exposed overlap. Hide the sleeve to check the waist, then hide the waist to check the sleeve. The original painting may supply the entire belt while leaving a belt-shaped notch in the cuff. Restore the covered material on its own layer, extending the registered crop if needed while keeping joint pivots fixed. Check the parts apart and together through the widest separation and rotation.

Check the whole material wherever it crosses a layer boundary. A face crop and a moving lock can both contain hair cut to the curve of a fur collar. Moving just one behind the fur leaves the same notch on the other. Hide the collar and inspect the assembled hair on light and dark backgrounds, then restore the collar and check the ears, neckline and tips at the largest head turn. Keep the inner hair attached to the skull so the delayed ends cannot pull the fill away from the jaw.

Begin with head+hat, torso, rear coat, both upper arms, both forearms, gripping hand, thighs, shins, feet, and one rigid weapon. Split the ribbon only if its motion needs independence. Use [anatomical names](/docs/conventions/characters/naming.md#paired-limb-and-part-naming) for paired parts. The character’s right side keeps `_r` and the left side keeps `_l` through crossed poses and mirrored playback. A small rest motion can instead use a continuous UV mesh around a few controls, preserving hand-to-face contact without cutting that contact apart.

Inspect both setup and extreme poses. Use the image tool to paint missing joint ends, the coat behind legs/weapon, or a pose-specific cel that cannot be made by rotating the original surfaces. Preserve original visible pixels over separate underpaint where practical. If a whole component must be redrawn for continuity, state which component changed and compare the new silhouette. Generated canvas position, scale, alpha and exact identity are not guaranteed; inspect and register the returned component explicitly.

### Separate hand and prop surfaces

Check every replacement hand beside the original wrist at atlas resolution. Give the cuff to the forearm alone. Extend a rounded skin wrist underneath it. Keep the back of the palm, held object and foreground fingers distinct. A digit has one owner. Follow the painted curl, nail and pad around each overlap. Reject straight cut lines, clipped fingertips, feathered alpha bands and duplicate fingers. Inspect each isolated hand without the prop for leftover handle pixels, then inspect the empty sleeve for skin or trim fragments. Restore the actual prop and inspect the grip in motion, including the shortest attachment changes and both facings.

A loose pad can sit over a grip in one pose and float off it on the next turn. For continuous hands, require one edge-connected shape at half opacity. Inspect the solid core of curled fingers after eroding the outline to catch hairline bridges. Apply the check to source art and the atlas decoded from the installed package. Include both merchant forearms and check the bracer edges for sleeve, skin and matte residue.

### Plan the contact in the full figure

Pose the real parts at preparation, the defining contact or release, and recovery. Compare these three whole figures at a fixed scale. Identify the supporting foot or seat, the leading gesture and the point the eyes follow. A grounded cast can read through the shoulders, gaze and fingertips. A change of support needs a reason in the action.

Check limb length and elbow placement from the shoulder through the wrist to the contact. For a seated hand, establish the knee and torso depth before drawing the glove. If the forearm appears too long, reconsider the bend and foreshortening before stretching the existing mesh. Keep a working drawing when the contact and silhouette already read.

### Assemble before extracting a replacement

For alternate hand and expression states, cuffs and visible clothing repairs, put the approved full-body painting beside the target full-body render at matching scale. Add the actual contact close-up and the separable artwork alongside them. Keep sleeve, bracer, hand and prop at their real relative sizes. A thinner stand-in changes the finger curl.

Generate the contact in context and extract only the material that must move independently. Keep corresponding assembled poses and pieces on the same sheet with clear gutters. Register each piece against the original joints. Replay the approach, contact and release at game size, checking the thumb opening, fingertip overlap and wrist thickness. Compare the new paint against both gloves and the leather pouch for line weight, shadow and shine. For expressions, compare the face within the hair and hat silhouette.

Use this template for an isolated hidden-surface fill.

```text
Use case: identity-preserve / precise-object-edit.
Asset type: one transparent cutout animation component / occlusion fill.
Input 1: approved base; identity, materials, proportions and rendering.
Input 2: selected standing/combat image; exact assembled pose.
Return only [named component], in its specified source-canvas placement.
Repair [observed missing surface] needed by [specific extreme pose].
Paint complete hidden joint ends with rounded overlapping material.
Assign each shoulder plate, cuff, collar, belt and skirt edge to exactly
one component; no duplicated armor or seams across adjacent parts.
Keep the whole polearm as one rigid connected component without a hand.
Preserve the approved face, apparent age, pose, palette and anatomy.
Actual transparent alpha; no labels, grid, scenery or ground shadow.
```

The tool reframes its canvas (different size, scale and placement) even when told not to. Register every result before use: search scale and translation against regions the edit should not change (for a face edit, the hair/brim ring around the face; for a blink, the face outside the eyes), then composite only the intended feathered mask. When a pose change cannot be made by rotating existing parts (a long rigid coat cannot kneel), pose the real parts by FK into a guide, render several target poses as panels of one canvas, and ask for all cels in one call; the panels stay mutually consistent and map back to source pixels by the guide's known region and scale.

After generation, copy the output from the tool-reported location into the project. Save the exact prompt and input roles with the draft. Inspect alpha, component completeness, ownership and actual-size appearance with the asset pipeline's `inspect` and `preview` commands, then open the previews.

Part extraction is expressly part of this workflow: extract atlas components into separate PNGs without repainting, scaling individual regions to fix composition, or clipping component silhouettes. Preserve the original atlas and extraction rectangles. If components overlap, regenerate them instead of cutting through their artwork. Automated conversion may split transparent gutters and resize whole components; image changes and hidden-surface painting belong to the image tool.

## 3. Record placement and joint ownership

Register every PNG, parent joint, pivot, scale and crop offset on one source canvas in pixels, with +X right and +Y down. Keep the ground anchor and setup slot order explicit. Convert once at the authoring boundary to the Spine coordinate and rotation conventions used by the rig. Preserve setup-relative transforms when mapping a posed joint back to its parent.

Generated parts are redrawn approximations, not lossless segmentation. SIFT/RANSAC may suggest placements for unchanged textured regions, but cannot guarantee exact transforms, infer hidden joints, or establish occlusion reliably. Manual reviewed anchors and draw order are the default. Record any drift from the original as unresolved rather than calling it an exact reconstruction.

Check semantic ownership at every boundary: coat fur on a leg creates a moving white shard; straw on a coat leaves an orange streak when the weapon moves. A pixel-perfect setup reconstruction alone cannot detect either error. Alpha/color-assisted masks may help a reviewed source-specific extraction, but are not a general semantic segmenter.

Use Spine setup slots for depth within the character. Apply draw-order keys at crossings and check the first mixed frames afterwards. Keep the sprite at canvas Z 0 so the game UI remains visible. Keep released props under the same visibility and modulation chain so fades affect the whole figure. Verify the handoff and front-to-back order through the final hold.

## 4. Build the native Spine rig

Author bones, slots, attachments and motion with [rig-c](rig-c-local.md). Build hip → torso → head/arms, hip → legs/coat and forearm → grip. Keep each texture’s crop offset separate from the parent-local joint transform. Use a planted target and a two-bone solve while the leg bears weight. Release the target for an intentional step or fall.

Weight meshes across anatomically connected surfaces. A forearm passing the coat must leave the coat in place. Restrict triangles to occupied regions, retain topology through timing edits and keep rigid surfaces separate from cloth. Check prop clearance at keys and between keys in source coordinates. Correct the grip path when the prop crosses the floor unintentionally and recheck the adjacent anticipation and recovery.

Key expressions, effects, attachments and draw order with the motion. Inspect both sides of every change and interrupt the action during a change. A held final silhouette can hide an abrupt handoff. Resolve effect time separately from clip length using the character’s [event and delay contract](/docs/characters/realta/animation-api.md). Let headwear, ribbons and coat settle after the torso.

Compile the Spine 4.3 model, inspect the mesh folds and export the game’s 4.2 `.spjson`, `.spatlas` and aligned atlas pages. Mount the `SpineSkeletonDataResource` on `%Visuals` through the [shared mount](/Sts2WD/scenes/shared/spine_rig_mount.gd). Preserve the target’s scene markers and place persistent controls under the child retained by the game factory. Follow the [scene mapping](/docs/characters/realta/animation-assets.md#current-scene-and-property-connections) for combat, merchant and character select.

Let the native animation state advance in gameplay. Reserve manual time samples for inspection. Exercise the actual queued return to idle, blink suspension and restoration, interruption, repeated actions, and the nonlooping death hold. Seeking directly to a final pose skips completion and mixing.

## 5. Verify and report

Use the [full seam gate](cutout-motion-review.md#full-seam-gate) for articulated rigs before delivery. Require `gapOpen == 0` on every required pair in every frame of every clip at 12, 24 and 60 fps. Check the original `seam.json` files from the current build. A contact count or a peak-frame sheet alone cannot show that the background stays covered.

Use the [motion review matrix](cutout-motion-review.md) for each affected action. Realta’s [reproduction procedure](/docs/characters/realta/animation/reproduction.md) covers native captures, isolated layers, event neighbours and seam diagnostics. Record the clip, time, active drawing, renderer and engine version. Inspect at 240×360, in the actual game composition and enlarged on light and dark backgrounds. Save normal-speed playback and the original comparison. Compare to the approved painting and the corresponding official scene with a fixed camera.

At each verification iteration, consult a relevant external primary source and connect its technique to the defect. Keep the source, technique, edits, timing and unresolved defects in ignored working records. Prefer one shared source-coordinate manifest, local regeneration and topology reuse. Follow the [documentation rules](/AGENTS.md#shared-documentation) for applied decisions and [test ownership](test-ownership.md) for exploratory observations.

For runtime promotion, preserve bounds and dispatch, run the repository build, import and PCK workflow, and verify that the resources instantiate. Check the packaged scenes in a fresh host without the source project’s import cache. This covers resource loading and native clips. Verify game factory conversion and gameplay separately. Keep experiments, review images and official references out of the package.

Report saved artifacts, prompt location, rig hierarchy, parts and Spine slot order, clips, observed visual defects, actual checks run, and unverified game integration. Human approval of visual quality remains separate from successful loading.

## Primary engine references

- [Godot 4.5 CanvasItem](https://docs.godotengine.org/en/4.5/classes/class_canvasitem.html) covers inherited visibility, modulation and Z ordering.
- [Esoteric asset preparation](https://eu.esotericsoftware.com/blog/How-to-cut-your-assets-for-animation) covers hidden surfaces and joint overlap.
- [Spine mesh attachments](https://esotericsoftware.com/spine-meshes) explains topology and weights.
- [Official animation comparison](/docs/research/sts2-official-animation-comparison.md) records scene differences and resource evidence.
