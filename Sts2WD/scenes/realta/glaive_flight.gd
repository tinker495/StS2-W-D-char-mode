extends Node2D

const Motion := preload("res://Sts2WD/scenes/realta/attack_motion.gd")
const Ground := preload("res://Sts2WD/scenes/realta/ground_contacts.gd")
const GlaiveWake := preload("res://Sts2WD/scenes/realta/glaive_wake.gd")
const RELEASE := .34
const IMPACT := Motion.IMPACT
const DRIVE := .592
const PASS := .663
const CATCH := .84
# The two drawings share a curved cutting edge, reflected in blade_roll.
const EDGE := Vector2(346.83, 30.85)
const TIP := Vector2(464.65, -49.59)
const BROOM_CORNER := Vector2(-687, 106)

var _weapon: Object
var _blade: Object
var _axis: Object
var _ray: Object
var _pierce: Object
var _cut: Object
var _back: Object
var _prop: Array[Object] = []
var _target: Node2D
var _contact := Vector2.ZERO
var _aimed := false
var _playing := false
var _flying := false
var _raised := false
var _recalling := false
var _last_center: Vector2
var _recall_from: Vector2
var _wake: GlaiveWake


func _ready() -> void:
	var sprite := get_parent()
	if not sprite.has_signal(&"world_transforms_changed"):
		return
	var skeleton: Object = sprite.get_skeleton()
	_weapon = skeleton.find_bone("weapon")
	_blade = skeleton.find_bone("blade_roll")
	_axis = skeleton.find_bone("shaft_axis")
	_ray = skeleton.find_bone("thrust_streak")
	_pierce = skeleton.find_bone("thrust_flash")
	_cut = skeleton.find_bone("cut_flash")
	var arc: Object = skeleton.find_slot("cut_arc")
	_back = skeleton.find_slot("weapon_head")
	_prop = [_weapon, _blade]
	for ribbon in ["ribbon", "ribbon_long", "ribbon_short", "ribbon_long_tip", "ribbon_short_tip"]:
		_prop.append(skeleton.find_bone(ribbon))
	if null in _prop or null in [_axis, _back, arc, _ray, _pierce, _cut]:
		push_warning("Realta's glaive sockets are missing. Using the baked attack path.")
		return
	_wake = GlaiveWake.new(arc)
	sprite.connect(&"world_transforms_changed", _on_pose)


func begin(attack: bool, marker: Node2D) -> void:
	if _wake == null:
		return
	_wake.clear()
	_playing = attack
	_aimed = is_instance_valid(marker)
	_target = marker
	if _aimed:
		_contact = marker.global_position
	# A second play or retaliation may interrupt the return. A local-space
	# mix of a long offset through a turning wrist would orbit the player.
	_recalling = _flying or _recalling
	_recall_from = _last_center
	_flying = false


static func _position(bone: Object) -> Vector2:
	return Vector2(bone.get_world_x(), bone.get_world_y())


static func _shift(bone: Object, amount: Vector2) -> void:
	bone.set_world_x(bone.get_world_x() + amount.x)
	bone.set_world_y(bone.get_world_y() + amount.y)


func _on_pose(sprite: Object) -> void:
	if not _playing and not _recalling:
		return
	var entry: Object = sprite.get_animation_state().get_current(0)
	if entry == null:
		_set_foreground(false)
		_recalling = false
		_flying = false
		_playing = false
		_wake.clear()
		return
	if _recalling:
		if entry.get_mix_time() < entry.get_mix_duration():
			var phase: float = entry.get_mix_time() / entry.get_mix_duration()
			_move(_recall_from.lerp(_position(_axis), smoothstep(0, 1, phase)))
			return
		_recalling = false
	if not _playing:
		_set_foreground(false)
		return
	var length: float = entry.get_animation().get_duration() / Motion.TAKES.size()
	var time: float = entry.get_animation_time()
	var take := floori(time / length)
	var t := time - length * take
	var throwing: bool = take < Motion.TAKES.size() and Motion.TAKES[take] in Motion.THROWS
	_flying = throwing and t > RELEASE and t < CATCH
	_set_foreground(_aimed and _flying)
	if _aimed and throwing and t <= IMPACT + .00001:
		if is_instance_valid(_target) and _target.is_inside_tree():
			_contact = _target.global_position
		_shorten_release(t, absf(to_local(_contact).x))
	if not _flying:
		_wake.clear()
		return
	# The authored flash is at the contact mark on the steel. In sprite
	# coordinates it already includes both skeleton and parent reflections.
	if _aimed:
		var straight: bool = Motion.TAKES[take] == &"throw_straight"
		var flash := _pierce if straight else _cut
		var offset := to_local(_contact) - _position(flash)
		_shift(flash, offset)
		if _back.get_attachment() == null:
			_level_rising_cut(t, signf(sprite.get_skeleton().get_scale_x()))
		var origin := _position(_weapon)
		_move(origin + offset * _reach(t), t)
		if t < IMPACT:
			_shift(flash, _blade_point(EDGE) - _position(flash))
		if straight:
			_shift(_ray, _last_center - origin)
		else:
			_wake.sample(t, _blade_point(TIP))
	else:
		_last_center = _position(_weapon)


