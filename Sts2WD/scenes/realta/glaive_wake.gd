extends RefCounted

# The two edges of cut_light run in opposite directions around the hull.
# Spine supplies offsets from the rest strip in its bone's local space.
const WIDTH := 590.0
const HALF_HEIGHT := 77.0
const LIFETIME := .086

var _slot: Object
var _bone: Object
var _times: Array[float] = []
var _points: Array[Vector2] = []


func _init(slot: Object) -> void:
	_slot = slot
	_bone = slot.get_bone()


func clear() -> void:
	_times.clear()
	_points.clear()


func sample(t: float, tip: Vector2) -> void:
	# Sampling animation time keeps the envelope identical at fast speed.
	if not _times.is_empty() and t < _times[-1]:
		clear()
	var end: Vector2 = _bone.world_to_local(tip)
	if _times.is_empty() or t > _times[-1]:
		_times.append(t)
		_points.append(end)
	var start := maxf(_times[0], t - LIFETIME)
	while _times.size() >= 2 and _times[1] <= start:
		_times.pop_front()
		_points.pop_front()
	if _slot.get_attachment() == null:
		return
	var a := _at(start)
	var span := a.distance_to(end)
	if span < 12.0:
		_slot.set_color(Color.TRANSPARENT)
		return
	# Reconstruct the swept arc from the actual tip, including the spin
	# back to the player. Keep both edges apart when the point reverses.
	var normal := (a - end).normalized().orthogonal()
	var bend := (_at((start + t) * .5) - a).dot(normal)
	bend = clampf(bend, -.33 * span, .33 * span)
	var width := minf(82, .14 * span)
	var vertices: Array = _slot.get_deform()
	var count := vertices.size() >> 2
	if count < 2:
		return
	for i in range(count):
		var u := float(i) / (count - 1)
		var p := a.lerp(end, u) + normal * (4 * u * (1 - u) * bend)
		var outer := 2 * i
		var inner := vertices.size() - 2 - outer
		var side := normal * width
		vertices[outer] = p.x + side.x - WIDTH * (u - 1)
		vertices[outer + 1] = p.y + side.y - HALF_HEIGHT
		vertices[inner] = p.x - side.x - WIDTH * (u - 1)
		vertices[inner + 1] = p.y - side.y + HALF_HEIGHT
	_slot.set_deform(vertices)


func _at(time: float) -> Vector2:
	for i in range(1, _times.size()):
		if time <= _times[i]:
			var u := inverse_lerp(_times[i - 1], _times[i], time)
			return _points[i - 1].lerp(_points[i], u)
	return _points[-1]
