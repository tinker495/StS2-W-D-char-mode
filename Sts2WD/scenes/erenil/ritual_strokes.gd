extends Node2D

# Painter's primitives in untrimmed rig pixels. One drawing surface sits
# behind the Spine mesh and another in front of the fingers.
const OXBLOOD := Color("#610622")
const RUBY := Color("#940719")
const CARMINE := Color("#cc1136")
const SCARLET := Color("#fc4552")
const PEARL := Color("#ffe0bc")
const HONEY := Color("#ed9229")
const SUN := Color("#ffdc78")
const LIGHT := Color("#fffae2")

@export var bloom: GradientTexture2D

var surface: Node2D


# The liquid and the afterglow bend every frame, but strips with the same
# sample count share one grid. Cache indices only. Posed vertices stay local.
static var _strips: Dictionary[Vector2i, PackedInt32Array] = {}


static func strip_indices(rows: int, columns: int) -> PackedInt32Array:
	var size := Vector2i(rows, columns)
	if _strips.has(size):
		return _strips[size]
	var grid := PackedInt32Array()
	for i in range(1, rows):
		for j in range(1, columns):
			var v := i * columns + j
			grid.append_array(PackedInt32Array([
				v - columns - 1, v - columns, v - 1, v - columns, v, v - 1]))
	_strips[size] = grid
	return grid


func aura(center: Vector2, size: float, tint: Color, amount: float) -> void:
	if amount > .001 and size > .1:
		var radius := Vector2.ONE * size
		surface.draw_texture_rect(bloom, Rect2(center - radius, radius * 2.0), false, Color(tint, amount))


func shard(center: Vector2, direction: Vector2, width: float, tint: Color, amount: float) -> void:
	if amount < .001:
		return
	var side := direction.orthogonal().normalized() * width
	surface.draw_primitive(PackedVector2Array([center + side, center + direction, center - side, center - direction]),
			PackedColorArray([Color(tint, amount), Color(tint, 0), Color(tint, amount), Color(tint, 0)]),
			PackedVector2Array())


func flare(center: Vector2, reach: float, angle: float, tint: Color, amount: float) -> void:
	if amount < .001:
		return
	aura(center, reach, tint, .45 * amount)
	var main := Vector2.from_angle(angle) * reach
	shard(center, main, reach * .063, LIGHT, amount)
	shard(center, main.orthogonal() * .58, reach * .072, LIGHT, .94 * amount)
	surface.draw_circle(center, reach * .058, Color(LIGHT, amount), true, -1.0, true)


func drop(center: Vector2, size: float, amount: float) -> void:
	if size < 1.0 or amount < .001:
		return
	surface.draw_circle(center, size, Color(OXBLOOD, amount), true, -1.0, true)
	surface.draw_circle(center + Vector2(-.12, -.18) * size, size * .79, Color(CARMINE, amount), true, -1.0, true)
	surface.draw_circle(center + Vector2(-.31, -.39) * size, size * .26, Color(PEARL, amount), true, -1.0, true)


func ring(center: Vector2, radius: Vector2, angle: float, amount: float, tilt: float = 0.0) -> PackedVector2Array:
	var points := PackedVector2Array()
	var segments := maxi(8, ceili(absf(amount) * 12.0))
	for i in segments + 1:
		var p := Vector2.from_angle(angle + amount * i / segments) * radius
		points.append(center + p.rotated(tilt))
	return points


func stream(a: Vector2, b: Vector2, c: Vector2, d: Vector2) -> PackedVector2Array:
	var points := PackedVector2Array()
	for i in 25:
		points.append(a.bezier_interpolate(b, c, d, i / 24.0))
	return points


# A tapered, asymmetric band with a bright convex edge. Explicit triangles
# keep a reversing stroke continuous even when the two contours overlap.
func wash(path: PackedVector2Array, width: float, body: Color, edge: Color, amount: float) -> void:
	if width < .1 or amount < .001:
		return
	var vertices := PackedVector2Array()
	var colors := PackedColorArray()
	var indices := strip_indices(path.size(), 3)
	var last := path.size() - 1
	for i in path.size():
		var u := float(i) / last
		var taper := sqrt(maxf(sin(PI * u), 0.0))
		var axis := path[mini(last, i + 1)] - path[maxi(0, i - 1)]
		var radial := axis.normalized().orthogonal() * width * taper
		vertices.append(path[i] - radial * .71)
		vertices.append(path[i] + radial * .23)
		vertices.append(path[i] + radial * .36)
		colors.append(Color(body, amount * .03))
		colors.append(Color(body, amount * taper))
		colors.append(Color(edge, amount * taper))
	RenderingServer.canvas_item_add_triangle_array(surface.get_canvas_item(), indices, vertices, colors)


