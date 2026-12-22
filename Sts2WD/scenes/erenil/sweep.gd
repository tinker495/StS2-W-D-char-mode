extends Node2D

const Strokes := preload("res://Sts2WD/scenes/erenil/ritual_strokes.gd")

const BLOOD := Color("#af113b")
const ROSE := Color("#ff7b82")
const AMBER := Color("#ec8623")
const SUN := Color("#ffe08c")
const IVORY := Color("#fffbd6")

var _outer := PackedVector2Array()
var _inner := PackedVector2Array()
var _gold := false
var _lit := false
var _progress := 0.0


func expose(tip: PackedVector2Array, grip: PackedVector2Array, alpha: float, time: float,
		gold: bool, lit: bool) -> void:
	_outer = tip
	_inner = grip
	_gold = gold
	_lit = lit
	_progress = time
	modulate.a = alpha
	visible = tip.size() > 2 and alpha > 0.0
	if visible:
		queue_redraw()


func _draw() -> void:
	var base := AMBER if _gold else BLOOD
	var rim := SUN if _gold else ROSE
	var distance := 0.0
	var lengths := PackedFloat32Array([0.0])
	for i in range(1, _outer.size()):
		distance += _outer[i].distance_to(_outer[i - 1])
		lengths.append(distance)
	if distance <= .001:
		return
	_film(lengths, base, rim)
	if distance < 150.0:
		return
	# Broken flecks peel away from the stroke. Indices advance in authored
	# time, never per rendered frame or from gameplay randomness.
	for i in 6:
		var phase := fposmod(_progress * 4.8 + i * .382, 1.0)
		var index := clampi(roundi((1.0 - phase) * (_outer.size() - 1)), 1, _outer.size() - 1)
		var tangent := (_outer[index] - _outer[index - 1]).normalized()
		var normal := (_outer[index] - _inner[index]).normalized()
		var p := _outer[index] + normal * (18 + (23 + 8 * i) * phase)
		var weight := sin(phase * PI)
		var edge := tangent * (19.0 + i * 3.0) * weight
		# The blade and its path can line up during a turn. Keep the fleck
		# perpendicular to its own path even as its ends taper to a point.
		var split := tangent.orthogonal() * (3.0 + i * .6) * weight
		var color := Color(rim.lerp(IVORY, weight), .84 * weight)
		draw_primitive(PackedVector2Array([p + edge, p + split, p - edge, p - split]),
				PackedColorArray([color, color, color, color]), PackedVector2Array())


func _film(lengths: PackedFloat32Array, base: Color, rim: Color) -> void:
	# All stops share vertices. Overlapping translucent strokes leave stepped
	# seams on a bright background, especially on a steep return.
	var stops := PackedFloat32Array([-.055, -.014, .0, .013, .049, .08, .094, .116,
			.21, .38 if _lit else .49])
	var inks := PackedColorArray([
		Color(rim, 0), Color(rim, .54), Color(IVORY, .98), Color(rim, .87),
		Color(base, .51), Color(base, .41), Color(rim, .64), Color(base, .36),
		Color(base, .19), Color(base, 0)])
	var stride := stops.size()
	var vertices := PackedVector2Array()
	var colors := PackedColorArray()
	var last := _outer.size() - 1
	var steps := maxi(48, last * 3)
	var indices := Strokes.strip_indices(steps + 1, stride)
	for i in steps + 1:
		var t := float(i * last) / steps
		var k := mini(last - 1, floori(t))
		var f := t - k
		var tip := _outer[k].lerp(_outer[k + 1], f)
		var grip := _inner[k].lerp(_inner[k + 1], f)
		# Use arc length so a slow wrist turn cannot bunch up the point.
		var u := lerpf(lengths[k], lengths[k + 1], f) / lengths[last]
		var strength := smoothstep(0.0, .68, u)
		# Carry the entire colour wash up to the last seven percent.
		# Narrow all bands together so the core never outruns the fill.
		var point := clampf((1.0 - u) / .07, 0.0, 1.0)
		var spread := strength * point * (2.0 - point)
		var axis := (grip - tip).normalized()
		# A sub-pixel ribbon flickers on a diagonal. Leave a narrow feather
		# around the tip and fade the reflection into the main highlight.
		var feather := (1.0 - spread) * (3.4 if _lit else 3.0)
		var radial := (grip - tip) * spread
		tip += axis * (2.6 * (1.0 - spread))
		var sheen := smoothstep(.0, .42, spread)
		for j in stride:
			var offset := clampf(stops[j] * 20.0, -1.0, 1.0) * feather
			vertices.append(tip + radial * stops[j] + axis * offset)
			# Blend away the thin secondary highlight below a pixel.
			var ink := inks[j]
			if j == 6:
				ink = inks[5].lerp(ink, sheen)
			colors.append(Color(ink, ink.a * strength))
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), indices, vertices, colors)
