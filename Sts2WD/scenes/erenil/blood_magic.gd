extends "res://Sts2WD/scenes/erenil/ritual_strokes.gd"

const DRIP_PERIOD := 2.09
const DEEP_RED := Color("#810606")
const VERMILION := Color("#b4311c")

# Both layers use the same sampled pose, so skipping a frame or interrupting
# the action cannot leave a seal floating at the previous hand position.
@onready var _veil: Node2D = $"../Veil"

var _root: Object
var _head: Object
var _chest: Object
var _hand: Object
var _mass: Object
var _shell: Object
var _sun: Object
var _sunlight: Object
var _cross := Vector2.ZERO
var _shine := 0.0
var _flight: Object
var _clip := ""
var _t := 0.0
var _crown := Vector2.ZERO
var _heart := Vector2.ZERO
var _palm := Vector2.ZERO
var _cut_in := Vector2.ZERO
var _cut_out := Vector2.ZERO
var _orb := Vector2.ZERO
var _wave := Transform2D.IDENTITY
var _point := Vector2.ZERO
var _hilt := Vector2.ZERO
var _flash := 0.0
var _orbit := 0.0
var _clock: Object
var _flow := 0.0
var _phase := Vector2.ZERO
var _sway := Vector2.ZERO
var _outlet := PackedVector2Array([Vector2.ZERO, Vector2.ZERO])
var _detached := PackedVector2Array([Vector2.ZERO, Vector2.ZERO])


func _ready() -> void:
	hide()
	_veil.hide()
	if not get_parent().has_signal(&"world_transforms_changed"):
		return
	var pose: Object = get_parent().get_skeleton()
	_clock = pose
	_root = pose.get_root_bone()
	_chest = pose.find_bone("chest")
	_head = pose.find_bone("head")
	_hand = pose.find_bone("hand_l")
	_mass = pose.find_bone("orb")
	_shell = pose.find_bone("shell")
	_sun = pose.find_bone("sun_axis")
	_sunlight = pose.find_slot("sunlight")
	_flight = pose.find_bone("flight")
	_veil.draw.connect(_background)


func sample(clip: String, time: float, point: Vector2, hilt: Vector2, flash: float,
		called: bool) -> void:
	_clip = clip
	_t = time
	_orbit = _clock.get_time() if clip == "exalt" else time
	_flash = flash
	var power := clip in ["invoke", "consecrate", "exalt", "pray"]
	_flow = smoothstep(.28, .69, float(_mass.get_scale_y()))
	match clip:
		"die", "relaxed_loop":
			_flow = 0
		"guard":
			_flow *= 1.0 - _envelope(.0, .052, .53, .68)
		"cast":
			_flow *= 1.0 - _envelope(.08, .235, .76, .93)
		"flood":
			_flow *= 1.0 - _envelope(.06, .2, .77, .95)
		"pray":
			_flow *= 1.0 - _envelope(.0, .17, .91, 1.13)
		"offer":
			_flow *= 1.0 - _envelope(.17, .304, .78, .96)
		"price":
			_flow *= 1.0 - _envelope(.05, .16, .38, .63)
		"focus", "invoke", "consecrate":
			_flow *= 1.0 - _envelope(.0, .17, .74, .93)
	if _flow <= .001:
		_detached.fill(Vector2.ZERO)
	_veil.visible = power or called or _flow > .001
	_shine = smoothstep(.22, .63, float(_sun.get_scale_x())) if _sunlight.get_attachment() != null else 0.0
	visible = _shine > .001 or power or clip in ["price", "offer", "focus", "guard", "cast", "flood"] or flash > 0.0
	if not visible and not _veil.visible:
		return
	# Mirroring the finished composition also mirrors gradients, orbit paths
	# and the handedness of the two different spirals.
	var axis: Vector2 = _root.local_to_world(Vector2.RIGHT) - _root.local_to_world(Vector2.ZERO)
	var facing := Vector2(-1.0 if axis.x < 0.0 else 1.0, 1.0)
	scale = facing
	_veil.scale = facing
	_point = point * facing
	_hilt = hilt * facing
	if _shine > .001:
		_cross = _sun.local_to_world(Vector2.ZERO) * facing
	_crown = _head.local_to_world(Vector2(0, 83)) * facing
	_heart = _chest.local_to_world(Vector2(-7, 133)) * facing
	_palm = _hand.local_to_world(Vector2(48, 30)) * facing
	if clip == "price" or clip == "offer":
		_cut_in = _hand.local_to_world(Vector2(68, 41).lerp(Vector2(62, 13), _shine)) * facing
		_cut_out = _hand.local_to_world(Vector2(31, 21).lerp(Vector2(32, 1), _shine)) * facing
	_orb = _mass.local_to_world(Vector2.ZERO) * facing
	if clip == "guard":
		var center: Vector2 = _shell.local_to_world(Vector2.ZERO) * facing
		var right: Vector2 = _shell.local_to_world(Vector2(100, 0)) * facing
		var below: Vector2 = _shell.local_to_world(Vector2(0, -100)) * facing
		_wave = Transform2D((right - center) / 100.0, (below - center) / 100.0, center)
	if clip == "cast" and time >= .417:
		_orb = _flight.local_to_world(Vector2.ZERO) * facing
	if _flow > .001:
		_sample_drips()
	if _veil.visible:
		_veil.queue_redraw()
	queue_redraw()


