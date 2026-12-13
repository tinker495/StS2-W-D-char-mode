extends SceneTree
## Observation-only native SpineSprite capture; retains the full fixed viewport and never defines acceptance criteria.

const CLIPS := ["idle_loop", "attack", "guard", "hurt", "cast", "die", "relaxed_loop"]
const ALIASES := {
	"idle_combat": "idle_loop",
	"idle_merchant": "relaxed_loop",
	"relaxed": "relaxed_loop",
	"powerup": "cast",
}
const DEFAULT_FPS := 24
const VIEWPORT_ORIGIN := Vector2(240.0, 391.375)
const VIEWPORT_SCALE := Vector2(5.0 / 24.0, 5.0 / 24.0)
const DETAIL_SCALE := 3
const FRAME_SIZE := Vector2i(640, 420)
const ATTACK_SIZE := Vector2i(832, 420)

var isolated_slots: Array = []
var bone_names := PackedStringArray()


func _initialize() -> void:
	capture.call_deferred()


func _resolve_clip(raw_clip: String, variant: String) -> String:
	if raw_clip == "idle":
		return "relaxed_loop" if variant == "merchant" else "idle_loop"
	return ALIASES.get(raw_clip, raw_clip)


func capture() -> void:
	var args := OS.get_cmdline_user_args()
	var details := false
	var fps := DEFAULT_FPS
	var take := ""
	var hurt_at := -1.0
	while not args.is_empty() and args[-1].begins_with("--"):
		var option := args[-1]
		args.remove_at(args.size() - 1)
		if option == "--details":
			details = true
		elif option.begins_with("--take="):
			take = option.trim_prefix("--take=")
		elif option.begins_with("--fps="):
			fps = option.trim_prefix("--fps=").to_int()
		elif option.begins_with("--hurt-at="):
			hurt_at = option.trim_prefix("--hurt-at=").to_float()
		else:
			push_error("Unknown capture option: " + option)
			quit(1)
			return
	if args.size() < 3 or args.size() > 4 or args[0] not in ["combat", "merchant"] or fps <= 0:
		push_error("Arguments: combat|merchant clip|all output_directory [absolute_pck] [--take=name] [--fps=n] [--hurt-at=seconds] [--details]")
		quit(1)
		return
	if args.size() > 3 and not ProjectSettings.load_resource_pack(args[3], true):
		push_error("Could not mount the supplied package")
		quit(1)
		return
	if not ClassDB.class_exists("SpineSprite"):
		push_error("SpineSprite GDExtension is not loaded in this runtime host.")
		quit(1)
		return

	var viewport := SubViewport.new()
	var magnification := DETAIL_SCALE if details else 1
	viewport.transparent_bg = true
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)

	var scene_path := "res://Sts2WD/scenes/realta/%s.tscn" % args[0]
	var scene := load(scene_path) as PackedScene
	if scene == null:
		push_error("Could not load scene: " + scene_path)
		quit(1)
		return

	var requested: Array = CLIPS if args[1] == "all" else [args[1]]
	for raw_clip in requested:
		var target_clip := _resolve_clip(str(raw_clip), args[0])
		# The blade passes the target before turning back. Extend the right
		# edge without moving or rescaling the actor or the contact landmarks.
		var frame_size := ATTACK_SIZE if target_clip == "attack" else FRAME_SIZE
		viewport.size = frame_size * magnification
		var wrapper := scene.instantiate() as Node2D
		viewport.add_child(wrapper)
		await process_frame

		var visuals := wrapper.get_node_or_null("%Visuals") as Node2D
		if visuals == null or visuals.get_class() != "SpineSprite":
			push_error("Expected SpineSprite at %%Visuals in %s" % scene_path)
			quit(1)
			return

		var shadow := visuals.get_node_or_null("GroundShadow") as CanvasItem
		if shadow != null:
			shadow.visible = false

		visuals.position = VIEWPORT_ORIGIN * magnification - wrapper.position
		visuals.scale = VIEWPORT_SCALE * magnification
		visuals.set_update_mode(2) # SpineConstant.UpdateMode_Manual

		var skel_data: Resource = visuals.get_skeleton_data_res()
		var anim_res: Object = skel_data.find_animation(target_clip) if skel_data != null else null
		if anim_res == null:
			push_error("Missing Spine clip '%s' in %s" % [target_clip, scene_path])
			quit(1)
			return

		if raw_clip == requested.front():
			var spine_file: Resource = skel_data.get_skeleton_file_res()
			var source := FileAccess.get_file_as_bytes(spine_file.resource_path)
			var document: Variant = JSON.parse_string(source.get_string_from_utf8())
			if not document is Dictionary or not document.has("bones"):
				push_error("Cannot read the mounted Spine timeline: " + spine_file.resource_path)
				quit(1)
				return
			# SpineBoneData.get_name() does not expose identifiers in the game host.
			for item in document.bones:
				bone_names.append(item.name)
			if not details:
				# The mounted PCK may have different attachment keys from the checkout.
				var directory := args[2].path_join(args[0])
				DirAccess.make_dir_recursive_absolute(directory)
				var copy := FileAccess.open(directory.path_join("spine.json"), FileAccess.WRITE)
				if copy == null:
					push_error("Cannot record the mounted Spine timeline in " + directory)
					quit(1)
					return
				copy.store_buffer(source)
				copy.close()

		var anim_state: Object = visuals.get_animation_state()
		var skeleton: Object = visuals.get_skeleton()
		anim_state.clear_tracks()
		skeleton.set_to_setup_pose()
		var entry: Object = anim_state.set_animation(target_clip, target_clip.ends_with("_loop"), 0)
		if entry != null:
			# Review the complete strip. A single combat entry deliberately
			# stops after one take and would hide the later attacks here.
			if target_clip == "attack":
				entry.set_animation_end(anim_res.get_duration())
			entry.set_mix_duration(0.0)
		if args[0] == "combat" and target_clip == "idle_loop" and skel_data.find_animation("blink_loop") != null:
			var blink_entry: Object = anim_state.set_animation("blink_loop", true, 1)
			if blink_entry != null:
				blink_entry.set_mix_duration(0.0)
		visuals.update_skeleton(0.0)

		var folder: String = args[2].path_join(args[0]).path_join(str(raw_clip))
		var directory_error := DirAccess.make_dir_recursive_absolute(folder)
		if directory_error != OK:
			push_error(error_string(directory_error))
			quit(1)
			return
		if details:
			if not await capture_details(viewport, visuals, folder.path_join("details")):
				quit(1)
				return
			wrapper.free()
			continue

		var duration: float = anim_res.get_duration()
		var start := 0.0
		var length := duration
		if not take.is_empty():
			var motion := visuals.get_node_or_null("AttackMotion")
			if target_clip != "attack" or motion == null:
				push_error("An attack take needs the mounted AttackMotion controller.")
				quit(1)
				return
			var takes: Array = motion.get_script().TAKES
			var index := takes.find(StringName(take))
			if index < 0:
				push_error("Unknown attack take: " + take)
				quit(1)
				return
			# Keep the original track clock so attachment keys, contacts and
			# isolated reshoots all address the same time in the mounted file.
			length = snappedf(duration, 0.000001) / takes.size()
			start = length * index
			entry.set_track_time(start)
			visuals.update_skeleton(0.0)
		if hurt_at >= 0.0 and (take.is_empty() or hurt_at >= length):
			push_error("Choose an attack take and a hurt time inside it.")
			quit(1)
			return
		# A fractional frame at the end of the take belongs to this take.
		# Round the duration first so an exact frame boundary stays exclusive.
		var count := maxi(1, ceili(length * fps))
		if not take.is_empty():
			count = ceili(float(roundi(length * 1000000) * fps) / 1000000.0)
		var samples := []
		for frame in count:
			if frame > 0:
				visuals.update_skeleton(1.0 / fps)
			samples.append(pose_record(skeleton, entry))
			await process_frame
			await RenderingServer.frame_post_draw
			var error := viewport.get_texture().get_image().save_png(folder.path_join("%04d.png" % frame))
			if error != OK:
				push_error("Frame save failed: " + error_string(error))
				quit(1)
				return

		var recoil := {}
		if hurt_at >= 0.0:
			recoil = await capture_recoil(viewport, visuals, folder, take, hurt_at, fps)
			if recoil.is_empty():
				quit(1)
				return
		var manifest := FileAccess.open(folder.path_join("capture.json"), FileAccess.WRITE)
		if manifest == null:
			push_error("Could not write capture metadata")
			quit(1)
			return
		manifest.store_string(JSON.stringify({
			"variant": args[0], "clip": raw_clip, "resolved_clip": target_clip,
			"frame_count": count, "fps": fps, "duration": duration,
			"take": take, "start": start, "end": start + length, "recoil": recoil,
			"size": [frame_size.x, frame_size.y], "origin": [VIEWPORT_ORIGIN.x, VIEWPORT_ORIGIN.y], "scale": VIEWPORT_SCALE.x,
			"engine": Engine.get_version_info().string,
			"renderer": "gl_compatibility", "runtime": "SpineSprite", "package": args.size() > 3,
			"samples": samples,
		}, "\t"))
		manifest.close()
		print("%s/%s: %d frames" % [args[0], raw_clip, count])
		wrapper.free()

	print("CAPTURE_COMPLETE")
	quit(0)


