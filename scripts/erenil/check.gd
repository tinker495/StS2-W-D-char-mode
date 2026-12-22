extends SceneTree
# Human requester: wjdrb, 2026-12-15. Runtime overlays could shorten the
# illuminated blade, displace the sphere or leave the wrong eyes after a blink.

const RATE := 60
const FORMS := ["silver", "auric", "lit"]
const PEOPLE := "res://Sts2WD/scenes/erenil/"
const ACTIONS := [
	"idle_loop", "offer", "price", "attack", "attack", "guard", "focus", "invoke",
	"consecrate", "eclipse", "exalt", "cast", "hurt", "low_health_loop", "die",
]

var _errors := {}
var _frames := 0


func _check(ok: bool, label: String, f: int) -> void:
	if not ok and not _errors.has(label):
		_errors[label] = f


func _attachment(pose: Object, slot: String) -> String:
	var region: Object = pose.find_slot(slot).get_attachment()
	return region.get_attachment_name() if region != null else ""


func _combat(form: int) -> void:
	var scene := load(PEOPLE + "combat.tscn") as PackedScene
	var actor := scene.instantiate()
	root.add_child(actor)
	var body: Object = actor.get_node("Visuals")
	var perf: Object = body.get_node("Performance")
	var pose: Object = body.get_skeleton()
	var state: Object = body.get_animation_state()
	var orb: Object = pose.find_bone("orb")
	var axis: Object = pose.find_bone("sun_axis")
	var blade: Object = pose.find_bone("sunlight")
	body.set_update_mode(2)
	perf.set_solar_wedge(form == 1, false, form == 2)
	for i in RATE:
		body.update_skeleton(1.0 / RATE)
	# Compare the painted blade's local axis in world space with its own
	# length at unit scale. This includes scaling on all its ancestors.
	var blink := false
	for clip in ACTIONS:
		if clip == "price":
			perf.prepare_attack(true)
		var track: Object = state.set_animation("attack" if clip == "price" else clip, false, 0)
		var end: float = track.get_animation_end() - track.get_animation_start()
		var label: String = FORMS[form] + " " + clip
		for f in ceili(end * RATE) + 1:
			body.update_skeleton(0.0 if f == 0 else 1.0 / RATE)
			_frames += 1
			var weapon := _attachment(pose, "weapon")
			_check(weapon.begins_with(FORMS[form]), label + " weapon", f)
			var gold := _attachment(pose, "iris") == "eyes_gold"
			_check(gold == (form == 2), label + " iris", f)
			if form == 2:
				var start: Vector2 = axis.local_to_world(Vector2.ZERO)
				var tip: Vector2 = blade.local_to_world(Vector2(-403, -534))
				_check(_attachment(pose, "sunlight") == "sunlight" and
						is_equal_approx(start.distance_to(tip), Vector2(403, 534).length()),
						label + " blade length", f)
			if clip in ["idle_loop", "low_health_loop", "attack", "offer", "price", "exalt", "hurt"]:
				_check(Vector2(orb.get_x(), orb.get_y()).length() < 37, label + " orb offset", f)
			if clip == "idle_loop":
				blink = blink or _attachment(pose, "eyes") == "eyes_closed"
				var hilt: Vector2 = pose.find_bone("grip").local_to_world(Vector2.ZERO)
				var elbow: Vector2 = pose.find_bone("forearm_r").local_to_world(Vector2.ZERO)
				_check(hilt.y > elbow.y and hilt.x < elbow.x, label + " resting arm", f)
	_check(blink, FORMS[form] + " idle blink", -1)
	if form == 2:
		perf.set_solar_wedge(true, false, false)
		state.set_animation("idle_loop", true, 0)
		for i in RATE * 2:
			body.update_skeleton(1.0 / RATE)
		_check(_attachment(pose, "iris").is_empty() and _attachment(pose, "weapon") == "auric",
				"reversed overlay", -1)
	actor.free()


func _merchant() -> void:
	var scene := load(PEOPLE + "merchant.tscn") as PackedScene
	var actor := scene.instantiate()
	root.add_child(actor)
	var body: Object = actor.get_node("Visuals")
	var pose: Object = body.get_skeleton()
	body.set_update_mode(2)
	var track: Object = body.get_animation_state().get_current(0)
	for f in ceili(track.get_animation_end() * RATE) + 1:
		body.update_skeleton(1.0 / RATE)
		_frames += 1
		for slot in ["blood", "weapon", "fingers_r", "iris"]:
			_check(_attachment(pose, slot).is_empty(), "merchant " + slot, f)
		_check(_attachment(pose, "eyes") in ["eyes_closed", "eyes_shop"], "merchant eyes", f)
		_check(_attachment(pose, "hand_r") == "hand_r_shop", "merchant right hand", f)
	actor.free()


func _initialize() -> void:
	await process_frame
	var args := OS.get_cmdline_user_args()
	if not ClassDB.class_exists("SpineSprite"):
		GDExtensionManager.load_extension("res://local_spine.gdextension")
	if not ClassDB.class_exists("SpineSprite") or not ProjectSettings.load_resource_pack(args[0]):
		printerr("Missing SpineSprite or installed resource pack")
		quit(1)
		return
	for form in FORMS.size():
		_combat(form)
	_merchant()
	print("Erenil frames ", _frames, " first failures ", _errors)
	if _errors.is_empty() and _frames > 0:
		print("ERENIL_CHECK_COMPLETE")
	quit(0 if _errors.is_empty() else 1)