func _envelope(start: float, peak: float, hold: float, end: float) -> float:
	return smoothstep(start, peak, _t) * (1.0 - smoothstep(hold, end, _t))


func _background() -> void:
	surface = _veil
	match _clip:
		"exalt", "consecrate":
			_corona(_clip == "exalt")
		"invoke":
			_font()
		"pray":
			_litany()
	if _flow > .001:
		_dripping()


# Advance the handoff with the pose. A viewport can skip a draw just
# before release, but the falling drop must still start at that hand.
func _sample_drips() -> void:
	var time: float = _clock.get_time()
	var cycle := (time + .05 * sin(time * 2.53)) / DRIP_PERIOD
	for i in 2:
		var phase := fposmod(cycle + .51 * i, 1.0)
		_phase[i] = phase
		_sway[i] = sin(time * 3.31 - 1.6 * i)
		if phase < .16 or phase >= .69:
			_detached[i] = Vector2.ZERO
		elif phase < .445:
			var stretch := smoothstep(.16, .46, phase)
			var travel := Vector2(_sway[i] * 9 - 5 + 8 * i, 73.0 if i == 0 else 42.0)
			_outlet[i] = _hand.local_to_world(Vector2(73 + 23 * i, 26 + i * 15)) * scale
			_detached[i] = _outlet[i] + Vector2(0, 6) + travel * stretch


# A single clock keeps the heavy and light drops half a cycle apart.
func _dripping() -> void:
	var radius := clampf(float(_mass.get_scale_y()), .45, 1.15)
	for i in 2:
		var phase := _phase[i]
		var weight := 1.0 if i == 0 else .66
		var sway := _sway[i]
		var feed := smoothstep(.015, .19, phase) * (1.0 - smoothstep(.35, .53, phase))
		var source := _orb + Vector2(6 + 14 * i + 3 * sway, 34 * radius)
		# The thread slips behind a finger. Its contact and the point
		# it drips from are separate landmarks on the turning hand.
		var finger: Vector2 = _hand.local_to_world(Vector2(94 + 15 * i, 43 + i * 8)) * scale
		var birth := .14 + .07 * sin(phase * TAU - .8)
		var end := source.lerp(finger, lerpf(birth, 1.0, feed))
		var reach := end - source
		var side := (3.0 * sway - 10 + 17 * i) * feed
		var top := stream(source, source + reach * .22 + Vector2(side, 0),
				end - reach * .33 + Vector2(-side * .86, 1), end)
		var width := weight * (4.5 + 1.3 * feed)
		_filament(top, width, _flow, smoothstep(.29, .42, phase))
		_pear(end, (2.4 + 3.5 * (1.0 - feed)) * weight, Vector2.UP, .32, _flow)
		var bulb := _detached[i]
		if bulb == Vector2.ZERO:
			continue
		var pinch := smoothstep(.29, .445, phase)
		var gain := smoothstep(.16, .308, phase)
		if phase < .445:
			var outlet := _outlet[i]
			var low := stream(outlet, outlet + Vector2(-4 + 7 * i, 12),
					bulb + Vector2(-sway * 6, (outlet.y - bulb.y) * .4), bulb)
			_filament(low, width * gain * .76, _flow * (1.0 - smoothstep(.422, .445, phase)), pinch)
		var fall := maxf(0.0, phase - .445) * DRIP_PERIOD
		bulb += Vector2((18 * i - 6) * fall, (84 + 649 * fall) * fall)
		var fade := smoothstep(.502, .69, phase)
		var size := 7.2 * weight * gain * (1.0 - .57 * fade)
		_pear(bulb, size, Vector2(.08 * sway, -1), .28 + .76 * pinch, _flow * (1.0 - fade))


