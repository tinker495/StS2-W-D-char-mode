extends "res://Sts2WD/scenes/erenil/apparition.gd"

# Blood answers his hand. Shadow answers the floor he stands on. It stretches from his
# feet, climbs out of the ground and sinks back into it. Keep it dry: gloss, drops or red
# turn it back into dark blood.
const INK := Color("#0c0716")
const FLOOR := -74.0
# Where each painted fang stands, measured across its own width.
const FEET := [.543, .529, .5, .455, .529, .436]

var _crown := Vector2.ZERO
var _palm := Vector2.ZERO
var _head: Object
var _hand: Object


func _ready() -> void:
	super()
	if not get_parent().has_signal(&"world_transforms_changed"):
		return
	var pose: Object = get_parent().get_skeleton()
	_head = pose.find_bone("head")
	_hand = pose.find_bone("hand_l")


# The cut keeps the path it was given even after another action takes the arm.
func trace(tips: PackedVector2Array, grips: PackedVector2Array) -> void:
	for act in _acts:
		if act.live:
			act.path = _even(tips, grips)


# The wrist slows down at the end of a swing. Spread the samples by distance
# so the teeth of the crescent do not bunch up there.
static func _even(tips: PackedVector2Array, grips: PackedVector2Array) -> Array:
	var length := PackedFloat32Array([0.0])
	for i in range(1, tips.size()):
		length.append(length[-1] + tips[i].distance_to(tips[i - 1]))
	var outer := PackedVector2Array()
	var inward := PackedVector2Array()
	var clock := PackedFloat32Array()
	var k := 1
	for i in 49:
		var want := length[-1] * i / 48.0
		while k < length.size() - 1 and length[k] < want:
			k += 1
		var f := clampf(inverse_lerp(length[k - 1], maxf(length[k], length[k - 1] + .001), want), 0.0, 1.0)
		var tip := tips[k - 1].lerp(tips[k], f)
		outer.append(tip)
		inward.append((grips[k - 1].lerp(grips[k], f) - tip).normalized())
		clock.append((k - 1 + f) / (tips.size() - 1))
	return [outer, inward, clock]


func follow(time: float, rate: float, elapsed: float, facing: Vector2) -> void:
	if busy():
		_crown = _head.local_to_world(Vector2(0, 83)) * facing
		_palm = _hand.local_to_world(Vector2(48, 30)) * facing
		for act in _acts:
			# A spell that has left keeps the place where the hand released it.
			if act.live and (not act.has("palm") or time <= act.hit):
				act.palm = _palm
			if act.live or not act.has("crown"):
				act.crown = _crown
	super(time, rate, elapsed, facing)


func _paint_back(act: Dictionary, amount: float) -> void:
	match act.clip:
		"flood":
			_ripple(act, amount, true)
		"focus":
			_insight(act, amount)
		"eclipse":
			_eclipse(act, amount)
		"guard":
			_curtain(act, amount)
		"cast":
			if act.named:
				_gather(act, amount, true)
			else:
				_strike(act, amount, true)
		"attack", "price":
			_echo(act, amount)


func _paint_front(act: Dictionary, amount: float) -> void:
	match act.clip:
		"flood":
			_ripple(act, amount, false)
		"cast":
			if act.named:
				_gather(act, amount, false)
			else:
				_strike(act, amount, false)
		"attack", "price":
			_cut(act, amount)


# Out with a snap at the top, then back down.
static func _stand(t: float, birth: float, rise: float, fall: float, gone: float) -> float:
	var up := clampf((t - birth) / rise, 0.0, 1.0)
	var over := 1.0 + 2.2 * pow(up - 1.0, 3) + 1.2 * pow(up - 1.0, 2)
	return maxf(0.0, over) * (1.0 - pow(smoothstep(fall, gone, t), 1.6))


# Light flares on the painted edges for a moment without touching the darkness.
static func _lit(glow: float, amount: float) -> Color:
	return Color(1.0 + .75 * glow, 1.0 + .7 * glow, 1.0 + .85 * glow, amount)


# His own shadow, drawn out along the floor.
func pool(from: float, to: float, depth: float, t: float, amount: float) -> void:
	if to - from < 8.0 or depth < 1.0:
		return
	lay("pool", 20, 2, func(at: Vector2) -> Vector2:
		return Vector2(lerpf(from, to, at.x), FLOOR + 10.0 - (at.y - .5) * depth * 2.6 + 5.0 * sin(t * 7.0 + at.x * 11.0)),
			Color(1, 1, 1, amount))


