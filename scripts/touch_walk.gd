extends Control
## Two independent fingers for walking and looking. A short tap operates a door.
var walker: CharacterBody3D
var campus: Node3D
var pad_id := -1
var view_id := -1
var pad_start := Vector2.ZERO
var pad_offset := Vector2.ZERO
var drag_distance := 0.0
var show_hint := true
const WASH := Color("102c39bd")
const WHITE := Color("f4f7f4")
const GOLD := Color("ffdea2")

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	resized.connect(_reset)
	get_window().focus_exited.connect(_reset)

func _reset() -> void:
	pad_id = -1
	view_id = -1
	pad_offset = Vector2.ZERO
	walker.touch_direction = Vector2.ZERO
	queue_redraw()

func _draw() -> void:
	var center := pad_start if pad_id >= 0 else Vector2(93,size.y-92)
	draw_circle(center,57,WASH)
	draw_arc(center,57,0,TAU,48,Color("ffffff88"),2,true)
	draw_circle(center+pad_offset,23,GOLD)
	var font := get_theme_default_font()
	for i in range(3):
		var p := Vector2(51+76*i,42)
		draw_circle(p,26,WASH)
		draw_string(font,p+Vector2(-26,6),["南门","楼前","二楼"][i],HORIZONTAL_ALIGNMENT_CENTER,52,16,WHITE)
	if show_hint:
		draw_string(font,Vector2(0,size.y-173),"左侧拖动行走    右侧滑动转向",HORIZONTAL_ALIGNMENT_CENTER,size.x,17,WHITE)
	var jump := size-Vector2(65,82)
	draw_circle(jump,33,WASH)
	draw_string(font,jump+Vector2(-33,6),"跳跃",HORIZONTAL_ALIGNMENT_CENTER,66,17,WHITE)

func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var p: Vector2 = event.position
		if not event.pressed:
			if pad_id == event.index:
				pad_id = -1
				walker.touch_direction = Vector2.ZERO
				pad_offset = Vector2.ZERO
			elif view_id == event.index:
				view_id = -1
				if drag_distance < 8 and not event.canceled:
					campus.interact(walker)
			queue_redraw()
			return
		show_hint = false
		queue_redraw()
		for i in range(3):
			if p.distance_to(Vector2(51+76*i,42)) < 34:
				_reset()
				walker.velocity = Vector3.ZERO
				walker.position = [Vector3(0,.15,47 if size.x<size.y else 30),Vector3(70,.12,-195.5),Vector3(79.18,4.59,-221.1)][i]
				walker.set_look([0.0,-PI/4,PI/2][i],[.134,.22,.05][i])
				return
		if p.distance_to(size-Vector2(65,82)) < 42:
			if walker.is_on_floor():
				walker.velocity.y = walker.jump_velocity
		elif p.x < size.x*.46 and pad_id < 0:
			pad_id = event.index
			pad_start = p
		elif view_id < 0:
			view_id = event.index
			drag_distance = 0
	elif event is InputEventScreenDrag:
		if event.index == pad_id:
			pad_offset = (event.position-pad_start).limit_length(51)
			walker.touch_direction = pad_offset/51
			queue_redraw()
		elif event.index == view_id:
			drag_distance += event.relative.length()
			walker.set_look(walker.rotation.y-event.relative.x*.005,walker.head.rotation.x-event.relative.y*.005)
