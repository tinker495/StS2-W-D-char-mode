extends RefCounted

# Distances and positions are in Spine's untrimmed, Y-up coordinate system.
enum Form { SILVER, GOLD, LIGHT }

const SILVER_TIP := Vector2(-140, -225)
const GOLD_TIP := Vector2(-144, -179)
const GUARD := Vector2(-60, -63)
const LIGHT_TIP := Vector2(-463, -597)
const SILVER_GLINT := Color("#f4f7ff")
const GOLD_GLINT := Color("#ffe08c")
const DAWN_GLINT := Color("#fff1bb")
const GRIP_CHANGE := .15
const GOLD := .45

# Spine mixes stepped rotations but switches region attachments immediately.
# Match the displayed silver view even during a short or interrupted blend.
const HOLD := {"clench_r": 69.0, "pledge_r": 55.0}

var _clip: Object
var _watch: Object
var _dawn: Object
var _palm: Object
var _weapon: Object
var _face: Object
var _edge_slot: Object
var _rite: Object
var _grip: Object
var _axis: Object
var _reflection: Object
var _edge: Object
var _length := 0.0
var _turn := 0.0
var _tip := SILVER_TIP
var _time := 0.0
var _upper: Object
var _forearm: Object
var _wrist: Object
var _carry: Object
var _hips: Object
var _chest: Object
var _phase := 0.0
var _target := 0.0
var _rate := 1.0
var _bound := false
var _waiting := false
var raising := false


func bind(sprite: Node) -> void:
	var pose: Object = sprite.get_skeleton()
	_clip = sprite.get_skeleton_data_res().find_animation("solar_wedge")
	_watch = sprite.get_skeleton_data_res().find_animation("watch_loop")
	_dawn = sprite.get_skeleton_data_res().find_animation("dawn_loop")
	_palm = pose.find_slot("hand_r")
	_weapon = pose.find_slot("weapon")
	_face = pose.find_bone("turn_face")
	_edge_slot = pose.find_slot("edge")
	_rite = pose.find_bone("offering")
	_grip = pose.find_bone("grip")
	_axis = pose.find_bone("sun_axis")
	_reflection = pose.find_bone("reflection")
	_edge = pose.find_bone("edge")
	_time = pose.get_time()
	_hips = pose.find_bone("hips")
	_chest = pose.find_bone("chest")
	_upper = pose.find_bone("upper_arm_r")
	_forearm = pose.find_bone("forearm_r")
	_wrist = pose.find_bone("hand_r")
	_carry = pose.find_bone("carry")


func select(present: bool, playing: bool, active: bool, timing: Callable) -> void:
	_waiting = playing and not active
	var goal := GOLD if present else 0.0
	if active:
		goal = _clip.get_duration()
	if not _bound:
		# Equip the right blade on the first frame and let the arrival glint settle.
		_phase = GRIP_CHANGE if present and not active else goal
		_bound = true
	if goal != _target and timing.is_valid():
		var speed: Vector2 = timing.call("exalt")
		_rate = speed.x
	_target = goal


func apply(sprite: Object, action: String) -> void:
	var pose: Object = sprite.get_skeleton()
	var palm: Object = _palm.get_attachment()
	var hand: String = palm.get_attachment_name() if palm != null else ""
	var tilt: float = HOLD.get(hand, 0.0)
	var body: Object = sprite.get_animation_state().get_current(0)
	# This clock survives a new Track 0 action, including a hit during the change.
	var now: float = pose.get_time()
	var elapsed := maxf(0.0, now - _time)
	_time = now
	if _phase > 0.0 or _target > 0.0 or _waiting:
		_apply_overlay(pose, body, hand, elapsed)
	# The visible metal may have changed on this frame, even during a rite.
	if _edge_slot.get_attachment() != null:
		var tint: Color = _edge_slot.get_color()
		var light := GOLD_GLINT.lerp(DAWN_GLINT, smoothstep(.22, 1.0, _length))
		_edge_slot.set_color(Color(light if gold() else SILVER_GLINT, tint.a))
	if gold():
		return
	if body != null and action in ["offer", "price"]:
		_silver_rite(action == "price", body.get_track_time())
	_face.set_rotation(-rad_to_deg(SILVER_TIP.angle()) - tilt)


func _apply_overlay(pose: Object, body: Object, hand: String, elapsed: float) -> void:
	var goal := _target
	if raising and body != null:
		var t: float = body.get_track_time()
		# Ease into the held pose during the power-card flight. Instant play
		# can resolve before the first raising pose is reached.
		if _waiting and t > .42:
			var advance: float = elapsed * body.get_time_scale()
			body.set_track_time(clampf(t - .82 * advance, .42, .60))
		elif goal > GOLD:
			goal = clampf(GOLD + maxf(0.0, t - .24), _phase, goal)
	_phase = move_toward(_phase, goal, elapsed * _rate)
	if body != null:
		_ready_pose(pose, body)
	# Preserve the posed silver view until the metal changes.
	var silver: Object = _weapon.get_attachment() if not gold() and HOLD.has(hand) else null
	_clip.apply(pose, _phase, _phase, false, [], 1.0, 0, 0)
	if silver != null:
		pose.set_attachment("weapon", silver.get_attachment_name())
	_length = _axis.get_scale_x()
	_offering_pose()
	if hand == "hand_r" and _length > .9 and body != null and body.get_mix_time() < body.get_mix_duration():
		_fold_elbow()
		_match_palm(pose)
	_turn = deg_to_rad(_grip.get_rotation())


