extends Node3D
## Entry point: environment, player, UI, and development screenshot mode.

const BUILDER_SCRIPT := "res://scripts/model_campus.gd"
const PLAYER_SCENE := "res://scripts/player.tscn"
const UI_FONT := "res://assets/fonts/CampusUI.otf"

# Each pair is an eye and target in Blender metres (east, north, up).
const POSES := {
	"ten_doors": [[64.15,222.57,6.19],[64.15,220,6.32],89],
	"garden": [[42,60,23],[50,124,4],58],
	"entry_view": [[-5,-50,16],[0,66,2.2],44],
	"roofline": [[-15,148,51],[68,193,1],48],
	"end": [[33.05,221.78,6.2], [29.5,220.38,6.23], 65],
	"hallway": [[57.5,221.8,6.2], [51,220.84,6.3], 62],
	"fourteen": [[35.62,215.5,6.2], [28.9,215.48,6.0], 64],
	"back14": [[30.17,215.45,6.21], [36.1,215.45,6.02], 66],
	"board": [[72.39,215.5,6.25], [68.32,215.46,6.29], 51],
	"desk": [[71.62,215.46,6.1], [70.9,214.54,5.22], 59],
	"reading": [[64.96,213.37,6.12], [67.72,212.24,5.44], 63],
	"lectern": [[69.1,219.34,6.13], [68.87,214.2,5.42], 55],
	"from_door": [[69.14,219.36,6.17], [69.83,213.34,5.92], 66],
	"room": [[75.20,215.49,6.16], [68.32,215.4,6.00], 64],
	"room_side": [[69.47,219.45,6.2], [72.43,213.8,5.98], 68],
	"room_back": [[69.7,215.49,6.21], [75.8,215.48,6.0], 64],
	"passage": [[77.3,221.46,6.2], [71,220.73,6.32], 65],
	"plate": [[75.62,222.21,6.2], [75.1,220,6.9], 65],
	"steps": [[80.76,219.04,2.43], [80.72,225.5,3.23], 67],
	"upper": [[79.34,226.36,4.315], [79.36,221.32,5.66], 70],
	"landing": [[81.48,226.2,4.315], [79.1,224.82,4.0], 75],
	"exit": [[79.18,221.1,6.2], [74.9,220.78,6.32], 64],
	"foyer": [[80.94,208.73,2.43], [80.88,221.5,2.43], 63],
	"approach": [[74.5,200,1.66], [80.09,205.59,2.3], 61],
	"gate": [[0,-30,1.72], [0,0,5.95], 53],
	"gate_in": [[0,30,1.72], [0,49,3.96], 46],
	"axis": [[2,1,19], [0,112,1], 42],
	"plaza": [[-7,241,1.72], [0,301,10], 46],
	"main": [[-15,259,2.5], [0,301,12], 49],
	"corner_path": [[16,183.5,1.68], [42,207,-1.96], 56],
	"corner": [[62,187.5,1.68], [85.5,211,10.6], 49],
	"corner_walk": [[71,194,1.68], [84,210,9.7], 59],
	"corner_plan": [[59,160,95], [60,190,0], 43],
	"teach_west": [[-61,111.5,1.68], [-81,131.5,10.3], 52],
	"teach": [[65,106,1.8], [78,130,8], 56],
	"track": [[-234,131,18], [-304,131,2.5], 54],
	"gym": [[-183,57,10], [-238,31,6], 49],
	"east": [[134,160,6], [186,225,4], 50],
	"north": [[-13,399,40], [13,466,6], 48],
	"seven": [[186,482,43], [191,522,9], 52],
	"hall": [[-1,326,4], [-26,366,9], 53],
	"south": [[0,87,10], [0,0,3], 47],
	"aerial": [[94,-173,364], [-34,203,0], 52],
}

func _point(p: Array) -> Vector3:
	return Vector3(p[0], p[2], -p[1])

var builder: Node3D
var player: CharacterBody3D
var _ui_theme: Theme
var _overlay: Control
var _hud_root: Control
var _help_label: Label
var _pause_hint: Label
var _door_hint: Label
var _started := false
var _touch := false
var _shot_mode := false
var _show_ui_in_shot := false
var _show_overlay_in_shot := false
var _shot_path := ""
var _pose := "gate"
var _sun: DirectionalLight3D
var _world_env: WorldEnvironment
var _aerial_cam: Camera3D