func capture_recoil(view: SubViewport, sprite: Node2D, folder: String, take: String, at: float, fps: int) -> Dictionary:
	# Flip the skeleton itself. A mirrored PNG cannot exercise the wrist
	# projection chosen by BladeTurn during the two native mixes.
	var state: Object = sprite.get_animation_state()
	var skeleton: Object = sprite.get_skeleton()
	var controller: Script = sprite.get_node("AttackMotion").get_script()
	var windup := mini(floori(at * fps), ceili(0.15 * fps))
	var hurt: Object = sprite.get_skeleton_data_res().find_animation("hurt")
	var recovery := ceili(float(roundi(hurt.get_duration() * 1000000) * fps) / 1000000.0)
	var count := windup + recovery + ceili(0.15 * fps) + 1
	var path := folder.path_join("recoil")
	if DirAccess.make_dir_recursive_absolute(path) != OK:
		push_error("Cannot create " + path)
		return {}
	for facing in [1, -1]:
		state.clear_tracks()
		skeleton.set_to_setup_pose()
		skeleton.set_scale_x(facing)
		var origin_x := VIEWPORT_ORIGIN.x if facing == 1 else view.size.x - VIEWPORT_ORIGIN.x
		sprite.position.x = origin_x - sprite.get_parent().position.x
		var attack: Object = state.set_animation("attack", false, 0)
		controller.select_take(attack, controller.TAKES.find(StringName(take)))
		attack.set_mix_duration(0.0)
		attack.set_track_time(at - float(windup) / fps)
		sprite.update_skeleton(0.0)
		for frame in count:
			if frame > 0:
				sprite.update_skeleton(1.0 / fps)
			if frame == windup or frame == windup + recovery:
				var returning := frame != windup
				state.set_animation("idle_loop" if returning else "hurt", returning, 0)
				sprite.update_skeleton(0.0)
			await process_frame
			await RenderingServer.frame_post_draw
			var file := path.path_join("%s-%04d.png" % [facing, frame])
			if view.get_texture().get_image().save_png(file) != OK:
				push_error("Cannot save recoil capture: " + file)
				return {}
	return {"time": at, "count": count, "interrupt": windup, "idle": windup + recovery}


