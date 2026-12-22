extends Control

# AnimatedBg overscans for native parallax. The painting, Spine layers
# and screen-space eclipse share a crop in the visible screen's coordinates.
const CANVAS := Vector2(1920, 1080)
var _host: Control
var _screen: Control
var _placement := Transform2D.IDENTITY


func _notification(what: int) -> void:
	if what == NOTIFICATION_SCENE_INSTANTIATED:
		$SpineOverlay.mount_spine_placeholder()


func _ready() -> void:
	_screen = get_parent() as Control
	if _screen != null and _screen.name == &"AnimatedBg":
		_host = _screen
		_screen = _host.get_parent() as Control
		_placement = _host.get_transform()
	set_process(_host != null)
	if _screen != null:
		_screen.resized.connect(_fit_painting)
	else:
		get_viewport().size_changed.connect(_fit_painting)
	_fit_painting()


func _process(_delta: float) -> void:
	# NCharacterSelectScreenBg can change scale without resizing its rect.
	if _placement != _host.get_transform():
		_placement = _host.get_transform()
		_fit_painting()


func _fit_painting() -> void:
	var area := _screen.size if _screen != null else get_viewport().get_visible_rect().size
	if area.x <= 0.0 or area.y <= 0.0:
		return
	var k := maxf(area.x / CANVAS.x, area.y / CANVAS.y)
	size = CANVAS * k
	var origin := (area - size) * .5
	# Keep the outstretched fingertips in narrow windows and the crown in wide windows.
	# eclipse.gdshader uses the same two limits in screen-height units.
	origin.x = minf(origin.x, area.x - 1816.0 * k)
	origin.y = maxf(origin.y, -72.0 * k)
	var inverse := _placement.affine_inverse()
	scale = inverse.get_scale()
	position = inverse * origin