func _ready() -> void:
	_parse_cmdline()
	if OS.has_feature("web"):
		_touch = JavaScriptBridge.eval("matchMedia('(pointer: coarse)').matches || /Mobile|Android|iPhone|iPad/i.test(navigator.userAgent)")
	if _touch:
		Input.emulate_mouse_from_touch = false
		get_window().content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
		get_window().content_scale_size = Vector2i(396,396)
	_setup_environment()
	_build_world()
	_spawn_player()
	_setup_ui()
	if _shot_mode:
		_started = true
		_overlay.visible = _show_overlay_in_shot
		_hud_root.visible = _show_ui_in_shot
		call_deferred("_take_screenshot")
	elif _touch:
		_help_label.visible = false
		var controls := preload("res://scripts/touch_walk.gd").new()
		controls.walker = player
		controls.campus = builder
		_hud_root.add_child(controls)
		_start_game()
	else:
		_overlay.visible = true
		_hud_root.visible = false
		if OS.has_feature("web"):
			# Browser builds need a user gesture before pointer lock and audio.
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _parse_cmdline() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--shot="):
			_shot_path = arg.substr(7)
			_shot_mode = true
		elif arg.begins_with("--pose="):
			_pose = arg.substr(7)
		elif arg == "--ui":
			_show_ui_in_shot = true
		elif arg == "--overlay":
			_show_overlay_in_shot = true


func _setup_environment() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_mat := PanoramaSkyMaterial.new()
	sky_mat.panorama = load("res://assets/textures/summer.jpg")
	sky.sky_material = sky_mat
	sky.radiance_size = Sky.RADIANCE_SIZE_256
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_sky_contribution = 1.0
	env.ambient_light_energy = 0.57
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_exposure = 0.94
	env.tonemap_white = 6.0
	env.background_energy_multiplier = 0.92
	env.fog_enabled = true
	env.fog_light_color = Color(0.75, 0.83, 0.88)
	env.fog_light_energy = 0.96
	env.fog_density = 0.00054
	env.fog_sky_affect = 0.05
	_world_env = WorldEnvironment.new()
	_world_env.environment = env
	add_child(_world_env)

	_sun = DirectionalLight3D.new()
	_sun.name = "Sun"
	_sun.light_color = Color(1.0, 0.955, 0.87)
	_sun.light_energy = 0.735
	_sun.shadow_enabled = true
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	_sun.directional_shadow_max_distance = 145.0
	_sun.directional_shadow_split_1 = 0.28
	_sun.directional_shadow_split_2 = 0.20
	_sun.directional_shadow_split_3 = 0.45
	_sun.directional_shadow_blend_splits = true
	_sun.shadow_bias = 0.04
	_sun.shadow_normal_bias = 1.4
	add_child(_sun)
	# morning sun from the south-east
	_sun.look_at_from_position(Vector3(162, 232, 185), Vector3.ZERO, Vector3.UP)


func _build_world() -> void:
	builder = load(BUILDER_SCRIPT).new()
	builder.name = "Campus"
	add_child(builder)
	builder.build()


func _spawn_player() -> void:
	player = load(PLAYER_SCENE).instantiate()
	player.name = "Player"
	add_child(player)
	player.position = Vector3(0, 0.15, 30.0)
	player.set_active(false)
	if _touch:
		player.camera.fov = 74
		if get_window().size.x < get_window().size.y:
			player.position.z = 47
	player.set_look(0.0, 0.134)
	player.floor_snap_length = .32
	if OS.has_feature("web"):
		var number := int(JavaScriptBridge.eval("Number(new URLSearchParams(location.search).get('class')) || 0"))
		if number == 9:
			player.position = Vector3(70, .12, -195.5)
			player.set_look(-PI/4, .22)
		elif builder.room_entries.has(number):
			player.position = builder.room_entries[number] + Vector3(0,.04,-1.82)
			player.set_look(PI, .04)
		elif JavaScriptBridge.eval("new URLSearchParams(location.search).get('floor') === '2'"):
			player.position = Vector3(79.18,4.59,-221.1)
			player.set_look(PI/2, .05)


func _font() -> Font:
	var res = load(UI_FONT)
	if res is Font:
		return res as Font
	push_warning("UI 字体加载失败，使用引擎默认字体")
	return ThemeDB.fallback_font


func _make_label(text: String, size: int, color: Color = Color.WHITE, align: int = HORIZONTAL_ALIGNMENT_CENTER) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.55))
	l.add_theme_constant_override("shadow_offset_x", 2)
	l.add_theme_constant_override("shadow_offset_y", 2)
	return l


