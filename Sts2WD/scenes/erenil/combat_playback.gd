extends Line2D

const SolarWedge := preload("res://Sts2WD/scenes/erenil/solar_wedge.gd")
const RATE := 240.0
enum Cut { RISE, PLUNGE, SUNDOWN, DAYBREAK, PRICE }
# Matches ErenilTone. A cue sets it for every swing of the same card.
enum Tone { BLOOD, SHADOW, LIGHT }
const ACTIONS := ["attack", "cast", "guard", "offer", "focus", "invoke", "consecrate", "eclipse", "exalt",
		"flood", "pray"]
# Contact of each clip, matching ErenilCues.Contact, then the moment its spell has left the arena.
const SPELLS := {"attack": Vector2(.375, .68), "price": Vector2(.375, .68), "cast": Vector2(.417, .92),
		"flood": Vector2(.42, 1.06), "guard": Vector2(.155, .67), "focus": Vector2(.328, .88),
		"eclipse": Vector2(.45, 1.1)}
# Blood needs this much of the windup to climb out of the floor.
const SURF := {"attack": .02, "price": .15, "flood": .05}
const SURF_LEFT := .64
# Before the shadow answers he closes his hand on the blood, and opens it when the floor is still.
const HUSH := {"cast": [.0, .12, .72, 1.0], "flood": [.0, .13, .74, 1.02], "guard": [.0, .055, .55, .76],
		"focus": [.02, .15, .67, .88], "eclipse": [.03, .18, .93, 1.24]}
# A loop begins anywhere in its breath. The default mix would drop the body into it.
const SETTLE := .3
const FLIGHT := ["flight", "haze", "wake", "spray_high", "spray_far", "spray_low"]
const BEADS := ["shell", "drop_l", "drop_r", "drop_top"]

const START := .25
const IMPACT := .375
const END := .512
const TAIL := .105
const RELEASE := .417

static var _arcs: Array[Array] = []

var _take := -1
var _arc: Array
var _offering := false

@export var solar_sweep: Gradient

@onready var _magic: Node2D = $"../Sigils"
@onready var _surf: Node2D = $"../Surf"
@onready var _umbra: Node2D = $"../Umbra"
@onready var _fan: Node2D = $Afterglow

var _tone := Tone.BLOOD
var _swells := false
var _named := false
var _dark := false
var _hush := 0.0
var _facing := Vector2.ONE
var _clock := 0.0
var _flight_slots: Array[Object] = []
var _bead_slots: Array[Object] = []
var _silver_sweep: Gradient
var _wedge := SolarWedge.new()

var _timing: Callable
var _action := ""
var _orb: Object
var _root: Object
var _cut := false
var _rapid_cut := false
var _follow_through := false
var _resume_rate := 0.0
var _airborne: Object
var _flight_time := 0.0
var _flight_rate := 1.0
var _track_time := 0.0


func _ready() -> void:
	var sprite := get_parent()
	if not sprite.has_signal(&"world_transforms_changed"):
		return
	var skeleton: Object = sprite.get_skeleton()
	_silver_sweep = gradient
	_wedge.bind(sprite)
	_orb = skeleton.find_bone("orb")
	_root = skeleton.get_root_bone()
	for slot in FLIGHT:
		_flight_slots.append(skeleton.find_slot(slot))
	for slot in BEADS:
		_bead_slots.append(skeleton.find_slot(slot))
	if _arcs.is_empty():
		_sample_cut(sprite.get_skeleton_data_res())
	sprite.connect(&"animation_started", _on_start)
	sprite.connect(&"animation_interrupted", _on_interrupt)
	sprite.connect(&"before_animation_state_update", _sample_clock)
	sprite.connect(&"before_animation_state_apply", _sample_rapid_cut)
	sprite.connect(&"before_world_transforms_change", _prepare_pose)
	sprite.connect(&"world_transforms_changed", _on_pose)


# Sample the same clip on an unmounted skeleton once. Even a single rendered
# frame in Instant can then show the arc without advancing the player's tracks.
static func _sample_cut(data: Resource) -> void:
	var reader := ClassDB.instantiate("SpineSprite") as Node2D
	reader.set_skeleton_data_res(data)
	var pose: Object = reader.get_skeleton()
	var root: Object = pose.get_root_bone()
	var grip: Object = pose.find_bone("carry")
	var swing: Object = data.find_animation("attack")
	var duration: float = swing.get_duration() / Cut.size()
	for window in Cut.size():
		var samples: Array[Transform2D] = []
		for i in ceili((END - START) * RATE) + 1:
			var t := duration * window + START + i / RATE
			swing.apply(pose, t, t, false, [], 1.0, 0, 0)
			pose.update_world_transform(0)
			samples.append(SolarWedge.frame(root, grip))
		_arcs.append(samples)
	reader.free()