func _draw() -> void:
	surface = self
	if _shine > .001:
		_kindle()
	match _clip:
		"price", "offer":
			_offering(_clip == "price")
		"focus":
			_mend()
		"invoke":
			_ascend()
		"consecrate", "exalt":
			_halo(_clip == "exalt")
		"guard":
			_shatter()
		"cast":
			_release()
		"flood":
			_scoop()
		"pray":
			_vesper()
	if _flash > .001:
		# The moving glint stays on the point when the power
		# resolves in the middle of another action.
		flare(_point, 166.0 * _flash, -.24, SUN, _flash)
		aura(_hilt.lerp(_point, .21), 246.0, SUN, .27 * _flash)


# The painted blade is clear glass around the gold dagger. Warm the air
# around that root without covering the metal inside it.
func _kindle() -> void:
	var axis := (_point - _cross).normalized()
	aura(_cross + axis * 58.0, 97.0, SUN, .24 * _shine)


func _offering(attacking: bool) -> void:
	var start := .155 if attacking else .301
	var end := .246 if attacking else .424
	var fade := .485 if attacking else .876
	var strength := _envelope(start, start + .029, end + .019, fade)
	if strength < .001:
		return
	# Leave a fine line along the travelling edge. Keep the afterimage on
	# the palm while a fine thread joins the lower lip of the orb.
	var draw := smoothstep(start, end, _t)
	var mark := _cut_in.lerp(_cut_out, draw)
	var slash := stream(_cut_in, _cut_in.lerp(mark, .35) + Vector2(0, 1),
			_cut_in.lerp(mark, .69) + Vector2(0, 1), mark)
	# Only the returning blade can hide the mark, after the thread has
	# reached the orb. Measure at the source on the skin, not the palm pivot.
	var connected := lerpf(end, fade, lerpf(.35, .125, _shine))
	var foot := _cut_in.lerp(_cut_out, .69 * draw).lerp(slash[16], _shine)
	var ink := strength
	if _shine > .001 and _t > connected:
		var side := (_point - _cross).normalized().cross(foot - _cross)
		var passing := _shine * smoothstep(connected, connected + .054, _t)
		ink *= lerpf(1.0, smoothstep(11.0, 18.0, absf(side)), passing)
	var glint := ink * (1.0 - smoothstep(end - .026, end + .04, _t))
	rivulet(slash, 5.7, OXBLOOD, CARMINE, ink)
	rivulet(slash, 2.5, CARMINE, SCARLET, glint)
	aura(mark, 28, CARMINE, .53 * glint)
	shard(mark, (_cut_in - _cut_out) * .45, 1.5, PEARL, glint)
	var tip := smoothstep(start + .009, connected, _t)
	var tail := smoothstep(lerpf(end + .034, connected, _shine), lerpf(end, fade, .68), _t)
	if tip - tail < .01:
		return
	var join := _orb + Vector2(2, 28)
	var lift := foot + Vector2(-26 + 19 * tip, -32)
	var turn := join + Vector2(-12 + 13 * tip, 23)
	var thread := PackedVector2Array()
	for k in 25:
		# Keep the taper short at the two joins against the bright blade.
		var fraction := k / 24.0
		var u := lerpf(tail, tip, lerpf(fraction, smoothstep(0.0, 1.0, fraction), _shine))
		thread.append(foot.bezier_interpolate(lift, turn, join, u))
	var depth := strength * smoothstep(0.0, .42, draw)
	rivulet(thread, 4.9, OXBLOOD, RUBY, .97 * depth, tip * 5.0)
	var split := smoothstep(.18, .58, tip) * (1.0 - smoothstep(.21, .66, tail))
	if split > .001:
		var drift := Vector2(-10, 4) * split
		var fork := stream(thread[4], thread[8] + drift, thread[14] + drift, thread[19])
		rivulet(fork, 1.9, RUBY, CARMINE, depth * split)
	var fleck := depth * (1.0 - smoothstep(.68, .94, tip))
	var up := (thread[-2] - thread[-1]).normalized()
	_pear(thread[-1], 1.55, up, .94, fleck)
	aura(_orb, 96, CARMINE, .37 * strength * smoothstep(end, fade, _t))