func filigree(center: Vector2, rx: float, ry: float, angle: float, sweep: float, width: float,
		tint: Color, amount: float, tilt: float = 0.0) -> void:
	if amount > .001:
		wash(ring(center, Vector2(rx, ry), angle, sweep, tilt), width, tint, LIGHT, amount)


# Fluid catches light in its core, with no hard outline. Let the two banks
# retreat at different rates as a narrow thread pulls free of the surface.
func rivulet(path: PackedVector2Array, width: float, core: Color, glint: Color,
		amount: float, phase := 0.0) -> void:
	if width < .1 or amount < .001 or path.size() < 2:
		return
	var vertices := PackedVector2Array()
	var colors := PackedColorArray()
	var indices := strip_indices(path.size(), 6)
	var last := path.size() - 1
	for i in path.size():
		var u := float(i) / last
		var taper := sqrt(maxf(sin(PI * u), 0.0))
		var axis := path[mini(last, i + 1)] - path[maxi(0, i - 1)]
		var normal := axis.normalized().orthogonal()
		var ripple := sin(phase + u * 11.0) * sin(u * 6.0 - phase)
		var r := width * taper * (.47 + .11 * ripple)
		var sheen := .4 + .26 * ripple
		for offset in [-r - 1.0, -.56 * r, -.12 * r, .24 * r, .56 * r, r + 1.0]:
			vertices.append(path[i] + normal * offset)
		var alpha := amount * taper
		colors.append_array(PackedColorArray([Color(core, 0), Color(core, alpha * .62),
				Color(core, alpha), Color(core.lerp(glint, sheen), alpha),
				Color(glint, alpha * .56), Color(glint, 0)]))
	RenderingServer.canvas_item_add_triangle_array(surface.get_canvas_item(), indices, vertices, colors)


# The mouth flares against the pool. The neck just above the bulb draws
# almost to a point before separation. Feather the outside over one pixel.
func _filament(path: PackedVector2Array, width: float, amount: float, pinch: float) -> void:
	if width < .3 or amount < .001:
		return
	var vertices := PackedVector2Array()
	var colors := PackedColorArray()
	var indices := strip_indices(path.size(), 6)
	var last := path.size() - 1
	for i in path.size():
		var u := float(i) / last
		var mouth := pow(1.0 - u, 4) * .96
		var foot := pow(u, 8) * .51
		var neck := .36 - .30 * pinch * smoothstep(.28, .73, u)
		var r := width * (neck + mouth + foot)
		var axis := path[mini(last, i + 1)] - path[maxi(0, i - 1)]
		var normal := axis.normalized().orthogonal()
		var gloss := sin(PI * u) * (1.0 - pinch) * .48
		for dx in [-r - .85, -r, -.31 * r, .18 * r, r, r + .85]:
			vertices.append(path[i] + normal * dx)
		var dark := Color(OXBLOOD, amount)
		var light := Color(RUBY.lerp(CARMINE, gloss), amount)
		colors.append_array(PackedColorArray([Color(OXBLOOD, 0), dark, Color(RUBY, amount),
				light, dark, Color(OXBLOOD, 0)]))
	RenderingServer.canvas_item_add_triangle_array(surface.get_canvas_item(), indices, vertices, colors)


func _pear(center: Vector2, size: float, tail: Vector2, stretch: float, amount: float) -> void:
	if size < .8 or amount < .001:
		return
	var arc := PackedVector2Array()
	var normal := tail.orthogonal()
	for i in 21:
		var p := Vector2.from_angle(TAU * i / 21.0)
		var belly := p.y + stretch * 1.18 * pow(maxf(0.0, p.y), 3)
		arc.append(center + (normal * p.x * (1.0 - .29 * p.y) + tail * belly) * size)
	surface.draw_colored_polygon(arc, Color(OXBLOOD, amount))
	surface.draw_polyline(arc, Color(OXBLOOD, amount), 1.1, true)
	surface.draw_circle(center + tail * size * .14, size * .74, Color(RUBY, amount), true, -1.0, true)
	surface.draw_circle(center + Vector2(-.34, -.45) * size, size * .16, Color(SCARLET, amount), true, -1.0, true)