# Each sprite alternates the entry and return strokes of its own blade.
# The animator queues idle as soon as this signal ends. Set both limits now
# and skip events belonging to previous windows, including in Instant mode.
func _choose_cut(entry: Object) -> void:
	# A combat copy changes the metal, not the beat of a dagger combination.
	if _wedge.form() == SolarWedge.Form.LIGHT:
		_take = Cut.DAYBREAK if _take == Cut.SUNDOWN else Cut.SUNDOWN
	else:
		_take = Cut.PLUNGE if _take in [Cut.RISE, Cut.PRICE] else Cut.RISE
	if _offering:
		_take = Cut.PRICE
		_offering = false
	_arc = _arcs[_take]
	var duration: float = entry.get_animation().get_duration() / Cut.size()
	var start := _take * duration
	entry.set_animation_start(start)
	entry.set_animation_end(start + duration)
	entry.set_animation_last(start)


# One preparation per AttackCommand, even if the game plays Attack on every hit.
func prepare_attack(offering: bool) -> void:
	_offering = offering


# The element and the reach of the next action. `swell` sends the blood out over every
# enemy, whichever hand strikes. `named` is for a card whose name promises its own shape.
func set_cue(tone: int, swell: bool, named := false) -> void:
	_tone = tone as Tone
	_swells = swell
	_named = named


func set_action_timing(timing: Callable) -> void:
	_timing = timing


func set_solar_wedge(present: bool, playing: bool, active: bool) -> void:
	if not is_node_ready():
		await ready
	_wedge.select(present, playing, active, _timing)


# The fist holds through the handoff. The other palm inherits the ordinary body mix.
func _connect_strikes(sprite: Object) -> void:
	var entry: Object = sprite.get_animation_state().get_current(0)
	if entry == null:
		return
	var t: float = entry.get_track_time()
	var light := _take in [Cut.DAYBREAK, Cut.SUNDOWN]
	if t >= (.23 if light else .114):
		return
	var pose: Object = sprite.get_skeleton()
	pose.set_attachment("hand_r", "clench_r")
	pose.set_attachment("fingers_r", "knuckles_r")
	pose.set_attachment("weapon", "silver_closed")
	pose.find_bone("turn_axis").set_scale_y(1.0)
	if light:
		# Keep the palm closed between strikes. Let the wrist lead the rising
		# stroke until the elbow has lifted the blade clear of the soles.
		var carry: Object = pose.find_bone("carry")
		var wrist: Object = pose.find_bone("hand_r")
		var hold := smoothstep(.0, .021, t) * (1.0 - smoothstep(.176, .21, t))
		carry.set_rotation(lerpf(carry.get_rotation(), SolarWedge.HOLD["clench_r"], hold))
		var turn := lerpf(-27.0, 34.0, smoothstep(.0, .16, t)) if _take == Cut.DAYBREAK else -25.0
		var weight := smoothstep(.0, .052, t) * (1.0 - smoothstep(.17, .23, t))
		wrist.set_rotation(lerpf(wrist.get_rotation(), turn, weight))


func _prepare_pose(sprite: Object) -> void:
	if _follow_through:
		_connect_strikes(sprite)
	_wedge.apply(sprite, _action)
	_finish_flight(sprite)
	_quiet_blood(sprite)


