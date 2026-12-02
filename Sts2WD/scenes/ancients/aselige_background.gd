extends Control

var _tracked_window: Window

func _enter_tree() -> void:
	_tracked_window = get_window()
	_tracked_window.size_changed.connect(_sync_layout, CONNECT_DEFERRED)
	_sync_layout.call_deferred()

func _exit_tree() -> void:
	if is_instance_valid(_tracked_window) and _tracked_window.size_changed.is_connected(_sync_layout):
		_tracked_window.size_changed.disconnect(_sync_layout)
	_tracked_window = null

func _sync_layout() -> void:
	if not is_inside_tree():
		return
	var container := get_parent() as Control
	if container == null:
		return
	var layout := container.get_parent() as Control
	var target_size := layout.size if layout != null else get_viewport_rect().size
	var parent_transform := container.get_transform()
	if target_size.x <= 0.0 or target_size.y <= 0.0 or is_zero_approx(parent_transform.determinant()):
		return
	# Native NAncientBgContainer applies an aspect-dependent scale and offset.
	# Invert that transform so the existing painting continues to fill its layout.
	var inverse := parent_transform.affine_inverse()
	var bounds := Rect2(inverse * Vector2.ZERO, Vector2.ZERO)
	for corner: Vector2 in [Vector2(target_size.x, 0.0), Vector2(0.0, target_size.y), target_size]:
		bounds = bounds.expand(inverse * corner)
	set_anchors_preset(Control.PRESET_TOP_LEFT)
	position = bounds.position - Vector2.ONE
	size = bounds.size + Vector2.ONE * 2.0