# `side` mirrors the fang. `fold` throws its point down the way it strikes.
func fang(kind: int, foot: Vector2, high: float, up: float, fold: float, side: float, t: float, tint: Color) -> void:
	if up < .01:
		return
	var part := "fang%d" % kind
	var area: Rect2 = PARTS[part]
	var tall := high * maxf(1.0, up)
	var wide := high * area.size.x / area.size.y * lerpf(.62, 1.0, minf(1.0, up))
	var hidden := (1.0 - minf(1.0, up)) * high * 1.04
	var root: float = FEET[kind]
	lay(part, 5, 12, func(at: Vector2) -> Vector2:
		var h := at.y
		var x := (at.x - root) * wide + fold * .62 * high * pow(h, 1.7) + 13.0 * h * sin(t * 9.0 - h * 5.0 + kind)
		return foot + Vector2(x * side, hidden - h * tall + fold * .42 * high * h * h), tint, foot.y)


# Fangs climb out one after another along his shadow. Each only rises and sinks.
# The wave is the order in which they do it.
func _ripple(act: Dictionary, amount: float, far: bool) -> void:
	var t: float = act.t
	if far:
		var front := lerpf(140.0, 2440.0, pow(smoothstep(.07, .62, t), .9))
		var tail := lerpf(-330.0, 2380.0, smoothstep(.5, .98, t))
		pool(tail, front, 52.0 * smoothstep(.05, .16, t), t, amount)
	for i in 15:
		if (i % 2 == 0) != far:
			continue
		var place := i / 14.0
		var birth := .2 + .36 * pow(place, .92)
		var swell := sin(PI * pow(clampf(place * .9 + .08, 0.0, 1.0), .72))
		var up := _stand(t, birth, .09, birth + .16, birth + .4)
		var high := (520.0 + 900.0 * swell) * (.74 + .34 * grain(i, 2.0))
		var foot := Vector2(300.0 + 1900.0 * place + 70.0 * (grain(i, 1.0) - .5), GROUND + (-34.0 if far else 8.0))
		var flash := 1.0 - smoothstep(birth + .03, birth + .18, t)
		var tint := _lit(.8 * flash, amount)
		if far:
			tint = Color(tint.r * .72, tint.g * .7, tint.b * .8, amount)
		fang([3, 0, 1, 5, 4, 3, 2, 1, 0, 5, 3, 4, 1, 2, 5][i], foot, high, up, smoothstep(birth + .1, birth + .4, t), 1.0, t, tint)


# The same fangs against one enemy. The shadow runs out to a single place and closes there.
func _strike(act: Dictionary, amount: float, far: bool) -> void:
	var t: float = act.t
	if far:
		var front := lerpf(140.0, 1980.0, pow(smoothstep(.06, .4, t), 1.4))
		var tail := lerpf(-300.0, 1880.0, smoothstep(.4, .84, t))
		pool(tail, front, 50.0 * smoothstep(.05, .16, t), t, amount)
	for i in 6:
		if (i % 2 == 0) != far:
			continue
		var out: float = [.0, -.16, .3, -.5, .62, -.86][i]
		var birth := .325 + .075 * absf(out)
		var up := _stand(t, birth, .08, birth + .19, birth + .42)
		var foot := Vector2(1420.0 + 520.0 * out, GROUND + (-34.0 if far else 8.0))
		var tint := _lit(.8 * (1.0 - smoothstep(birth + .03, birth + .18, t)), amount)
		if far:
			tint = Color(tint.r * .72, tint.g * .7, tint.b * .8, amount)
		# The outer ones bend toward the middle, like fingers.
		var side := -1.0 if out > .1 else 1.0
		fang([3, 5, 1, 0, 4, 2][i], foot, 1290.0 - 620.0 * absf(out), up, .5 * absf(out) + .3 * smoothstep(birth + .1, birth + .4, t), side, t, tint)


# The floor stands up as a wing between him and the blow. The open palm stays in front.
func _curtain(act: Dictionary, amount: float) -> void:
	var t: float = act.t
	var open := smoothstep(.0, .075, t) * (1.0 - smoothstep(.45, .66, t))
	pool(lerpf(120.0, -190.0, open), lerpf(150.0, 1130.0, open), 44.0 * open, t, amount)
	var up := minf(1.0, _stand(t, .01, .115, .4, .62))
	var spread := smoothstep(.03, .165, t) * (1.0 - smoothstep(.38, .56, t))
	var hit := smoothstep(.09, .15, t) * (1.0 - smoothstep(.17, .33, t))
	if up < .01:
		return
	lay("wing", 14, 14, func(at: Vector2) -> Vector2:
		# Feathers far from the root open last. A longer delay would press them into one edge.
		var wide := lerpf(.26, 1.0, smoothstep(.0, 1.0, spread * 1.2 - .2 * at.x))
		var x := 215.0 + at.x * 990.0 * wide - 60.0 * hit * at.y + 15.0 * at.x * sin(t * 9.0 - at.x * 5.0 + at.y * 4.0)
		return Vector2(x, GROUND - at.y * 1290.0 + (1.0 - up) * 1330.0), _lit(.55 * hit, amount), GROUND)