# Keep the authored basket and fingers in the same view. The wrist carries
# both through contact and back into the next pose.
func _silver_rite(price: bool, t: float) -> void:
	var draw: float = _rite.get_x()
	if draw <= 0.0:
		return
	var press := smoothstep(.121, .162, t) if price else smoothstep(.244, .309, t)
	var release := smoothstep(.236, .301, t) if price else smoothstep(.410, .50, t)
	var angle := lerpf(3.55, .15, smoothstep(.38, 1.0, draw))
	var weight := press * (1.0 - release) * smoothstep(.0, .23, draw)
	_wrist.set_rotation(_wrist.get_rotation() + angle * weight)


# When another cue interrupts the swing, a straight crossfade can send
# the extended blade below the boots. Tuck the elbow while the grip
# passes the hip. Counter-rotate at the wrist to preserve the incoming arc.
func _fold_elbow() -> void:
	var point := _point()
	for bone in [_grip, _carry, _wrist, _forearm, _upper, _chest, _hips]:
		var origin := Vector2(bone.get_x(), bone.get_y())
		point = origin + point.rotated(deg_to_rad(bone.get_rotation()))
	if point.y >= 128.0:
		return
	var bend := 1.0 - smoothstep(0.0, 128.0, point.y)
	var arm: float = _hips.get_rotation() + _chest.get_rotation() + _upper.get_rotation()
	var back: float = (-39.0 - arm) * bend
	var lift: float = (96.0 - arm - _forearm.get_rotation()) * bend
	var roll: float = (-62.0 - _wrist.get_rotation()) * bend
	_upper.set_rotation(_upper.get_rotation() + back)
	_forearm.set_rotation(_forearm.get_rotation() + lift - back)
	_wrist.set_rotation(_wrist.get_rotation() + roll)
	_carry.set_rotation(_carry.get_rotation() - lift - roll)


# Spine switches attachments before the wrist has finished turning.
func _match_palm(pose: Object) -> void:
	var closed: bool = _carry.get_rotation() > 35.0
	pose.set_attachment("hand_r", "clench_r" if closed else "hand_r")
	pose.set_attachment("fingers_r", "knuckles_r" if closed else "fingers_r")


# The fingers guide the edge across the palm. Only the bevel differs:
# a straight blade rolls a few degrees farther than the curved silver one.
func _offering_pose() -> void:
	var draw: float = _rite.get_x()
	if draw <= 0.0:
		return
	var lit := smoothstep(.19, 1.0, _length)
	var bevel := lerpf(5.2, 9.7, lit)
	_grip.set_rotation(_grip.get_rotation() + draw * bevel * smoothstep(.125, .18, _phase))


# All three loops share the idle body's clock, including its random offset.
# A new action gets the complete track as soon as it starts.
func _ready_pose(pose: Object, body: Object) -> void:
	var animation: Object = body.get_animation()
	if animation == null or animation.get_name() != "idle_loop":
		return
	var t: float = body.get_animation_time()
	var weight := 1.0
	if body.get_mix_time() < body.get_mix_duration():
		weight = smoothstep(0.0, body.get_mix_duration(), body.get_mix_time())
	var lit := smoothstep(GOLD, .81, _phase)
	if lit < 1.0:
		_watch.apply(pose, t, t, true, [], weight * smoothstep(.02, .35, _phase), 2, 0)
	if lit > 0.0:
		_dawn.apply(pose, t, t, true, [], weight * lit, 2, 0)


func flash() -> float:
	return smoothstep(.507, .697, _phase) * (1.0 - smoothstep(.727, 1.034, _phase))


func form() -> Form:
	if _target > GOLD:
		return Form.LIGHT
	return Form.GOLD if _target == GOLD else Form.SILVER


func gold() -> bool:
	return _phase >= GRIP_CHANGE


static func frame(root: Object, hand: Object) -> Transform2D:
	var origin: Vector2 = root.world_to_local(hand.local_to_world(Vector2.ZERO))
	var x: Vector2 = root.world_to_local(hand.local_to_world(Vector2(256, 0)))
	var y: Vector2 = root.world_to_local(hand.local_to_world(Vector2(0, 256)))
	return Transform2D((x - origin) / 256.0, (y - origin) / 256.0, origin)


func _point() -> Vector2:
	if not gold():
		return SILVER_TIP
	if _length < .22:
		return GOLD_TIP
	return GUARD.lerp(LIGHT_TIP, _length)


func trail(wrist: Transform2D) -> Vector2:
	return wrist * _point().rotated(_turn)


func align() -> void:
	var point := _point()
	if point == _tip:
		return
	_tip = point
	_reflection.set_x(_tip.x + 12.0)
	_reflection.set_y(_tip.y + 31.0)
	_reflection.update_world_transform()
	_edge.update_world_transform()


func wrist() -> Vector2:
	return _grip.local_to_world(Vector2.ZERO)


func tip() -> Vector2:
	return _grip.local_to_world(_tip)