func _setup_ui() -> void:
	var font := _font()
	_ui_theme = Theme.new()
	_ui_theme.default_font = font
	_ui_theme.default_font_size = 20

	# ---- HUD ----
	var hud_layer := CanvasLayer.new()
	hud_layer.layer = 5
	add_child(hud_layer)
	_hud_root = Control.new()
	_hud_root.theme = _ui_theme
	_hud_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_hud_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud_layer.add_child(_hud_root)

	_help_label = _make_label(
		"武城二中 · 校园漫游\n" +
		"WASD / 方向键  移动    Shift  奔跑    Space  跳跃    Ctrl  蹲下\n" +
		"鼠标  转向    ESC  释放鼠标    H  隐藏提示",
		17, Color(1, 1, 1, 0.92), HORIZONTAL_ALIGNMENT_LEFT)
	var help_style := StyleBoxFlat.new()
	help_style.bg_color = Color("122331aa")
	help_style.set_corner_radius_all(5)
	help_style.set_content_margin_all(12)
	_help_label.add_theme_stylebox_override("normal", help_style)
	_help_label.position = Vector2(22, 18)
	_hud_root.add_child(_help_label)
	_door_hint = _make_label("", 19)
	_door_hint.set_anchors_preset(Control.PRESET_CENTER)
	_door_hint.offset_left = -210
	_door_hint.offset_right = 210
	_door_hint.offset_top = 78
	_door_hint.offset_bottom = 126
	_door_hint.add_theme_stylebox_override("normal",help_style)
	_door_hint.visible = false
	_hud_root.add_child(_door_hint)

	var credit := _make_label("公开资料近似复原 · 非官方测绘", 14, Color(1, 1, 1, 0.55), HORIZONTAL_ALIGNMENT_RIGHT)
	credit.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	credit.offset_left = -330
	credit.offset_top = -34
	credit.offset_right = -16
	credit.offset_bottom = -12
	_hud_root.add_child(credit)

	# crosshair dot
	var dot := ColorRect.new()
	dot.color = Color(1, 1, 1, 0.82)
	dot.set_anchors_preset(Control.PRESET_CENTER)
	dot.offset_left = -1.5
	dot.offset_top = -1.5
	dot.offset_right = 1.5
	dot.offset_bottom = 1.5
	dot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hud_root.add_child(dot)

	_pause_hint = _make_label("鼠标已释放 — 点击窗口继续漫游", 22, Color(1, 1, 1, 0.95))
	_pause_hint.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_pause_hint.offset_left = -280
	_pause_hint.offset_right = 280
	_pause_hint.offset_top = -108
	_pause_hint.offset_bottom = -72
	_pause_hint.visible = false
	_hud_root.add_child(_pause_hint)

	# ---- start overlay ----
	var ui_layer := CanvasLayer.new()
	ui_layer.layer = 10
	add_child(ui_layer)
	_overlay = Control.new()
	_overlay.theme = _ui_theme
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui_layer.add_child(_overlay)

	# Sky and gate stay visible above a graduated, dark teal foreground.
	var gradient := Gradient.new()
	gradient.colors = PackedColorArray([Color("081d2e00"), Color("051a28f7")])
	var shade := GradientTexture2D.new()
	shade.gradient = gradient
	shade.fill_to = Vector2(0, 1)
	var scrim := TextureRect.new()
	scrim.texture = shade
	scrim.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	scrim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	scrim.anchor_top = 0.51
	_overlay.add_child(scrim)
	var panel := MarginContainer.new()
	panel.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	panel.offset_top = -198
	panel.offset_bottom = -40
	panel.offset_left = 62
	panel.offset_right = -62
	_overlay.add_child(panel)
	var columns := HBoxContainer.new()
	panel.add_child(columns)
	var headings := VBoxContainer.new()
	headings.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	headings.alignment = BoxContainer.ALIGNMENT_CENTER
	headings.add_theme_constant_override("separation", 6)
	columns.add_child(headings)
	headings.add_child(_make_label("山东省德州市   /   武城县北方街 13 号", 17, Color("efcb93"), HORIZONTAL_ALIGNMENT_LEFT))
	headings.add_child(_make_label("武城二中校园漫游", 49, Color.WHITE, HORIZONTAL_ALIGNMENT_LEFT))
	headings.add_child(_make_label("WASD 或方向键移动     鼠标转向     Shift 奔跑     Space 跳跃     Ctrl 蹲下", 17, Color("d0dfe5"), HORIZONTAL_ALIGNMENT_LEFT))
	var action := VBoxContainer.new()
	action.alignment = BoxContainer.ALIGNMENT_CENTER
	action.add_theme_constant_override("separation", 12)
	columns.add_child(action)
	var btn := Button.new()
	btn.text = "进入校园"
	btn.custom_minimum_size = Vector2(223, 58)
	btn.add_theme_font_size_override("font_size", 22)
	for key in ["font_color", "font_hover_color", "font_pressed_color"]:
		btn.add_theme_color_override(key, Color("142c38"))
	for key in ["normal", "hover", "pressed"]:
		var style := StyleBoxFlat.new()
		style.bg_color = Color("eec98f") if key == "normal" else Color("ffe3bb")
		style.set_corner_radius_all(5)
		btn.add_theme_stylebox_override(key, style)
	btn.pressed.connect(_start_game)
	action.add_child(btn)
	action.add_child(_make_label("点击锁定鼠标，按 Esc 释放", 15, Color("d0dfe5")))
	var note := _make_label("据公开资料近似复原 · 非官方测绘", 14, Color("d4dde3"))
	note.position = Vector2(62, 669)
	_overlay.add_child(note)