func _on_start(_sprite: Object, _state: Object, entry: Object) -> void:
	if entry == null or entry.get_track_index() != 0:
		return
	_cut = false
	_rapid_cut = false
	_wedge.raising = false
	_resume_rate = 0.0
	_clear_sweep()
	_surf.let_go()
	_umbra.let_go()
	var animation: Object = entry.get_animation()
	if animation == null:
		return
	var clip: String = animation.get_name()
	_follow_through = _follow_through and not _offering and clip == "attack"
	_action = clip
	_cut = clip == "attack"
	if _cut:
		_choose_cut(entry)
		if _take == Cut.PRICE:
			_action = "price"
	_wedge.raising = clip == "exalt"
	if clip.ends_with("_loop"):
		entry.set_mix_duration(SETTLE)
	_summon()
	if clip in ACTIONS and _timing.is_valid():
		var timing: Vector2 = _timing.call(clip)
		# Spine advances mixes in real time. Keep the blend inside the same
		# windup in Fast, or the lit blade crosses the floor before a draw.
		var blend: float = .207 if _follow_through else entry.get_mix_duration()
		entry.set_mix_duration(blend / timing.x)
		if _cut and timing.x > 2.0:
			# The victory flurry reaches the wrist sweep before the usual mix ends.
			_rapid_cut = true
			entry.set_mix_duration(minf(entry.get_mix_duration(), START / timing.x))
		if timing.y > 0.0:
			# Show contact on the first evaluated pose before advancing through recovery.
			entry.set_mix_duration(0.0)
			entry.set_track_time(timing.y)
			entry.set_time_scale(0.0)
			_resume_rate = timing.x
		else:
			entry.set_time_scale(timing.x)

	_track_time = entry.get_track_time()


# The Architect halves the windup in Fast but keeps the pause between strikes.
# Show one complete contact even when a frame steps over the entire sweep.
func _sample_rapid_cut(sprite: Object) -> void:
	if not _rapid_cut:
		return
	var entry: Object = sprite.get_animation_state().get_current(0)
	if entry == null or entry.get_track_time() < IMPACT:
		return
	_rapid_cut = false
	entry.set_track_time(IMPACT)
	entry.set_time_scale(minf(entry.get_time_scale(), 4.0))


static func _released(t: float) -> bool:
	return t >= RELEASE or is_equal_approx(t, RELEASE)


func _on_interrupt(sprite: Object, _state: Object, entry: Object) -> void:
	if entry == null or entry.get_track_index() != 0:
		return
	var animation: Object = entry.get_animation()
	var t: float = entry.get_track_time()
	_follow_through = animation != null and animation.get_name() == "attack" and t >= START and t < .76
	if animation == null or animation.get_name() != "cast" or _dark or not _released(t):
		return
	var flight: Object = sprite.get_skeleton_data_res().find_animation("blood_flight")
	if flight != null and entry.get_track_time() < flight.get_duration():
		_airborne = flight
		_flight_time = entry.get_track_time()
		_flight_rate = maxf(1.0, entry.get_time_scale())


# The game seeds loop time after animation_started. Only count time advanced
# by this evaluation, even if a loop has just been offset or a replay seeks.
func _sample_clock(sprite: Object) -> void:
	if _airborne == null:
		return
	var entry: Object = sprite.get_animation_state().get_current(0)
	if entry != null:
		_track_time = entry.get_track_time()


# CreatureAnimator observes completions from every track. Sampling only
# the released drops keeps a hit or a second cast in charge of the body.
func _finish_flight(sprite: Object) -> void:
	if _airborne == null:
		return
	var current: Object = sprite.get_animation_state().get_current(0)
	if current == null or current.get_animation() == null:
		_airborne = null
		return
	var t: float = current.get_track_time()
	if current.get_animation().get_name() == "cast" and _released(t):
		_airborne = null
		return
	var speed: float = current.get_time_scale()
	if speed > 0.0:
		_flight_time += maxf(0.0, t - _track_time) * _flight_rate / speed
	# A newly mixed pose already holds a full sphere in its setup hand.
	# Regrow it from the fingertips as the previous sphere moves away.
	if _flight_time < .62:
		var amount := smoothstep(RELEASE, .62, _flight_time)
		var size := lerpf(.06, 1.0, amount)
		_orb.set_scale_x(_orb.get_scale_x() * size)
		_orb.set_scale_y(_orb.get_scale_y() * size)
		_orb.set_x(_orb.get_x() * amount)
		_orb.set_y(lerpf(-80.0, _orb.get_y(), amount))
	_airborne.apply(sprite.get_skeleton(), _flight_time, _flight_time, false, [], 1.0, 0, 0)
	if _flight_time >= _airborne.get_duration():
		_airborne = null


# Two families, two sources. Blood swells from the ground he fed. Shadow
# leaves the blood out altogether, so its slots stay empty for the whole clip.
func _summon() -> void:
	var was_dark := _dark
	_dark = _action == "eclipse" or (_tone == Tone.SHADOW and SPELLS.has(_action))
	if was_dark:
		for slot in _bead_slots + _flight_slots:
			slot.set_color(Color.WHITE)
	if not SPELLS.has(_action):
		return
	var span: Vector2 = SPELLS[_action]
	if _dark:
		_umbra.call_up("flood" if _swells and _cut else _action, _named, span.x, span.y)
	elif _swells and SURF.has(_action):
		_surf.call_up(_action, _named, span.x, span.x + SURF_LEFT, SURF[_action])


