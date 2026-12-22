extends Node2D
## The chin is supported by the knuckles. The nod pivots there while the shoulders
## breathe around the waist. The same skeleton carries the eyelids and both Act masks.

const Lighting = preload("res://Sts2WD/scenes/rest_site/seated_illustration.gd")
const CELL := 20
const EYES := Vector2(329, 242)
const DURATION := 9.6
const CHIN := Vector2(379, 318)
const WAIST := Vector2(266, 477)
const LOCKS := Vector2(297, 244)

@export var master: Texture2D
@export var blink_patch: Texture2D
@export var cast_shadow: Texture2D
@export var rim_highlight: Texture2D

var _pose := Skeleton2D.new()
var _chest: Bone2D
var _head: Bone2D
var _hair: Bone2D
var _painting: Polygon2D
var _lids: Polygon2D
var _rim: Polygon2D
var _time := 0.0
var _lit := true
var _lighting: Dictionary = Lighting.ACT_LIGHTING.overgrowth_loop


func _ready() -> void:
	_pose.name = "Pose"
	add_child(_pose)
	var seat := _joint(_pose, "Seat", Vector2.ZERO)
	_chest = _joint(seat, "Shoulder", WAIST)
	_head = _joint(seat, "Head", CHIN)
	_hair = _joint(_head, "Hair", LOCKS - CHIN)
	var points := PackedVector2Array()
	var faces: Array[PackedInt32Array] = []
	var weights := [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]
	var columns := master.get_width() / CELL + 1
	for y in range(0, master.get_height() + 1, CELL):
		for x in range(0, master.get_width() + 1, CELL):
			var i := points.size()
			points.append(Vector2(x, y))
			if x and y:
				faces.append(PackedInt32Array([i - columns - 1, i - columns, i, i - 1]))
			# Keep the planted forearms, knees, hips and soles in the seat frame.
			var fall := 1.0 - smoothstep(397.0, 478.0, y)
			var hair := (1.0 - smoothstep(130.0, 242.0, x)) * (1.0 - smoothstep(453.0, 572.0, y))
			var head := (1.0 - smoothstep(286.0, 341.0, y)) * (1.0 - hair)
			var shoulder := (1.0 - smoothstep(288.0, 392.0, x)) * fall * (1.0 - head - hair)
			weights[0].append(1.0 - head - hair - shoulder)
			weights[1].append(shoulder)
			weights[2].append(head)
			weights[3].append(hair)
	for layer in ["Painting", "Blink", "CastShadow", "RimHighlight"]:
		var skin := Polygon2D.new()
		skin.name = layer
		add_child(skin)
		skin.skeleton = skin.get_path_to(_pose)
		skin.texture_repeat = CanvasItem.TEXTURE_REPEAT_DISABLED
		skin.polygon = points
		skin.polygons = faces
		var uv := points.duplicate()
		match layer:
			"Painting":
				_painting = skin
				skin.texture = master
			"Blink":
				_lids = skin
				skin.texture = blink_patch
				for i in uv.size():
					uv[i] -= EYES
			"CastShadow":
				skin.texture = cast_shadow
				skin.self_modulate.a = Lighting.CAST_SHADOW_ALPHA
			"RimHighlight":
				_rim = skin
				skin.texture = rim_highlight
		skin.uv = uv
		for index in 4:
			var bone: Bone2D = [seat, _chest, _head, _hair][index]
			skin.add_bone(_pose.get_path_to(bone), weights[index])
	_time = randf() * DURATION
	_process(0.0)


# Each toe meets the floor at a different height. Paint under the seated
# mesh so the same contact stays put through a nod and a mirrored seat.
func _draw() -> void:
	_sole(Vector2(411, 831), Vector2(49, 13), .21)
	_sole(Vector2(477, 831), Vector2(58, 15), -.16)


func _sole(center: Vector2, radii: Vector2, tilt: float) -> void:
	var contour := PackedVector2Array()
	for i in 32:
		contour.append((Vector2.from_angle(TAU * i / 32.0) * radii).rotated(tilt))
	for i in range(7, 0, -1):
		var scale_factor := .36 + .12 * i
		var patch := PackedVector2Array()
		for point in contour:
			patch.append(center + point * scale_factor)
		draw_colored_polygon(patch, Color(.068, .023, .037, .024 * (8 - i)))


func _joint(parent: Node2D, key: String, offset: Vector2) -> Bone2D:
	var joint := Bone2D.new()
	joint.name = key
	joint.set_autocalculate_length_and_angle(false)
	joint.position = offset
	joint.rest = joint.transform
	parent.add_child(joint)
	return joint


func play_variant(clip: String) -> void:
	if Lighting.ACT_LIGHTING.has(clip):
		_lighting = Lighting.ACT_LIGHTING[clip]
		_apply_lighting()


func set_light_off(disabled: bool) -> void:
	_lit = not disabled
	_apply_lighting()


func _apply_lighting() -> void:
	var wave := Lighting.sample_fire_wave() if _lit else 0.0
	_painting.self_modulate = Lighting.resolve_base_tint(_lighting.tint, _lit, wave)
	_lids.self_modulate = _painting.self_modulate
	_rim.visible = _lit
	_rim.self_modulate = Lighting.resolve_rim_color(_lighting.rim, wave)


func _process(delta: float) -> void:
	_time = fposmod(_time + delta, DURATION)
	var phase := TAU * _time / DURATION
	var inhale := sin(2.0 * phase) + 0.15 * sin(4.0 * phase - 0.2)
	_chest.position = WAIST + Vector2(-0.85, -3.1) * inhale
	_chest.rotation = -0.006 * inhale
	_head.rotation = 0.011 * sin(2.0 * phase - 0.45) + 0.005 * sin(phase)
	_hair.rotation = 0.014 * sin(2.0 * phase - 1.0) + 0.007 * sin(3.0 * phase)
	_lids.visible = (_time >= 2.54 and _time < 2.69) or (_time >= 7.12 and _time < 7.31)
	_apply_lighting()