static func _reach(t: float) -> float:
	# Match GlaiveThrow.flight. Accelerate into the mark. The authored
	# edge sinks in as the shaft recoils, then continues past the flash.
	if t < IMPACT:
		var u := inverse_lerp(RELEASE, IMPACT, t)
		return u * (.24 + .76 * u * u)
	var through := 1 + .135 * smoothstep(DRIVE, PASS, t)
	return through * (1 - smoothstep(PASS, CATCH, t))


func _shorten_release(t: float, distance: float) -> void:
	# For a close target the extended tip can already reach the enemy
	# before release. Foreshorten the projection around the grip, restoring
	# the length as the edge clears the wrist and travels through the mark.
	var close := 1 - smoothstep(1180, 1860, distance)
	var u := clampf(inverse_lerp(RELEASE, IMPACT, t), 0, 1)
	var depth := smoothstep(.18, RELEASE, t) * (1 - u * u * (2 - u))
	if close * depth <= 0:
		return
	var width := 1 - .45 * close * depth
	var grip: float = _weapon.get_world_x()
	for bone in _prop:
		_project(bone, grip, width)
	_project(_ray, grip, width)


static func _project(bone: Object, grip: float, width: float) -> void:
	bone.set_world_x(lerpf(grip, bone.get_world_x(), width))
	bone.set_a(bone.get_a() * width)
	bone.set_b(bone.get_b() * width)


func _level_rising_cut(t: float, facing: float) -> void:
	# Lowering the whole arc to a small enemy would bury the brush. Pivot
	# about the cutting edge so the point of contact stays on the marker.
	var low := _position(_cut).y - (Ground.FLOOR_Y - 565.0)
	if low <= 0:
		return
	var pivot: Vector2 = _blade.local_to_world(EDGE)
	var strength := smoothstep(.43, IMPACT, t) * (1 - smoothstep(DRIVE, .681, t))
	var degrees := facing * minf(low / 17.0, 26.0) * strength
	for bone in _prop:
		var relative := _position(bone) - pivot
		_shift(bone, relative.rotated(deg_to_rad(degrees)) - relative)
		bone.rotate_world(degrees)


func _set_foreground(raised: bool) -> void:
	# Combat draws enemies after allies. The moving steel and its light
	# need the next canvas depth only while crossing the enemy silhouette.
	if _raised != raised:
		get_parent().z_index += 1 if raised else -1
		_raised = raised


func _blade_point(point: Vector2) -> Vector2:
	if _back.get_attachment() != null:
		point.y = -point.y
	return _blade.local_to_world(point)


func _move(center: Vector2, t := 0.0) -> void:
	var offset := center - _position(_weapon)
	# Leave room for both ends to spin, including during an interrupted
	# return. Ease into the limit without flattening the impact itself.
	var bottom := _blade_point(TIP).y
	for tuft in [Ground.BRUSH_CENTER, Ground.BRUSH_EDGE, BROOM_CORNER]:
		bottom = maxf(bottom, _weapon.local_to_world(tuft).y)
	var contact := smoothstep(.47, IMPACT, t) * (1 - smoothstep(DRIVE, .65, t))
	var clearance := lerpf(125, 22, contact)
	var excess := maxf(0, bottom + offset.y - Ground.FLOOR_Y + clearance)
	offset.y -= excess * excess / (excess + .5 * clearance)
	for bone in _prop:
		_shift(bone, offset)
	_last_center = _position(_weapon)
