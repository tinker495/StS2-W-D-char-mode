extends Node

# Match the edge-on exposure in weapon_flip_tracks. The two drawings meet
# here without flattening the mesh to a line.
const EDGE_WIDTH := .105

# The painted hand and the shaft have different local X axes at rest.
const REST_ANGLE := 83.78
const SLEEVE_CLEAR := .365

var _blade: Object
var _back: Object
var _front: Object
var _turning := false
var _from_width := 1.0
var _order: Object
var _order_time: float
var _right: String
var _left: String
var _palm: String
var _wrapped: bool
var _lip: bool
var _released := false


func _ready() -> void:
	var visuals := get_parent()
	if not visuals.has_signal(&"before_world_transforms_change"):
		return
	var skeleton: Object = visuals.get_skeleton()
	_blade = skeleton.find_bone("blade_roll")
	_back = skeleton.find_slot("weapon_head")
	_front = skeleton.find_slot("weapon_head_front")
	visuals.connect(&"animation_started", _on_start)
	visuals.connect(&"before_world_transforms_change", _on_mix)
	visuals.connect(&"world_transforms_changed", _on_grip)


func _on_start(visuals: Object, _state: Object, entry: Object) -> void:
	if entry == null or entry.get_track_index() != 0:
		return
	# Spine resets discrete attachments at the start of a mix. Save the
	# previous projection here, including a partially interrupted roll.
	var reversed := _back.get_attachment() != null
	var previous: Object = entry.get_mixing_from()
	_turning = previous != null and (reversed or _front.get_attachment() != null)
	_from_width = _blade.get_scale_y() * (-1.0 if reversed else 1.0)
	_save_grip(visuals.get_skeleton(), previous)


func _on_mix(visuals: Object) -> void:
	if not _turning:
		return
	var entry: Object = visuals.get_animation_state().get_current(0)
	if entry == null or entry.get_mix_time() >= entry.get_mix_duration():
		_turning = false
		return
	# All incoming actions begin on the front face. The shaft, grip and
	# ribbon roots keep following the native mixed pose.
	var phase: float = entry.get_mix_time() / entry.get_mix_duration()
	var width := lerpf(_from_width, 1.0, smoothstep(0, 1, phase))
	var skeleton: Object = visuals.get_skeleton()
	skeleton.set_attachment("weapon", "shaft")
	if width < 0:
		skeleton.set_attachment("weapon_head", "flip")
	else:
		skeleton.set_attachment("weapon_head_front", "front")
	_blade.set_scale_y(maxf(EDGE_WIDTH, absf(width)))


func _clear_grip() -> void:
	_order = null
	_right = ""
	_left = ""
	_released = false


static func _drawing(skeleton: Object, slot: String) -> String:
	var attachment: Object = skeleton.find_slot(slot).get_attachment()
	return attachment.get_attachment_name() if attachment != null else ""


func _save_grip(skeleton: Object, previous: Object) -> void:
	if previous == null:
		_clear_grip()
		return
	# A second interruption can occur after the sleeve has cleared the
	# bristles but before the palm has turned back. Sample the visible
	# hands even when the previous clip has no grip keys of its own.
	var right := _drawing(skeleton, "hand_r")
	var left := _drawing(skeleton, "hand_l")
	var clip: Object = previous.get_animation()
	_released = clip != null and clip.get_name() == "attack" and right in ["curl", "open", "reach"]
	_right = right if _released or right in ["side", "roll", "hang", "turn", "thrust", "block"] else ""
	_left = left if left in ["cup", "catch", "grip", "loosen", "gather", "casting"] else ""
	_lip = skeleton.find_slot("cuff_lip_r").get_attachment() != null
	_wrapped = skeleton.find_slot("wrap_l").get_attachment() != null
	if _right.is_empty():
		_order = null
		return
	# Keep the order that was actually on screen across a chained cut.
	if _order != null:
		return
	if clip == null or clip.get_name() not in ["attack", "guard"]:
		return
	_palm = "cup" if clip.get_name() == "guard" else "catch"
	_order_time = previous.get_animation_time()
	for timeline in clip.get_timelines():
		if timeline.get_type() == "DrawOrderTimeline":
			_order = timeline
			break


func _on_grip(visuals: Object) -> void:
	if _right.is_empty() and _left.is_empty():
		return
	var entry: Object = visuals.get_animation_state().get_current(0)
	if entry == null or entry.get_mix_time() >= entry.get_mix_duration():
		_clear_grip()
		return
	var phase: float = entry.get_mix_time() / entry.get_mix_duration()
	var skeleton: Object = visuals.get_skeleton()
	# An interrupted throw can still be passing behind the face near
	# the end of the mix. Keep that depth until the shaft reaches the hand.
	if phase >= SLEEVE_CLEAR and not _released:
		_order = null
	elif _order != null:
		# Replay only the outgoing slot order. The incoming track must
		# keep control of bone transforms, effects and event dispatch.
		_order.apply(skeleton, _order_time, _order_time, [], 1.0, 0, 0)
	if not _left.is_empty():
		_release_left(skeleton, phase)
	if _right.is_empty() or _released:
		return
	var right := _right if phase < .05 else _mixed_hand(skeleton)
	if right != "hand_r":
		skeleton.set_attachment("hand_r", right)
		if _lip and phase < SLEEVE_CLEAR:
			skeleton.set_attachment("cuff_lip_r", "lip")


func _release_left(skeleton: Object, phase: float) -> void:
	# The free hand passes back through the same silhouettes as the
	# authored release. Let the next action take over before its catch.
	var left := _left
	if left in ["casting", "gather", "loosen"]:
		if phase >= .55:
			return
		if phase >= .33:
			left = "loosen"
		elif left == "casting" and phase >= .15:
			left = "gather"
	else:
		if phase >= .34:
			return
		if left == "grip" and phase >= .04:
			left = _palm
	skeleton.set_attachment("hand_l", left)
	if left != "grip":
		skeleton.set_attachment("cuff_lip_l", "lip")
	if _wrapped and phase < .04:
		skeleton.set_attachment("wrap_l", left)


func _mixed_hand(skeleton: Object) -> String:
	# A mirrored skeleton reverses the measured rotation. The dorsal
	# meshes need enough knuckle rotation to keep the thumb on the wood.
	var shaft: float = skeleton.find_bone("shaft_axis").get_world_rotation_x()
	var wrist: float = skeleton.find_bone("hand_r").get_world_rotation_x()
	var roll := wrapf((shaft - wrist) * signf(skeleton.get_scale_x()) - REST_ANGLE, -20, 340)
	var knuckles: float = roll + skeleton.find_bone("fingers_r").get_rotation()
	if roll > 266:
		return "thrust"
	if roll > 213 and knuckles > 197:
		return "turn" if _palm == "catch" else "block"
	if roll > 147 and knuckles > 207:
		return "hang"
	if roll > 90:
		return "roll"
	if roll > 38:
		return "side"
	return "hand_r"