func _start_game() -> void:
	if _started:
		return
	_started = true
	_overlay.visible = false
	_hud_root.visible = true
	player.set_active(true)
	if not _touch:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	_pause_hint.visible = false


func _input(event: InputEvent) -> void:
	if _shot_mode or _touch:
		return
	if event is InputEventMouseButton and event.pressed:
		if not _started:
			_start_game()
		elif Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		elif event.button_index == MOUSE_BUTTON_LEFT:
			builder.interact(player)
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ESCAPE:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		elif event.keycode == KEY_ENTER and not _started:
			_start_game()
		elif event.keycode == KEY_E and _started:
			builder.interact(player)
		elif event.keycode == KEY_H and _started:
			_help_label.visible = not _help_label.visible
		elif event.keycode == KEY_F11:
			var w := get_window()
			w.mode = Window.MODE_WINDOWED if w.mode == Window.MODE_FULLSCREEN else Window.MODE_FULLSCREEN


func _physics_process(delta: float) -> void:
	if _started and not _shot_mode:
		_door_hint.text = builder.door_step(player, delta)
		if _touch and not _door_hint.text.is_empty():
			_door_hint.text = "轻触右侧开关门"
		_door_hint.visible = not _door_hint.text.is_empty()


func _process(_delta: float) -> void:
	# Concentrate the two shadow cascades on the classroom at walking height.
	var camera := get_viewport().get_camera_3d()
	if camera and not (_shot_mode and _pose in ["map", "aerial"]):
		var p := camera.global_position
		var interior := p.x > 28.5 and p.x < 83 and p.z < -211 and p.z > -219.9 and p.y < 8.1
		_sun.directional_shadow_max_distance = 25.0 if interior else 145.0
	if _shot_mode:
		return
	if _started:
		_pause_hint.visible = not _touch and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED


func _take_screenshot() -> void:
	# place the player / camera
	player.set_active(false)
	_aerial_cam = Camera3D.new()
	_aerial_cam.near = 0.32
	_aerial_cam.far = 1600.0
	add_child(_aerial_cam)
	if _pose == "map":
		_aerial_cam.projection = Camera3D.PROJECTION_ORTHOGONAL
		_aerial_cam.size = 660.0
		_aerial_cam.position = Vector3(-40, 600, -250)
		_aerial_cam.rotation_degrees = Vector3(-90, 0, 0)
	else:
		var pose: Array = POSES.get(_pose, POSES.gate)
		# Use the same camera offset for each classroom's board comparison.
		if _pose.begins_with("board") and _pose.length() > 5:
			var number := int(_pose.trim_prefix("board"))
			if builder.room_entries.has(number):
				pose = POSES.board.duplicate(true)
				for point in [pose[0],pose[1]]:
					point[0] += builder.room_entries[number].x-builder.room_entries[9].x
		_aerial_cam.fov = pose[2]
		_aerial_cam.look_at_from_position(_point(pose[0]), _point(pose[1]), Vector3.UP)
	_aerial_cam.make_current()
	if _pose in ["aerial","map"]:
		_sun.directional_shadow_max_distance = 1060.0
		_world_env.environment.fog_density = 0.00013
	for i in range(8):
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	if img == null:
		push_error("截图失败：viewport texture is null")
	else:
		var err := img.save_png(_shot_path)
		if err != OK:
			push_error("写入截图失败: %s (%s)" % [_shot_path, err])
		else:
			print("[Screenshot] saved ", _shot_path, " ", img.get_size())
	get_tree().quit()