# One spike stands up out of the floor, tips level over his palm and leaves as a lance.
func _gather(act: Dictionary, amount: float, far: bool) -> void:
	var t: float = act.t
	var hit: float = act.hit
	if far:
		var open := smoothstep(.02, .13, t) * (1.0 - smoothstep(.46, .7, t))
		pool(lerpf(90.0, -190.0, open), lerpf(130.0, 1060.0, open), 38.0 * open, t, amount)
		return
	var grown := smoothstep(.04, .19, t)
	if grown < .01:
		return
	const LONG := 1300.0
	var gone := maxf(0.0, t - hit)
	var draw := smoothstep(.31, .4, t) * (1.0 - smoothstep(hit, hit + .02, t))
	var tipped := smoothstep(.16, .32, t)
	var palm: Vector2 = act.palm
	var level := palm + Vector2(500.0 - 120.0 * draw, -86.0)
	var middle := Vector2(palm.x + 330.0, GROUND + LONG * (.5 - grown)).lerp(level, smoothstep(.0, .85, tipped))
	var aim := Vector2.from_angle(lerpf(-PI * .5, .045, tipped))
	var butt := middle - aim * LONG * .5
	if gone > .0:
		_slit(butt, butt + aim * (LONG + 15500.0 * gone), gone, amount)
	butt += aim * 15500.0 * gone
	var normal := aim.orthogonal()
	var girth := 270.0 * lerpf(1.0, .72, minf(1.0, gone * 9.0))
	lay("lance", 4, 26, func(at: Vector2) -> Vector2:
		var writhe := 17.0 * (1.0 - at.x) * sin(t * 21.0 + at.x * 9.0)
		return butt + aim * at.x * LONG + normal * ((at.y - .5) * -girth + writhe),
			_lit(.7 * draw, amount * (1.0 - smoothstep(.08, .14, gone))), GROUND, true)


# The air stays cut for a moment behind the lance, then shuts.
func _slit(from: Vector2, to: Vector2, gone: float, amount: float) -> void:
	var shut := 1.0 - smoothstep(.07, .33, gone)
	to = from.lerp(to, minf(1.0, (2350.0 - from.x) / maxf(1.0, to.x - from.x)))
	lay("stroke", 20, 2, func(at: Vector2) -> Vector2:
		return from.lerp(to, at.x) + Vector2(0, (.8 - at.y) * 92.0 * shut), _lit(.6 * shut, amount * smoothstep(.0, .25, shut)))


# A torn crescent over the path of the blade. Its clean edge is the one that cuts.
func _crescent(path: Array, from: float, to: float, depth: float, out: float, glow: float, amount: float) -> void:
	if to - from < .02 or depth < 2.0:
		return
	# A stroke that has only begun is a sliver, not a stump.
	depth *= smoothstep(.0, .42, to - from)
	var outer: PackedVector2Array = path[0]
	var inward: PackedVector2Array = path[1]
	var last := outer.size() - 1
	lay("stroke", 48, 3, func(at: Vector2) -> Vector2:
		var row := lerpf(from, to, at.x) * last
		var k := clampi(floori(row), 0, last - 1)
		var axis := inward[k].lerp(inward[k + 1], row - k).normalized()
		return outer[k].lerp(outer[k + 1], row - k) + axis * ((1.0 - at.y) * depth - out), _lit(glow, amount))


# The front edge follows the blade itself, so it leaves no earlier than the metal.
static func _reached(path: Array, progress: float) -> float:
	var clock: PackedFloat32Array = path[2]
	for i in clock.size():
		if clock[i] >= progress:
			return i / float(clock.size() - 1)
	return 1.0


func _cut(act: Dictionary, amount: float) -> void:
	if not act.has("path"):
		return
	var t: float = act.t
	var head := _reached(act.path, (t - .25) / .262)
	var tail := smoothstep(.35, .54, t)
	_crescent(act.path, tail, head, 235.0 * (1.0 - .72 * tail), 6.0, 1.0 - smoothstep(.35, .45, t), amount)


# The shadow repeats the stroke late and wider.
func _echo(act: Dictionary, amount: float) -> void:
	if not act.has("path"):
		return
	var t: float = act.t
	var tail := smoothstep(.46, .67, t)
	_crescent(act.path, tail, _reached(act.path, (t - .335) / .262), 330.0 * (1.0 - .72 * tail), 128.0, .0, amount)


