extends Node2D

const LIFE := .195
const DROP_LIFE := .32
const EDGE := Color("#50051b")
const BLOOD := Color("#bf0721")
const REFLEX := Color("#ffe1d4")

@onready var _stream: Line2D = $Stream

# NCardTrailVfx rotates and scales Sprites as it follows a Control. Keep the
# liquid in canvas coordinates so a spinning card cannot drag the tail around.
var _path: Array[Vector2] = []
var _times: Array[float] = []
var _drops: Array[Vector4] = []
var _time := 0.0
var _until_drop := 75.0
var _flow := 0.0


func _process(delta: float) -> void:
	# A shuffle card first receives its pile position on the next process frame.
	var first_frame := _time == 0.0
	_time += delta
	if first_frame:
		return
	while _times.size() > 1 and _times[1] <= _time - LIFE:
		_times.pop_front()
		_path.pop_front()
	if not _times.is_empty() and _times[-1] <= _time - LIFE:
		_times.clear()
		_path.clear()
	while not _drops.is_empty() and _drops[0].z < _time - DROP_LIFE:
		_drops.pop_front()
	var here := global_position
	if _path.is_empty() or _path[-1].distance_squared_to(here) > 1.0:
		if not _path.is_empty():
			_shed(_path[-1], here)
		_path.append(here)
		_times.append(_time)
	_trace()
	queue_redraw()


func _shed(start: Vector2, finish: Vector2) -> void:
	var span := start.distance_to(finish)
	# Vary the spacing by distance travelled, independent of frame rate and RNG.
	while _until_drop <= span:
		var origin := start.lerp(finish, _until_drop / span)
		_flow += 2.4
		var radius := 2.0 + 4.7 * pow(sin(_flow), 2)
		_drops.append(Vector4(origin.x, origin.y, _time, radius))
		_until_drop += 80.0 + 46.0 * cos(_flow * .71)
	_until_drop -= span


func _trace() -> void:
	if _path.size() < 2:
		_stream.clear_points()
		return
	var local := global_transform.affine_inverse()
	var line := PackedVector2Array()
	for i in _path.size() - 1:
		var a := _path[i]
		var b := _path[i + 1]
		var prev := _path[maxi(i - 1, 0)]
		var next := _path[mini(i + 2, _path.size() - 1)]
		# Keep the curve smooth as the card accelerates into the recipient.
		var pieces := clampi(ceili(a.distance_to(b) / 24.0), 1, 10)
		var start := 0.0
		if i == 0 and _times[0] < _time - LIFE:
			start = inverse_lerp(_times[0], _times[1], _time - LIFE)
		for j in pieces:
			var u := lerpf(start, 1.0, float(j) / pieces)
			var age := _time - lerpf(_times[i], _times[i + 1], u)
			var point := a.cubic_interpolate(b, prev, next, u)
			point.y += 320.0 * age * age
			line.append(local * point)
	line.append(local * _path[-1])
	_stream.points = line
	_stream.width = 25.0 * (1.0 - smoothstep(.0, LIFE, _time - _times[-1]))


func _draw() -> void:
	draw_set_transform_matrix(global_transform.affine_inverse())
	for drop in _drops:
		var age := _time - drop.z
		var seed_angle := drop.x * .28 + drop.y * .145
		var velocity := Vector2(152.0 * cos(seed_angle), 178.0 * sin(seed_angle))
		var p := Vector2(drop.x, drop.y) + age * velocity + Vector2.DOWN * 650.0 * age * age
		var r := drop.w * (1.0 - smoothstep(.085, DROP_LIFE, age))
		if r >= .6:
			_bead(p, r, (velocity + Vector2.DOWN * 1300.0 * age) * .026)
	if _path.size() > 1:
		var size := 11.0 * smoothstep(.2, .34, _time)
		size *= 1.0 - smoothstep(.0, LIFE, _time - _times[-1])
		if size > 1.0:
			_bead(_path[-1], size, Vector2.ZERO)


func _bead(p: Vector2, r: float, pull: Vector2) -> void:
	if pull.length_squared() > r * r:
		var across := pull.orthogonal().normalized() * r * .84
		draw_colored_polygon(PackedVector2Array([p + across, p - pull * 1.7, p - across]), EDGE)
	draw_circle(p, r, EDGE, true, -1.0, true)
	draw_circle(p - Vector2(.04, .11) * r, r * .80, BLOOD, true, -1.0, true)
	draw_circle(p - Vector2(.28, .46) * r, r * .22, REFLEX, true, -1.0, true)