func pose_record(skeleton: Object, entry: Object) -> Dictionary:
	var order := []
	var attachments := {}
	for slot in skeleton.get_draw_order():
		var slot_name: String = slot.get_data().get_name()
		order.append(slot_name)
		var art: Object = slot.get_attachment()
		if art != null and slot.get_color().a > 0.0:
			attachments[slot_name] = art.get_attachment_name()
	var pivots := {}
	var bases := {}
	for bone_name in bone_names:
		var bone: Object = skeleton.find_bone(bone_name)
		var origin: Vector2 = bone.local_to_world(Vector2.ZERO)
		pivots[bone_name] = [origin.x, origin.y]
		if attachments.get("hand_l") == "rest":
			var x: Vector2 = (bone.local_to_world(Vector2.RIGHT * 100) - origin) / 100
			var y: Vector2 = (bone.local_to_world(Vector2.DOWN * 100) - origin) / 100
			bases[bone_name] = [x.x, x.y, y.x, y.y]
	return {"time": entry.get_animation_time(), "order": order, "active": attachments,
			"pivots": pivots, "bases": bases}


func isolate(visuals: Object) -> void:
	if isolated_slots.is_empty():
		return
	for slot in visuals.get_skeleton().get_draw_order():
		if slot.get_data().get_name() not in isolated_slots:
			slot.set_color(Color.TRANSPARENT)


func capture_details(viewport: SubViewport, visuals: Node2D, folder: String) -> bool:
	var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("plan.json")))
	var state: Object = visuals.get_animation_state()
	var skeleton: Object = visuals.get_skeleton()
	var entry: Object = state.get_current(0)
	var blink: Object = state.get_current(1)
	var records := []
	visuals.connect(&"world_transforms_changed", isolate)
	for pose in plan.poses:
		var layers := ["full"]
		layers.append_array(pose.layers)
		for layer in layers:
			# Reapply the same sampled pose before each mask. Otherwise an
			# unkeyed slot can keep the alpha from the preceding isolation.
			skeleton.set_to_setup_pose()
			isolated_slots = plan.layers.get(layer, [])
			entry.set_track_time(pose.time)
			if blink != null:
				blink.set_track_time(pose.time)
			visuals.update_skeleton(0.0)
			if layer == "full":
				records.append(pose_record(skeleton, entry))
			await process_frame
			await RenderingServer.frame_post_draw
			var path := folder.path_join("%s-%s.png" % [pose.id, layer])
			if viewport.get_texture().get_image().save_png(path) != OK:
				push_error("Cannot save detail capture: " + path)
				return false
	isolated_slots = []
	var output := FileAccess.open(folder.path_join("observed.json"), FileAccess.WRITE)
	if output == null:
		push_error("Cannot write capture records to " + folder)
		return false
	output.store_string(JSON.stringify({"scale": DETAIL_SCALE, "poses": records}))
	output.close()
	print("%s: %d inspection poses" % [folder, records.size()])
	return true