func _mend() -> void:
	var amount := _envelope(.105, .3, .423, .802)
	if amount < .001:
		return
	var chest := _heart + Vector2(8, 12)
	aura(chest, 200, SCARLET, .45 * amount)
	for i in 2:
		var side := -1.0 if i else 1.0
		var path := stream(_orb, _orb + Vector2(-122, 108 * side),
				chest + Vector2(101, -160 * side), chest)
		wash(path, 26, CARMINE, PEARL, .78 * amount)
		for j in 3:
			var u := fposmod(_t * 1.93 + .3 * j + .16 * i, 1.0)
			drop(path[roundi(u * 24)], (8.0 + 5 * j) * sin(PI * u), amount)
	flare(chest, 109, .38, PEARL, amount)

func _font() -> void:
	var rise := smoothstep(.156, .54, _t)
	var strength := _envelope(.146, .39, .565, 1.0)
	if strength < .001:
		return
	var origin := Vector2(_heart.x - 58, -90)
	aura(_orb, 361, CARMINE, .67 * strength)
	for i in 3:
		var angle := _t * 2.6 + i * 2.09
		wash(ring(origin, Vector2(309 + 89 * rise, 47 + 32 * rise), angle, 1.98),
				33.0, OXBLOOD, SCARLET, strength)
	# Three arches of different heights rise from the floor into the arm.
	for i in 3:
		var start := origin + Vector2(-284 + 64 * i, -26 + 17 * i)
		var control := start + Vector2(-238 + 84 * i, -(573 + 205 * i) * rise)
		var end := start.lerp(_orb + Vector2(-70, -1), rise)
		var path := stream(start, control, _heart + Vector2(-302, -367 + 135 * i), end)
		wash(path, 56 - i * 11, OXBLOOD, SCARLET, strength * (.95 - i * .15))
		for j in 4:
			var u := fposmod(_t * 1.36 + j * .24 + i * .37, 1.0)
			var offset := Vector2(-59.0 + sin(u * 25.0) * 24.0, j * 26.0)
			drop(path[roundi(u * 24)] + offset, (11 + 5 * j) * sin(PI * u), strength)


func _ascend() -> void:
	var open := smoothstep(.285, .553, _t)
	var amount := _envelope(.123, .36, .565, .964)
	if amount < .001:
		return
	var radius := 83 + 144 * open
	for i in 2:
		var angle := i * PI + _t * 3.55
		var orbit := ring(_orb, Vector2(radius, radius * .56), angle, 2.82, -.52)
		wash(orbit, 26 + i * 9, CARMINE, PEARL, amount)
		drop(orbit[-1], 9 + 6 * i, amount)
	for i in 9:
		var u := fposmod(_t * 1.42 + i * .618, 1.0)
		var a := TAU * i / 9.0 + _t * 2
		var p := _orb + Vector2.from_angle(a) * (radius * .85 + 117 * u)
		drop(p, (11.0 + 6 * (i % 3)) * sin(u * PI), amount)
	flare(_orb + Vector2(-51, -45), 174, -.41, SCARLET, _envelope(.33, .429, .458, .7))


