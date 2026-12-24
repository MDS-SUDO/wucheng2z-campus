extends CharacterBody3D
## First-person campus walker.
## WASD / arrow keys move, mouse looks, Shift runs, Space jumps, Ctrl crouches.

@export var walk_speed := 4.4
@export var sprint_speed := 7.8
@export var crouch_speed := 2.2
@export var jump_velocity := 5.0
@export var gravity := 14.0
@export var mouse_sensitivity := 0.0022

@onready var head: Node3D = $Head
@onready var camera: Camera3D = $Head/Camera3D

var active := false
var touch_direction := Vector2.ZERO
var _pitch := 0.0
var _bob_phase := 0.0
var _crouching := false
var _head_base := 1.65

func _ready() -> void:
	_ensure_actions()
	_head_base = head.position.y
	set_physics_process(true)

func _ensure_actions() -> void:
	_add_action("move_forward", [KEY_W, KEY_UP])
	_add_action("move_back", [KEY_S, KEY_DOWN])
	_add_action("move_left", [KEY_A, KEY_LEFT])
	_add_action("move_right", [KEY_D, KEY_RIGHT])
	_add_action("jump", [KEY_SPACE])
	_add_action("sprint", [KEY_SHIFT])
	_add_action("crouch", [KEY_CTRL, KEY_C])

func _add_action(action: StringName, keys: Array) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
	for kc in keys:
		var ev := InputEventKey.new()
		ev.physical_keycode = kc
		if not InputMap.action_has_event(action, ev):
			InputMap.action_add_event(action, ev)

func set_active(value: bool) -> void:
	active = value
	if not active:
		velocity = Vector3.ZERO

func set_look(yaw: float, pitch: float = 0.0) -> void:
	rotation.y = yaw
	_pitch = clamp(pitch, -1.35, 1.35)
	if head:
		head.rotation.x = _pitch

func _unhandled_input(event: InputEvent) -> void:
	if not active:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var motion := event as InputEventMouseMotion
		rotate_y(-motion.relative.x * mouse_sensitivity)
		_pitch = clamp(_pitch - motion.relative.y * mouse_sensitivity, -1.35, 1.35)
		head.rotation.x = _pitch
	elif event is InputEventMouseButton and event.pressed:
		if Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= gravity * delta

	if not active:
		velocity.x = move_toward(velocity.x, 0.0, 28.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, 28.0 * delta)
		move_and_slide()
		return

	_crouching = Input.is_action_pressed("crouch")
	var target_head := _head_base - (0.55 if _crouching else 0.0)
	head.position.y = lerp(head.position.y, target_head, clamp(delta * 10.0, 0.0, 1.0))

	if Input.is_action_just_pressed("jump") and is_on_floor() and not _crouching:
		velocity.y = jump_velocity
	elif Input.is_action_just_pressed("jump") and is_on_floor() and _crouching:
		velocity.y = jump_velocity * 0.75

	var input_vec := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	if touch_direction.length() > .1:
		input_vec = touch_direction
	if input_vec.length() > 0.01:
		var dir := (global_transform.basis * Vector3(input_vec.x, 0.0, input_vec.y)).normalized()
		var speed := walk_speed
		if _crouching:
			speed = crouch_speed
		elif Input.is_action_pressed("sprint") or touch_direction.length() > .95:
			speed = sprint_speed
		var accel := 26.0 if is_on_floor() else 8.0
		velocity.x = move_toward(velocity.x, dir.x * speed, accel * delta)
		velocity.z = move_toward(velocity.z, dir.z * speed, accel * delta)
		_bob_phase += delta * speed * 1.9
	else:
		velocity.x = move_toward(velocity.x, 0.0, 30.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, 30.0 * delta)

	move_and_slide()

	# Subtle head bob for game-like feel.
	var horizontal_speed := Vector2(velocity.x, velocity.z).length()
	if is_on_floor() and horizontal_speed > 0.4:
		camera.position.y = sin(_bob_phase * 2.0) * 0.022
		camera.position.x = cos(_bob_phase) * 0.012
	else:
		camera.position.y = lerp(camera.position.y, 0.0, clamp(delta * 8.0, 0.0, 1.0))
		camera.position.x = lerp(camera.position.x, 0.0, clamp(delta * 8.0, 0.0, 1.0))
