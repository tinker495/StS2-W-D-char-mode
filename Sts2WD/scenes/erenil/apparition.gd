extends "res://Sts2WD/scenes/erenil/ritual_strokes.gd"

# A spell starts on the clip that calls it and then belongs to the arena.
# The next gesture takes over the body without pulling the spell back.
const FADE := .12

# One painted page. Every effect bends a cut-out of it instead of drawing its own outline.
const PAGE := preload("res://Sts2WD/animations/erenil/combat/erenil_spells.png")
const PARTS := {
	"wave": Rect2(3, 3, 1230, 606),
	"splash": Rect2(1239, 471, 600, 362),
	"surge": Rect2(3, 1236, 1340, 101),
	"fang0": Rect2(1842, 932, 162, 374),
	"fang1": Rect2(1349, 839, 228, 491),
	"fang2": Rect2(1842, 1312, 140, 338),
	"fang3": Rect2(1583, 839, 253, 548),
	"fang4": Rect2(1885, 3, 156, 326),
	"fang5": Rect2(1845, 471, 171, 455),
	"wing": Rect2(3, 615, 470, 610),
	"lance": Rect2(3, 1597, 800, 125),
	"stroke": Rect2(3, 1471, 1300, 120),
	"pool": Rect2(3, 1343, 1200, 122),
	"corona": Rect2(479, 615, 640, 615),
	"moon": Rect2(1309, 1393, 300, 300),
	"eye": Rect2(1239, 3, 640, 462),
	"drop0": Rect2(2022, 335, 21, 44),
	"drop1": Rect2(1988, 1312, 42, 44),
	"drop2": Rect2(2010, 932, 31, 44),
	"drop3": Rect2(2010, 982, 28, 44),
}
# The paintings show their near edge, so they stand a little in front of his soles.
const GROUND := -46.0

@onready var _veil: Node2D = $"../Veil"

var _acts: Array[Dictionary] = []


func _ready() -> void:
	hide()
	_veil.draw.connect(_behind)


func busy() -> bool:
	return not _acts.is_empty()


# `hit` is the contact of the clip and `last` the clip time at which nothing is left to draw.
# `named` asks for the shape that belongs to one card instead of the one its tone shares.
func call_up(clip: String, named: bool, hit: float, last: float, start := 0.0) -> void:
	_acts.append({"clip": clip, "named": named, "start": start, "hit": hit, "last": last, "t": 0.0, "rate": 1.0, "live": true, "quit": INF})


# A hit during the windup dissolves the spell. After contact it runs its course.
func let_go() -> void:
	for act in _acts:
		if act.live:
			act.live = false
			if act.t < act.hit - .05:
				act.quit = act.t


func follow(time: float, rate: float, elapsed: float, facing: Vector2) -> void:
	if _acts.is_empty():
		hide()
		return
	for act in _acts:
		if act.live:
			act.t = time
			act.rate = maxf(1.0, rate)
		else:
			act.t += elapsed * act.rate
	_acts = _acts.filter(func(act: Dictionary) -> bool: return act.t < minf(act.last, act.quit + FADE))
	visible = busy()
	scale = facing
	queue_redraw()


func _presence(act: Dictionary) -> float:
	return 1.0 - smoothstep(act.quit, act.quit + FADE, act.t)


func _behind() -> void:
	surface = _veil
	for act in _acts:
		_paint_back(act, _presence(act))


func _draw() -> void:
	surface = self
	for act in _acts:
		_paint_front(act, _presence(act))


func _paint_back(_act: Dictionary, _amount: float) -> void:
	pass


func _paint_front(_act: Dictionary, _amount: float) -> void:
	pass


# Lay a painting over a soft grid. `shape` receives a point of the painting, x from its left
# and y up from its foot, and returns the place in the arena. Whatever sinks below `ground`
# is cut there, so a shape can climb out of the floor without being squashed.
# `lying` runs the cut along a painting that stands on its end.
func lay(part: String, across: int, along: int, shape: Callable, tint: Color, ground := INF, lying := false) -> void:
	if tint.a < .004:
		return
	var area: Rect2 = PARTS[part]
	var sheet := PAGE.get_size()
	var vertices := PackedVector2Array()
	var places := PackedVector2Array()
	for i in across + 1:
		var last := Vector2.ZERO
		var place := Vector2.ZERO
		var sunk := false
		for j in along + 1:
			if not sunk:
				var at := Vector2(i / float(across), 1.0 - j / float(along))
				if lying:
					at = Vector2(at.y, at.x)
				var p: Vector2 = shape.call(at)
				var spot := (area.position + Vector2(at.x, 1.0 - at.y) * area.size) / sheet
				if p.y > ground:
					sunk = true
					if j > 0:
						var cut := (ground - last.y) / (p.y - last.y)
						p = last.lerp(p, cut)
						spot = place.lerp(spot, cut)
					else:
						p.y = ground
				last = p
				place = spot
			vertices.append(last)
			places.append(place)
	var colors := PackedColorArray()
	colors.resize(vertices.size())
	colors.fill(tint)
	RenderingServer.canvas_item_add_triangle_array(surface.get_canvas_item(), strip_indices(across + 1, along + 1),
			vertices, colors, places, PackedInt32Array(), PackedFloat32Array(), PAGE.get_rid())


func stamp(part: String, center: Vector2, high: float, angle: float, tint: Color) -> void:
	if tint.a < .004 or high < 1.0:
		return
	var area: Rect2 = PARTS[part]
	var size := area.size * high / area.size.y
	surface.draw_set_transform(center, angle)
	surface.draw_texture_rect_region(PAGE, Rect2(-size * .5, size), area, tint)
	surface.draw_set_transform(Vector2.ZERO)


# Repeatable scatter. Every client and every replay draws the same shapes.
static func grain(i: int, salt: float) -> float:
	return fposmod(sin(i * 12.9898 + salt * 78.233) * 43758.5453, 1.0)
