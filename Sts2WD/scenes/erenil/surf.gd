extends "res://Sts2WD/scenes/erenil/apparition.gd"

# Blood that covers every enemy. It runs along the floor and leaps up where it strikes,
# the way the shadow does. Only the card called Blood Wave raises a breaker: it climbs out
# of the floor behind him, throws its lip over his head at contact, runs on and drains away.
const WIDE := 2700.0
const HIGH := 1330.0


func _stage(act: Dictionary, lag: float) -> Dictionary:
	var t: float = act.t - lag
	var rise := clampf((t - act.start) / (act.hit - act.start), 0.0, 1.0)
	var past := maxf(0.0, t - act.hit)
	return {
		"x": lerpf(-480.0, 400.0, pow(rise, 1.35)) + 1660.0 * (1.0 - exp(-3.1 * past)),
		"up": smoothstep(-.06, .86, rise),
		"left": 1.0 - smoothstep(.48, .62, past),
		"t": t, "rise": rise, "past": past,
	}


func _paint_back(act: Dictionary, amount: float) -> void:
	if not act.named:
		return
	var far := _stage(act, .045)
	far.x -= 390.0
	_breaker(far, .82, Color(.66, .56, .6, amount), GROUND - 27.0)
	_breaker(_stage(act, .0), 1.0, Color(1, 1, 1, amount), GROUND)


func _paint_front(act: Dictionary, amount: float) -> void:
	if not act.named:
		_eruption(act, amount)
		return
	var wave := _stage(act, .0)
	_leap(wave.x + 860.0, (wave.past - .12) / .42, 1.0, 1.0, amount)
	_surge(wave, amount * wave.left)
	_spray(wave, amount)


func _breaker(wave: Dictionary, size: float, tint: Color, ground: float) -> void:
	# Blood seeps up from one place and spreads. A finished puddle would pop into view.
	var seep := smoothstep(.0, .34, wave.rise)
	tint.a *= wave.left * smoothstep(.0, .2, wave.rise)
	var up: float = wave.up
	var t: float = wave.t
	var x: float = wave.x
	var thrown := smoothstep(.0, .27, wave.past)
	var drained := smoothstep(.13, .52, wave.past)
	if up < .01:
		return
	lay("wave", 26, 16, func(at: Vector2) -> Vector2:
		var h := at.y
		var lip := smoothstep(.6, .95, at.x) * smoothstep(.12, .5, h)
		var side := (at.x - .68) * WIDE * lerpf(.3, 1.0, seep)
		var high := h * HIGH
		# The lip hangs back until the wave has its height, then falls ahead of the crest.
		side -= (1.0 - up) * (.2 * lip * WIDE + .34 * high)
		side += thrown * (.36 * HIGH * pow(h, 1.6) + .06 * lip * WIDE)
		high -= thrown * thrown * .44 * lip * HIGH
		side += drained * .16 * (at.x - .5) * WIDE
		# It swells from a low wide sheet, so its foot is there from the start.
		high *= lerpf(.05, 1.0, up) * (1.0 - .3 * drained)
		high -= drained * .74 * HIGH
		side += 11.0 * sin(t * 13.0 - h * 8.0 + at.x * 9.0)
		high += 9.0 * sin(t * 11.0 - at.x * 15.0) * minf(1.0, h * 4.0)
		return Vector2(x + side * size, ground - high * size), tint, ground)


# Shallow water in front of his boots. He stands in the wave instead of before a picture of one.
func _surge(wave: Dictionary, amount: float) -> void:
	var full: float = smoothstep(.12, .7, wave.rise) * (1.0 - smoothstep(.34, .6, wave.past))
	var t: float = wave.t
	# Drained flat it would stay on the floor as a drawn line.
	amount *= smoothstep(.03, .14, full)
	var from: float = wave.x - 1650.0 + 420.0 * wave.past
	var to: float = wave.x + lerpf(430.0, 1500.0, smoothstep(.0, .3, wave.past))
	lay("surge", 30, 2, func(at: Vector2) -> Vector2:
		var chop := .78 + .3 * sin(at.x * 17.0 - t * 15.0) + .16 * sin(at.x * 41.0 - t * 22.0)
		return Vector2(lerpf(from, to, at.x) + 16.0 * sin(t * 10.0 + at.x * 12.0), GROUND + 14.0 - at.y * 165.0 * full * chop),
			Color(1, 1, 1, amount))