func _corona(sword: bool) -> void:
	var amount := _envelope(.136, .437, .69, 1.116)
	if amount < .001:
		return
	var center := _crown + Vector2(-28, 62)
	var birth := smoothstep(.112, .542, _t)
	var radius := (362 if sword else 309) * (.56 + .44 * birth)
	var burst := maxf(_flash, _envelope(.303, .46, .507, .793) * (.19 if sword else 1.0))
	aura(center, radius * 1.83, HONEY, .35 * amount)
	aura(center, radius * 1.28, SUN, (.42 + .26 * burst) * amount)
	for i in 16:
		var angle := _orbit * .43 + TAU * i / 16.0 - PI / 2.0
		var axis := Vector2.from_angle(angle)
		var reach := (364 if i % 4 == 0 else 199 if i % 2 == 0 else 95) * (.54 + .86 * burst)
		var p := center + axis * (radius + .14 * reach)
		shard(p, axis * reach, 19 + 9 * burst, SUN, .79 * amount)
		if i % 2 == 0:
			var star := center + axis * (radius + 58)
			shard(star, axis * (34 + burst * 42), 7.0, LIGHT, amount)
			shard(star, axis.orthogonal() * 33, 5.0, SUN, amount)
	for i in 4:
		var angle := TAU * i / 4.0
		filigree(center, radius, radius, angle + _orbit * .6, 1.43, 25, HONEY, amount)
		filigree(center, radius - 28, radius - 28, angle - _orbit * .95, 1.36, 11, SUN, amount)
	if sword:
		# The light climbs behind the body. Its height is held during the power-card flight.
		for i in 7:
			var x := (i - 3) * 117.0
			var floor := Vector2(center.x + x, -90)
			var length := (517 + 237 * (i % 3)) * (birth * .68 + burst * .54)
			shard(floor + Vector2(0, -length), Vector2(17, -length), 31 + 9 * (i % 2),
					HONEY, amount * (.24 + .36 * burst))
		var base := Vector2(center.x, -86)
		for i in 3:
			filigree(base, 379 + 87 * burst, 74, i * 2.094 - _orbit * 2.82, 1.91, 17, SUN, amount)


func _halo(sword: bool) -> void:
	var amount := _envelope(.146, .448, .673, 1.029)
	if amount < .001:
		return
	var center := _hilt if sword else _orb
	var rise := smoothstep(.217, .62, _t)
	var r := (75 + 88 * rise) * (.79 if sword else 1.0)
	for i in 3:
		var a := _orbit * 3.54 + TAU * i / 3.0
		var path := ring(center, Vector2(r, r * .71), a, 1.84, -.56)
		wash(path, 19, HONEY, LIGHT, .87 * amount)
		flare(path[-1], 58, a - .56, SUN, .77 * amount)
	if not sword:
		flare(center, 274 * rise, -.22, SUN, amount)
		flare(center, 171 * rise, 2.22, SUN, amount)
	# Leaf-shaped flecks peel away from the garment. Stagger their lifetimes
	# so the tail stays readable as the arm drops back into the guard.
	for i in 13:
		var u := fposmod(_orbit * .98 + i * .618, 1.0)
		var angle := i * 2.39 + u * 2.5
		var p := _heart + Vector2(396 * cos(angle), 473 - 1191 * u)
		var glint := sin(PI * u)
		shard(p, Vector2.from_angle(1.15 + cos(angle)) * (21 + 27 * glint),
				5 + 8 * glint, SUN, glint * amount)


