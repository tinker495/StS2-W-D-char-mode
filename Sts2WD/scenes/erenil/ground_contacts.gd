extends Node2D

@onready var ambient: ColorRect = $Ambient
@onready var rear: ColorRect = $SoleR
@onready var lead: ColorRect = $SoleL

var _foot_r: Object
var _foot_l: Object
var _hips: Object
var _knee: Object
var _collapsing := false


func _ready() -> void:
	var visuals := get_parent()
	if not visuals.has_signal(&"world_transforms_changed"):
		hide()
		return
	# SpineMesh2D slots also draw behind their sprite. Move only the
	# floor layers ahead of the slots, retaining the room's own Z order.
	visuals.ready.connect(_place_under_meshes, CONNECT_ONE_SHOT)
	var skeleton: Object = visuals.get_skeleton()
	_foot_r = skeleton.find_bone("foot_r")
	_foot_l = skeleton.find_bone("foot_l")
	_hips = skeleton.find_bone("hips")
	_knee = skeleton.find_bone("shin_l")
	visuals.connect(&"animation_started", _on_start)
	visuals.connect(&"world_transforms_changed", _on_pose)
	_on_pose(visuals)


func _place_under_meshes() -> void:
	var visuals := get_parent()
	visuals.move_child(self, 0)
	var veil := visuals.get_node_or_null("Veil")
	if veil != null:
		visuals.move_child(veil, 1)


func _on_start(_sprite: Object, _state: Object, entry: Object) -> void:
	if entry != null and entry.get_track_index() == 0 and entry.get_animation() != null:
		_collapsing = entry.get_animation().get_name() == "die"


func _on_pose(_visuals: Object) -> void:
	# Follow the actual rolling boots until the knees take the weight. Spine
	# local points are Y up and the returned positions already include FlipX.
	var fall := 913.0 - absf(_hips.get_world_y()) if _collapsing else 0.0
	var rolled := smoothstep(87.0, 350.0, fall)
	var folded := smoothstep(178.0, 407.0, fall)
	var right: Vector2 = _foot_r.local_to_world(Vector2(9, -95))
	var left: Vector2 = _foot_l.local_to_world(Vector2(50, -80))
	var heel: Vector2 = _hips.local_to_world(Vector2(-252, -354))
	var knee: Vector2 = _hips.local_to_world(Vector2(168, -385))
	var shin: Vector2 = _knee.local_to_world(Vector2.ZERO)
	# Fade and soften the forward contact during the airborne part of the step.
	var lift := smoothstep(3.0, 64.0, -left.y - 83.0) if not _collapsing else 0.0
	var rear_x := lerpf(right.x, heel.x, folded)
	var lead_x := lerpf(lerpf(left.x, shin.x, rolled), knee.x, folded)
	_place(ambient, (rear_x + lead_x) * .5, -78, 710 + 210 * rolled, 105, .59)
	_place(rear, rear_x, -65 - 18 * folded, 198 + 144 * rolled, 44, .97)
	_place(lead, lead_x, -82 + 16 * folded, 292 + 146 * rolled + 27 * lift, 49 + 24 * lift, .93 - .73 * lift)


static func _place(spot: ColorRect, x: float, y: float, width: float, height: float, opacity: float) -> void:
	spot.size = Vector2(width, height)
	spot.position = Vector2(x, y) - spot.size * .5
	spot.self_modulate.a = opacity
