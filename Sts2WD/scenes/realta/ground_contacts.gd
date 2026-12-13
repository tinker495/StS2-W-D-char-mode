extends Node2D

# Contact points in Spine bone space. Each pair trades support as the
# painted surface turns over or a different joint takes the weight.
const SOLE_R := Vector2(163.55, -16.19)
const SOLE_L := Vector2(142.96, -60.72)
const HEEL_R := Vector2(5, 40)
const KNEE_R := Vector2(-9, 41)
const PALM_L := Vector2(95, -48)
const PALM_R := Vector2(103, -30)
const BRUSH_CENTER := Vector2(-749, -24)
const BRUSH_EDGE := Vector2(-694, -133)
const BRUSH_TIE := Vector2(-458, -18)
const BRIM := Vector2(89.63, -151.08)
const FLOOR_Y := -146.0

@onready var body: ColorRect = $Body
@onready var rear: ColorRect = $SoleR
@onready var lead: ColorRect = $SoleL
@onready var support: ColorRect = $Palm
@onready var broom: ColorRect = $Broom
@onready var cap: ColorRect = $Hat

var _foot_r: Object
var _foot_l: Object
var _shin_r: Object
var _hand_r: Object
var _hand_l: Object
var _head: Object
var _weapon: Object
var _hat: Object


func _ready() -> void:
	var visuals := get_parent()
	if not visuals.has_signal(&"world_transforms_changed"):
		hide()
		return
	var skeleton: Object = visuals.get_skeleton()
	_foot_r = skeleton.find_bone("foot_r")
	_foot_l = skeleton.find_bone("foot_l")
	_shin_r = skeleton.find_bone("shin_r")
	_hand_r = skeleton.find_bone("hand_r")
	_hand_l = skeleton.find_bone("hand_l")
	_head = skeleton.find_bone("head")
	_weapon = skeleton.find_bone("weapon")
	_hat = skeleton.find_bone("hat")
	# The mixed pose already accounts for interruptions and reflected skeletons.
	visuals.connect(&"world_transforms_changed", _on_pose)
	_on_pose(visuals)


func _on_pose(_visuals: Object) -> void:
	var right: Vector2 = _foot_r.local_to_world(SOLE_R)
	var left: Vector2 = _foot_l.local_to_world(SOLE_L)
	var heel: Vector2 = _foot_r.local_to_world(HEEL_R)
	var knee: Vector2 = _shin_r.local_to_world(KNEE_R)
	var far_palm: Vector2 = _hand_l.local_to_world(PALM_L)
	var near_palm: Vector2 = _hand_r.local_to_world(PALM_R)
	var brush: Vector2 = _weapon.local_to_world(BRUSH_CENTER)
	var edge: Vector2 = _weapon.local_to_world(BRUSH_EDGE)
	var tie: Vector2 = _weapon.local_to_world(BRUSH_TIE)
	var brim: Vector2 = _hat.local_to_world(BRIM)
	# On the way down the knee replaces the forward boot and the near palm
	# takes over from the far one. Follow those contacts through a mixed pose.
	right = right.lerp(heel, smoothstep(-214, -157, heel.y))
	left = left.lerp(knee, smoothstep(-283, -158, knee.y))
	var palm := far_palm.lerp(near_palm, smoothstep(-247, -151, near_palm.y))
	# Only the bottom tufts carry weight on their side. Project the contact
	# toward the binding, so the shadow follows the sweep in either facing.
	var on_edge := smoothstep(-18.0, 52.0, edge.y - brush.y)
	var brush_y := maxf(brush.y, edge.y)
	var brush_x := lerpf(brush.x, lerpf(edge.x, tie.x, .30), on_edge)
	var brush_width := lerpf(460, 265, on_edge)
	var fallen := smoothstep(-602.0, -325.0, _head.get_world_y())
	var far_end := lerpf(left.x, _head.get_world_x(), fallen)
	var span := absf(far_end - right.x)
	_place(body, (right.x + far_end) * .5, FLOOR_Y - 13, 540 + span, 128, .70)
	_place(rear, right.x, clampf(right.y + 9, -186, FLOOR_Y), 250, 62, smoothstep(-241, -177, right.y))
	_place(lead, left.x, clampf(left.y + 9, -195, FLOOR_Y), 300, 64, smoothstep(-265, -199, left.y))
	_place(support, palm.x, clampf(palm.y + 7, -174, FLOOR_Y), 305, 60, smoothstep(-260, -160, palm.y))
	_place(broom, brush_x, clampf(brush_y, -176, FLOOR_Y), brush_width, 75, .86 * smoothstep(-322, -165, brush_y))
	_place(cap, brim.x, FLOOR_Y, 478, 74, .78 * smoothstep(-350, -155, brim.y))


static func _place(spot: ColorRect, x: float, y: float, width: float, height: float, opacity: float) -> void:
	spot.visible = opacity > 0
	if spot.visible:
		spot.size = Vector2(width, height)
		spot.position = Vector2(x, y) - spot.size * .5
		spot.self_modulate.a = opacity