# The reflected pulse runs all the way from the breaking crest to the
# falling edge. Its surface and the flying spray have different lifetimes.
func _shatter() -> void:
	if _t < .014 or _t >= .748:
		return
	var pressure := _envelope(.075, .153, .338, .484)
	var surge := _envelope(.009, .075, .121, .21)
	var impact := _envelope(.109, .166, .179, .306)
	var recoil := _envelope(.325, .412, .515, .632)
	if surge > .001:
		var lead := smoothstep(.019, .128, _t)
		# First press the bead into the palm. Let the stream split along
		# the two faces of the wave as it leaves the open hand.
		var seed := _orb.lerp(_palm, smoothstep(.018, .086, _t))
		var head := _palm + Vector2(58, -16)
		for i in 2:
			var side := -1.0 if i == 0 else 1.0
			var target := head.lerp(_wave * Vector2(104, 244 * side), smoothstep(.054, .118, _t))
			var lift := seed + Vector2(48, 64 * side - 47)
			var split := target.lerp(head, .69) + Vector2(142, -83 * side)
			var arc := stream(seed, lift, split, target)
			var tip := clampi(ceili((lead + .071 * i) * 24), 3, 24)
			var jet := arc.slice(0, tip + 1)
			wash(jet, 49 - 10 * i, OXBLOOD, RUBY, surge)
			wash(jet, 25 - 7 * i, RUBY, CARMINE, surge)
			drop(arc[tip], 15 - 4 * i, surge * (1.0 - lead))
		aura(_palm, 96, SCARLET, .44 * surge)
	if pressure > .001:
		_surface_flow(pressure, impact)
	if recoil > .001:
		_pull_back(recoil)
	_spray()


func _surface_flow(pressure: float, impact: float) -> void:
	# Follow the two painted folds. The reflection splits at the leading
	# edge and dies out before the fingers of the wave turn back.
	var travel := smoothstep(.105, .256, _t)
	for i in 2:
		var side := -1.0 if i == 0 else 1.0
		var lift := 18.0 * sin(_t * 19.0 - i * 1.7)
		var path := stream(_wave * Vector2(170, -42),
				_wave * Vector2(211, 104 * side + lift),
				_wave * Vector2(97, 286 * side + lift),
				_wave * Vector2(-112, (272 - i * 41) * side))
		var tip := 4 + roundi(20 * travel)
		var section := path.slice(maxi(0, tip - 13), tip + 1)
		wash(path, 53 - i * 9, OXBLOOD, RUBY, .62 * pressure)
		wash(section, 35 - i * 6, RUBY, SCARLET, .88 * impact)


func _pull_back(amount: float) -> void:
	# The crest drains first. Keep the heavier undercurrent on the far
	# side of the hand until the rising column rolls into the bead.
	for i in 2:
		var first := smoothstep(.38 + .04 * i, .525 + .046 * i, _t)
		var last := smoothstep(.325 + .056 * i, .454 + .056 * i, _t)
		if last - first < .015:
			continue
		var flow := _returning_stream(i, first, last)
		var width := (56.0 + i * 14.0) * (1.0 - first * .96)
		var alpha := amount * smoothstep(.0, .21, last - first)
		var pulse := _t * 14.0 + i * 2.1
		rivulet(flow, width, DEEP_RED, RUBY, .81 * alpha, pulse)
		rivulet(flow.slice(5, 27), width * .45, RUBY, VERMILION, .78 * alpha, pulse)
	var coil := smoothstep(.402, .612, _t)
	var radius := 18.0 + 71.0 * (1.0 - coil)
	var curl := ring(_orb, Vector2(radius, radius * .63), -1.9 + 5.2 * coil, 3.64, -.35)
	rivulet(curl, 10, RUBY, CARMINE, amount * coil, coil * 6.0)
	aura(_orb, 104, CARMINE, .59 * amount * coil)


func _returning_stream(i: int, first: float, last: float) -> PackedVector2Array:
	const OUTFLOW := [Vector2(251, 117), Vector2(312, -46)]
	const INWARD := [Vector2(-86, -109), Vector2(119, -151)]
	var side := 2 * i - 1
	var edge := Vector2(-37, 253 * side - 39)
	var start := Vector2(556, -955 + 418 * side)
	var base := (_wave * edge).lerp(start, first)
	var outflow: Vector2 = base + OUTFLOW[i]
	var inward: Vector2 = _orb + INWARD[i] * (1.0 - .56 * first)
	var settle := .89 * smoothstep(.464, .559, _t)
	var flow := PackedVector2Array()
	for k in 33:
		var u := lerpf(first, last, k / 32.0)
		var current := base.bezier_interpolate(outflow, inward, _orb, u)
		flow.append(current.lerp(_orb, settle))
	return flow