func _quiet_blood(sprite: Object) -> void:
	var now: float = sprite.get_skeleton().get_time()
	var elapsed := maxf(0.0, now - _clock)
	_clock = now
	var entry: Object = sprite.get_animation_state().get_current(0)
	var t: float = entry.get_track_time() if entry != null else 0.0
	var rate: float = entry.get_time_scale() if entry != null else 1.0
	var axis: Vector2 = _root.local_to_world(Vector2.RIGHT) - _root.local_to_world(Vector2.ZERO)
	_facing = Vector2(-1.0 if axis.x < 0.0 else 1.0, 1.0)
	_surf.follow(t, rate, elapsed, _facing)
	_umbra.follow(t, rate, elapsed, _facing)
	var closed := 0.0
	if _dark:
		if HUSH.has(_action):
			var span: Array = HUSH[_action]
			closed = smoothstep(span[0], span[1], t) * (1.0 - smoothstep(span[2], span[3], t))
		for slot in _bead_slots:
			slot.set_color(Color(1, 1, 1, 0))
		# Drops thrown by an earlier spell may still be in the air.
		if _airborne == null:
			for slot in _flight_slots:
				slot.set_color(Color(1, 1, 1, 0))
	_hush = maxf(closed, move_toward(_hush, 0.0, elapsed * 6.0))
	if _hush > 0.0:
		var size := maxf(.001, 1.0 - _hush)
		_orb.set_scale_x(_orb.get_scale_x() * size)
		_orb.set_scale_y(_orb.get_scale_y() * size)


# The whole path of the swing, so the shadow can repeat it after the arm has moved on.
func _trace_cut() -> void:
	var tips := PackedVector2Array()
	var grips := PackedVector2Array()
	for i in range(0, _arc.size(), 2):
		tips.append(_root.local_to_world(_wedge.trail(_arc[i])) * _facing)
		grips.append(_root.local_to_world(_arc[i].origin) * _facing)
	_umbra.trace(tips, grips)


func _clear_sweep() -> void:
	_fan.hide()
	clear_points()


func _on_pose(sprite: Object) -> void:
	_wedge.align()
	var entry: Object = sprite.get_animation_state().get_current(0)
	if entry != null:
		_magic.sample("" if _dark else _action, entry.get_track_time(), _wedge.tip(), _wedge.wrist(),
				_wedge.flash(), _surf.busy() or _umbra.busy())
	if not _cut and _resume_rate == 0.0:
		return
	if entry == null:
		_clear_sweep()
		return
	if _resume_rate > 0.0:
		entry.set_time_scale(_resume_rate)
		_resume_rate = 0.0
	if not _cut:
		return
	var t: float = entry.get_track_time()
	if _dark:
		_trace_cut()
		return
	var start_time := .312 if _take == Cut.PRICE else START
	if t <= start_time or t >= END:
		_clear_sweep()
		return
	var first := (maxf(start_time, t - TAIL) - START) * RATE
	var index := floori(first)
	var tail := _wedge.trail(_arc[index]).lerp(_wedge.trail(_arc[index + 1]), first - index)
	var trail := PackedVector2Array([_root.local_to_world(tail)])
	var start: Vector2 = _arc[index].origin.lerp(_arc[index + 1].origin, first - index)
	var grips := PackedVector2Array([_root.local_to_world(start)])
	for i in range(index + 1, ceili((t - START) * RATE)):
		trail.append(_root.local_to_world(_wedge.trail(_arc[i])))
		grips.append(_root.local_to_world(_arc[i].origin))
	trail.append(_wedge.tip())
	grips.append(_wedge.wrist())
	var gold := _wedge.gold() or _tone == Tone.LIGHT
	gradient = solar_sweep if gold else _silver_sweep
	# The soft outer glint merges with the painted edge just inside the tip.
	for i in trail.size():
		trail[i] = trail[i].move_toward(grips[i], 2.4)
	points = trail
	var lit := _wedge.form() == SolarWedge.Form.LIGHT
	width = 18.0 if lit else 15.0
	var intensity := smoothstep(.263, .342, t) * (1.0 - smoothstep(.394, END, t))
	self_modulate.a = intensity
	_fan.expose(points, grips, intensity, t, gold, lit)