# An eye opens behind his bowed head, which takes the place of its pupil.
func _insight(act: Dictionary, amount: float) -> void:
	var t: float = act.t
	var ground := smoothstep(.03, .15, t) * (1.0 - smoothstep(.62, .86, t))
	pool(40.0 - 400.0 * ground, 40.0 + 430.0 * ground, 46.0 * ground, t, amount)
	var center: Vector2 = act.crown + Vector2(-8, 96)
	var width := smoothstep(.07, .22, t) * (1.0 - smoothstep(.66, .84, t))
	var open := smoothstep(.16, .33, t) * (1.0 - smoothstep(.56, .74, t))
	if width < .02:
		return
	var gaze := smoothstep(.24, .345, t) * (1.0 - smoothstep(.42, .6, t))
	lay("eye", 16, 12, func(at: Vector2) -> Vector2:
		var p := Vector2((at.x - .467) * 1430.0 * width, (.494 - at.y) * 1032.0 * lerpf(.05, 1.0, open))
		return center + p + Vector2(0, 14.0 * absf(at.y - .5) * sin(t * 9.0 + at.x * 13.0)), _lit(.5 * gaze, amount))


# His shadow spreads to both sides and the fangs stand up around him.
func _eclipse(act: Dictionary, amount: float) -> void:
	var t: float = act.t
	var birth := smoothstep(.07, .24, t) * (1.0 - smoothstep(.9, 1.09, t))
	if birth < .004:
		return
	var cover := smoothstep(.16, .44, t)
	var burst := smoothstep(.425, .47, t) * (1.0 - smoothstep(.5, .8, t))
	pool(40.0 - 820.0 * birth * cover, 40.0 + 860.0 * birth * cover, 52.0 * birth * cover, t, amount)
	if act.named:
		_moon(act.crown + Vector2(-39, 79), t, birth, cover, burst, amount)
	for i in 8:
		var side := -1.0 if i % 2 else 1.0
		var rank := floori(i / 2.0)
		var tall: float = [1150.0, 900.0, 640.0, 420.0][rank]
		var up := _stand(t, .25 + .035 * rank, .15, .74 - .03 * rank, 1.04)
		var foot := Vector2(40.0 + side * (270.0 + 165.0 * rank), GROUND - 20.0)
		fang([1, 5, 0, 3, 4, 2, 2, 4][i], foot, tall * (.9 + .2 * grain(i, 17.0)) * (1.0 + .08 * burst), up, 0.0, side, t, _lit(.5 * burst, amount))


# A pale disc rises behind him. The black one crosses it and holds until the blow,
# then the light left at its edge breaks out.
func _moon(center: Vector2, t: float, birth: float, cover: float, burst: float, amount: float) -> void:
	var radius := 370.0 * birth
	var whole := smoothstep(.41, .455, t)
	if whole < 1.0:
		stamp("moon", center, radius * 2.0, 0.0, Color(1, 1, 1, amount))
	# The painted disc covers .23 of the width of its picture. Only what lies outside it moves.
	var scale_ := radius / .23
	lay("corona", 20, 20, func(at: Vector2) -> Vector2:
		var p := Vector2(at.x - .5, (.507 - at.y) * .961)
		var past := maxf(0.0, p.length() - .235)
		var flicker := .09 * sin(t * 13.0 + p.angle() * 5.0) + .07 * sin(t * 19.0 - p.angle() * 8.0)
		p += p.normalized() * past * (-1.0 + whole * (1.0 + flicker) + .5 * burst)
		return center + p.rotated(.22 * (t - .45)) * scale_, _lit(.55 * burst, amount * smoothstep(.41, .418, t)))
	# The streaming light pulls at the painted disc, so a still one lies over it.
	_covered(center, radius, center + Vector2(430, -300) * (1.0 - cover) * birth, radius * .985, amount)


# The black disc is seen only where it lies over the pale one, so none hangs in the sky.
func _covered(center: Vector2, radius: float, over: Vector2, size: float, amount: float) -> void:
	var pale := PackedVector2Array()
	var dark := PackedVector2Array()
	for i in 72:
		var axis := Vector2.from_angle(TAU * i / 72.0)
		pale.append(center + axis * radius)
		dark.append(over + axis * size)
	var area: Rect2 = PARTS["corona"]
	var middle := area.position + area.size * Vector2(.5, .493)
	for part: PackedVector2Array in Geometry2D.intersect_polygons(pale, dark):
		var places := PackedVector2Array()
		for p in part:
			places.append((middle + (p - over) / size * area.size.x * .222) / PAGE.get_size())
		surface.draw_colored_polygon(part, Color(1, 1, 1, amount), places, PAGE)
		part.append(part[0])
		surface.draw_polyline(part, Color(INK, amount), 4.0, true)
