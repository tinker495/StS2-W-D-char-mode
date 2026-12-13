extends Node

# The creature animator opts into variation. Raw Spine playback has a stable
# first take, including a single impact and a normal queue delay.
const MELEE := [&"thrust", &"downslash", &"upslash"]
const THROWS := [&"throw_straight", &"throw_fall", &"throw_rise"]
const STANDARD := MELEE + THROWS
const SPELLS := [&"spell"]
const TAKES := STANDARD + SPELLS
const IMPACT := .54
# Block is confirmed on contact. Reach the .18 s brace within .12 s
# so another hit can interrupt recovery without erasing the contact.
const MIN_GUARD_RATE := 1.5
# At fast speed the next frame can already be beyond the enemy. Keep
# the shaft recoil visible while the edge is still embedded, followed
# by the exit, turn and catch. Higher frame rates sample these naturally.
const THROW_POSES := [IMPACT, .56, .65, .735, .84]
# Spine stores absolute event times as floats, including the last window.
const TIME_EPSILON := .000002

var _melee: TakeBag
var _throws: TakeBag
var _aim: Node2D
var _attack_rate: Callable
var _armed_frame := -1
var _spell := false
var _last_thrust := false
var _pending_pose := -1
var _throwing := false
var _resume_at := -1.0
@onready var _flight := get_node_or_null("../GlaiveFlight")


class TakeBag:
	var _random := RandomNumberGenerator.new()
	var _remaining: Array[int] = []
	var _last := -1

	func draw(count: int) -> int:
		var fresh := _remaining.is_empty()
		if fresh:
			_remaining.assign(range(count))
		# A refill excludes just the previous finisher on its first draw.
		var index: int
		if fresh and _last >= 0:
			index = _random.randi_range(0, count - 2)
			if index >= _last:
				index += 1
		else:
			index = _random.randi_range(0, _remaining.size() - 1)
		_last = _remaining.pop_at(index)
		return _last


func _ready() -> void:
	var sprite := get_parent()
	if sprite.has_signal(&"animation_started"):
		sprite.connect(&"animation_started", _on_start)


func enable_variation(attack_rate := Callable()) -> void:
	# Cosmetic variation must not consume card or encounter randomness.
	_attack_rate = attack_rate
	if _melee == null:
		_melee = TakeBag.new()
		_throws = TakeBag.new()
		get_parent().connect(&"before_animation_state_apply", _sample_contact)
		get_parent().connect(&"before_animation_state_update", _resume_clock)


func aim_glaive(marker: Node2D) -> void:
	# The command calls this and starts Track 0 synchronously. An aborted
	# attack must never leave a target for the next card.
	_armed_frame = Engine.get_process_frames()
	_spell = false
	_aim = marker


func arm_spell() -> void:
	_armed_frame = Engine.get_process_frames()
	_spell = true
	_aim = null


func is_thrust() -> bool:
	return _last_thrust


func _sample_contact(sprite: Object) -> void:
	if _pending_pose < 0:
		return
	var entry: Object = sprite.get_animation_state().get_current(0)
	if entry == null:
		return
	var now: float = entry.get_track_time()
	if now < IMPACT - TIME_EPSILON:
		return
	var pose: float = THROW_POSES[_pending_pose]
	# Stop resampling as soon as playback catches up, or after a stall.
	if (_pending_pose > 0 and now <= pose + TIME_EPSILON) or now >= pose + .09:
		_pending_pose = -1
		return
	# Show the complete pose once without retiming the queue or replaying
	# the hit event. Restore the true elapsed time before the next update.
	_resume_at = maxf(now, IMPACT + TIME_EPSILON)
	entry.set_track_time(pose + TIME_EPSILON)
	_pending_pose += 1
	if not _throwing or _pending_pose == THROW_POSES.size():
		_pending_pose = -1


func _resume_clock(sprite: Object) -> void:
	if _resume_at < 0:
		return
	var entry: Object = sprite.get_animation_state().get_current(0)
	if entry != null:
		entry.set_track_time(_resume_at)
	_resume_at = -1.0


func _on_start(_sprite: Object, _state: Object, entry: Object) -> void:
	if entry == null or entry.get_track_index() != 0:
		return
	var clip: Object = entry.get_animation()
	var attack: bool = clip != null and clip.get_name() == "attack"
	var armed := attack and _armed_frame == Engine.get_process_frames()
	_throwing = armed and not _spell
	_armed_frame = -1
	_pending_pose = 0 if attack else -1
	_resume_at = -1.0
	if _flight != null:
		_flight.begin(attack, _aim if _throwing else null)
	_aim = null
	if not attack:
		if clip != null and clip.get_name() == "guard" and _attack_rate.is_valid():
			entry.set_time_scale(maxf(MIN_GUARD_RATE, _attack_rate.call()))
		return
	if _attack_rate.is_valid():
		entry.set_time_scale(_attack_rate.call())
	_last_thrust = false
	if armed and _spell:
		select_take(entry, STANDARD.size())
	elif _throwing:
		var take := _throws.draw(THROWS.size()) if _throws != null else 0
		select_take(entry, MELEE.size() + take)
	else:
		var take := _melee.draw(MELEE.size()) if _melee != null else 0
		_last_thrust = MELEE[take] == &"thrust"
		select_take(entry, take)


static func select_take(entry: Object, take: int) -> void:
	# The animator queues idle immediately after set_animation. The entry's
	# window must be set synchronously, before Spine computes the queue delay.
	var length: float = entry.get_animation().get_duration() / TAKES.size()
	var start := length * take
	entry.set_animation_start(start)
	entry.set_animation_end(start + length)
	# An uninitialised last time would replay cues from earlier takes.
	entry.set_animation_last(start)