func _spray() -> void:
	# Detached flecks use arena coordinates, independent of the recoiling sheet.
	for i in 7:
		var u := fposmod(i * .618, 1.0)
		var start := .122 + .106 * u
		var t := (_t - start) / (.182 + .023 * (i % 5))
		if t <= 0 or t >= 1:
			continue
		var angle := -1.26 + i * .41 + .11 * cos(3.7 * i)
		var axis := Vector2.from_angle(angle)
		var origin := Vector2(528, -960) + axis * Vector2(242 + 25 * u, 471)
		var pos := origin + axis * (33 + u * 131) * t + Vector2(0, (91 + 133 * u) * t * t)
		var alpha := sin(PI * t)
		drop(pos, (6.4 + 9.3 * u) * alpha, alpha)
	for i in 3:
		var t := (_t - .283 - .067 * i) * (3.9 - .38 * i)
		if t <= 0.0 or t >= 1.0:
			continue
		var start := Vector2(420 + 124 * i, -606 + 71 * sin(i * 4.6))
		var bead := start + Vector2(21 - 26 * i, 137 + 211 * t) * t
		drop(bead, 13.0 - 2.6 * i, sin(PI * t))


func _release() -> void:
	var charge := _envelope(.074, .272, .379, .422)
	if charge > .001:
		aura(_orb, 236, CARMINE, charge * .35)
		for i in 2:
			var arc := ring(_orb, Vector2(137, 83), _t * 5.92 + PI * i, 2.76, -.63)
			wash(arc, 21, CARMINE, PEARL, charge)
	if _t > .417:
		var strength := _envelope(.417, .515, .55, .626)
		var push := smoothstep(.418, .64, _t)
		for i in 2:
			var p := _orb + Vector2(-5, 22 - 44 * i)
			var d := Vector2(-159 - push * 127, 55 - 110 * i)
			var line := stream(p, p + d * .21, p + d, p + Vector2(-271, -13))
			wash(line, 22, CARMINE, PEARL, strength)


# The floor gives its blood up to the open palm before the wave leaves it.
func _scoop() -> void:
	var amount := _envelope(.13, .25, .37, .52)
	if amount < .001:
		return
	aura(_orb, 210, CARMINE, .4 * amount)
	for i in 9:
		var u := fposmod(_t * 2.1 + i * .618, 1.0)
		var foot := Vector2(_palm.x - 203 + 53 * i, -69 + 11 * (i % 3))
		var p := foot.lerp(_palm + Vector2(21, 9), u * u)
		drop(p, (7.0 + 4 * (i % 3)) * sin(PI * u), amount)


# One thin ring under a soft fall of light. The full sun belongs to the powers.
func _litany() -> void:
	var amount := _envelope(.19, .47, .83, 1.29)
	if amount < .001:
		return
	var center := _crown + Vector2(-31, 57)
	var breath := .94 + .06 * sin(_t * 4.1)
	aura(center, 421, HONEY, .39 * amount)
	filigree(center, 263 * breath, 263 * breath, -2.6 + _t * .37, 5.4, 12, SUN, amount)
	var fall := smoothstep(.17, .61, _t)
	var column := Rect2(_heart.x - 331, -1890, 662, 1310 + 470 * fall)
	surface.draw_texture_rect(bloom, column, false, Color(SUN, .3 * amount))
	filigree(Vector2(_heart.x + 11, -87), 317, 58, _t * .9, 5.1, 9, SUN, .72 * amount)


# He shelters the light while the head is bowed, then lets it climb.
func _vesper() -> void:
	var held := _envelope(.23, .43, .71, .96)
	var free := _envelope(.7, .87, .98, 1.34)
	aura(_orb, 171, SUN, .74 * held)
	flare(_orb, 61 + 73 * free, -.27, SUN, maxf(.61 * held, free))
	for i in 11:
		var t := (_t - .67 - .027 * i) / (.41 + .04 * (i % 4))
		if t <= 0.0 or t >= 1.0:
			continue
		var side := sin(i * 2.4)
		var p := _palm + Vector2(side * (47 + 121 * t) + 23 * sin(t * 5.0 + i), -61 - (311 + 37 * (i % 5)) * t)
		shard(p, Vector2(9 * side, -(17 + 5.0 * (i % 3))), 5.5, SUN, sin(PI * t))
