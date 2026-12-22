extends "res://Sts2WD/scenes/shared/spine_rig_mount.gd"


# BaseLib transfers direct children out of this temporary root before it
# enters the tree. Godot still sees this root as their owner at AddChild.
func _notification(what: int) -> void:
	if what != NOTIFICATION_SCENE_INSTANTIATED:
		return
	for child in get_children():
		child.owner = null
