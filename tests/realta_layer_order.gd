extends SceneTree
## Requested by KyuSeok Jung (wjdrb), 2026-12-13, Realta retrospective item 5,
## "레이어 순서만." The far sleeve used to cross the skirt during recoil.
## Check the anatomical order through interrupted actions and on both facings.
## In the merchant pose only the forearm and glove project over the knee.

const RIGHT := ["upper_arm_r", "forearm_r", "hand_r"]
const TORSO := ["torso", "breastplate", "pelvis"]
const SKIRT := ["coat_back", "coat_front", "thigh_r", "thigh_l", "shin_r", "shin_l"]
const LEFT_CUFF := ["forearm_l", "hand_l"]

var failures := {}
var samples := 0


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	for variant in ["combat", "merchant"]:
		var scene := load("res://Sts2WD/scenes/realta/%s.tscn" % variant) as PackedScene
		if scene == null:
			printerr("FAIL: cannot load Realta ", variant)
			quit(1)
			return
		for facing in [1.0, -1.0]:
			var actor := scene.instantiate()
			root.add_child(actor)
			var sprite := actor.get_node_or_null("%Visuals")
			if sprite == null or sprite.get_class() != "SpineSprite":
				printerr("FAIL: no native Spine draw order in ", variant)
				quit(1)
				return
			sprite.set_update_mode(2) # SpineConstant.UpdateMode_Manual
			await process_frame
			var skeleton: Object = sprite.get_skeleton()
			skeleton.set_scale_x(facing)
			sprite.update_skeleton(0.0)
			var label := "%s scale_x=%d" % [variant, facing]
			if variant == "merchant":
				# Keep the scene's own initial track, including its first pose and wrap.
				sample_span(sprite, label, 8.1, true)
			else:
				check_recoil(sprite, label)
			actor.free()
	for rule in failures:
		printerr("FAIL: ", rule, " at ", failures[rule])
	if failures.is_empty() and samples > 0:
		print("PASS: Realta layer order (%d poses)" % samples)
		quit(0)
	else:
		quit(1)


func check_recoil(sprite: Node, label: String) -> void:
	var state: Object = sprite.get_animation_state()
	var takes: Script = sprite.get_node("AttackMotion").get_script()
	for previous in ["idle_loop", "guard", "attack"]:
		var count: int = takes.TAKES.size() if previous == "attack" else 1
		for take in count:
			var context := "%s %s[%d]" % [label, previous, take]
			var entry: Object = state.set_animation(previous, previous == "idle_loop", 0)
			entry.set_mix_duration(0.0)
			if previous == "attack":
				takes.select_take(entry, take)
			sprite.update_skeleton(0.18 if previous == "guard" else 0.54)
			check_order(sprite, context, false)
			state.set_animation("hurt", false, 0)
			sample_span(sprite, context + " -> hurt", 0.80, false)
			state.set_animation("idle_loop", true, 0)
			sample_span(sprite, context + " -> hurt -> idle", 0.15, false)


func sample_span(sprite: Node, label: String, duration: float, seated: bool) -> void:
	# 10 ms lands on the 0.29 s cuff exposure and both ends of the 0.48–0.54 s crossing.
	for tick in range(roundi(duration * 100.0) + 1):
		sprite.update_skeleton(0.0 if tick == 0 else 0.01)
		check_order(sprite, "%s %.2fs" % [label, tick / 100.0], seated)


func check_order(sprite: Node, label: String, seated: bool) -> void:
	var positions := {}
	for slot in sprite.get_skeleton().get_draw_order():
		positions[slot.get_data().get_name()] = positions.size()
	# Spine lists the back first. The wrap drawn across a prop is independent
	# of the anatomical hand, so only compare slots at the relevant crossings.
	behind(positions, SKIRT + TORSO, RIGHT, label)
	behind(positions, ["upper_arm_l"], SKIRT + TORSO, label)
	behind(positions, LEFT_CUFF, TORSO, label)
	if seated:
		behind(positions, SKIRT, LEFT_CUFF, label)
	else:
		behind(positions, LEFT_CUFF, SKIRT, label)
	behind(positions, ["hair_r", "hair_l"], ["collar"], label)
	behind(positions, ["collar"], ["head"], label)
	samples += 1


func behind(positions: Dictionary, rear: Array, front: Array, label: String) -> void:
	for a in rear:
		for b in front:
			if not positions.has(a) or not positions.has(b) or positions[a] >= positions[b]:
				var rule := "%s (%d) must be behind %s (%d)" % [a, positions.get(a, -1), b, positions.get(b, -1)]
				if not failures.has(rule):
					failures[rule] = label