# A thin run of blood shoots along the floor. It leaps up in three places, one after another.
func _eruption(act: Dictionary, amount: float) -> void:
	var t: float = act.t - act.hit
	var head := lerpf(120.0, 2650.0, smoothstep(-.2, .11, t))
	var tail := lerpf(60.0, 2560.0, smoothstep(.04, .42, t))
	var full := smoothstep(-.2, -.1, t) * (1.0 - smoothstep(.24, .42, t))
	if head - tail > 40.0:
		lay("surge", 30, 2, func(at: Vector2) -> Vector2:
			var chop := .8 + .3 * sin(at.x * 17.0 - t * 15.0)
			return Vector2(lerpf(tail, head, at.x), GROUND + 14.0 - at.y * 150.0 * full * chop),
				Color(1, 1, 1, amount * smoothstep(.0, .3, full)))
	for i in 3:
		var born: float = [-.045, .0, .045][i]
		var x := 780.0 + 640.0 * i
		_leap(x, (t - born) / .4, [.88, 1.2, .96][i], -1.0 if i == 1 else 1.0, amount)
		for j in 6:
			var k := i * 6 + j
			var fly := t - born - .05 * grain(k, 3.0)
			if fly <= 0.0 or fly >= .4:
				continue
			var speed := Vector2(-260.0 + 760.0 * grain(k, 5.0), -2300.0 - 1500.0 * grain(k, 6.0) + 9200.0 * fly)
			var p := Vector2(x, GROUND - 260.0) + Vector2(speed.x * fly, (speed.y - 4600.0 * fly) * fly)
			if p.y < GROUND:
				stamp("drop%d" % (k % 4), p, (36.0 + 44.0 * grain(k, 7.0)) * minf(1.0, 6.0 * (1.0 - fly / .4)),
						speed.angle() - PI * .5, Color(1, 1, 1, amount))


# Blood leaps at once and falls back under its own weight. `s` runs from 0 to 1.
func _leap(x: float, s: float, size: float, side: float, amount: float) -> void:
	if s <= 0.0 or s >= 1.0:
		return
	var leap := 1.0 - pow(1.0 - minf(1.0, s / .3), 3)
	var down := smoothstep(.3, 1.0, s)
	lay("splash", 16, 10, func(at: Vector2) -> Vector2:
		var h := at.y
		var wide := (at.x - .5) * 1300.0 * (.55 + .45 * leap + .2 * s) + h * 190.0 * s
		var high := h * 800.0 * leap - down * (780.0 + 240.0 * h * h)
		return Vector2(x + wide * size * side, GROUND + 8.0 - high * size), Color(1, 1, 1, amount), GROUND + 8.0)


# Drops tear off the lip where it was at that moment and fall behind the wave.
func _spray(wave: Dictionary, amount: float) -> void:
	for i in 18:
		var born := lerpf(-.03, .3, grain(i, 8.0))
		var t: float = wave.past - born
		if wave.past <= 0.0 or t <= 0.0 or t >= .46:
			continue
		var run := 1.0 - exp(-3.1 * maxf(0.0, born))
		var start := Vector2(400.0 + 1660.0 * run + 640.0 * grain(i, 9.0),
				GROUND - HIGH * (1.0 - 1.7 * maxf(0.0, born) - .25 * grain(i, 14.0)))
		var speed := Vector2(480.0 + 760.0 * grain(i, 10.0), -620.0 * grain(i, 11.0) + 4600.0 * t)
		var p := start + Vector2(speed.x * t, (speed.y - 2300.0 * t) * t)
		if p.y < GROUND:
			stamp("drop%d" % (i % 4), p, (34.0 + 52.0 * grain(i, 12.0)) * minf(1.0, 6.0 * (1.0 - t / .46)),
					speed.angle() - PI * .5, Color(1, 1, 1, amount))
