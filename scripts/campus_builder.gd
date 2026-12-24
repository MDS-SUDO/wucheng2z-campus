extends Node3D
## Builds the whole campus procedurally from data/campus_layout.json.
## Pixel coordinates in the JSON come from a georeferenced AMap satellite crop;
## they are converted to metres using origin_px + meters_per_pixel.

const TEX_DIR := "res://assets/textures/"
const LAYOUT_PATH := "res://data/campus_layout.json"
const BAY_WIDTH := 3.6

const STYLE_TEX := {
	"red_white": "facade_red_white.png",
	"white_pink": "facade_white_pink.png",
	"pink": "facade_pink.png",
	"cream": "facade_cream.png",
	"dorm": "facade_dorm.png",
	"concrete": "facade_concrete.png",
	"glass": "facade_glass.png",
}

const STYLE_FLOOR_H := {
	"red_white": 3.6,
	"white_pink": 3.6,
	"pink": 3.6,
	"cream": 3.0,
	"dorm": 3.3,
	"concrete": 3.4,
	"glass": 3.6,
}

var layout: Dictionary = {}
var ox := 0.0
var oy := 0.0
var metres_per_pixel := 0.4757
var _tex_cache: Dictionary = {}
var _mat_cache: Dictionary = {}
var _avoid: Array[Rect2] = []
var _pond_rect := Rect2()
var _tree_points := {"broad": [], "light": [], "willow": []}
var _campus_rect := Rect2()
var _gate_center := Vector3.ZERO
var stats := {"buildings": 0, "parts": 0, "trees": 0, "surfaces": 0, "city": 0}


func build() -> void:
	var f := FileAccess.open(LAYOUT_PATH, FileAccess.READ)
	if f == null:
		push_error("无法读取 " + LAYOUT_PATH)
		return
	var parsed = JSON.parse_string(f.get_as_text())
	if parsed == null or not (parsed is Dictionary):
		push_error("campus_layout.json 解析失败")
		return
	layout = parsed as Dictionary
	var meta: Dictionary = layout.meta
	ox = float(meta.origin_px[0])
	oy = float(meta.origin_px[1])
	metres_per_pixel = float(meta.meters_per_pixel)

	_build_ground()
	_build_surfaces()
	_build_tracks()
	_build_courts()
	_build_buildings()
	_build_city()
	_build_landmarks()
	_build_boundaries()
	_build_vegetation()
	_build_lamps()
	print("[CampusBuilder] ", stats)


# -----------------------------------------------------------------------------
# Coordinate helpers
# -----------------------------------------------------------------------------

func _px(px: float, py: float) -> Vector3:
	return Vector3((px - ox) * metres_per_pixel, 0.0, (py - oy) * metres_per_pixel)


func _px2(px: float, py: float) -> Vector2:
	return Vector2((px - ox) * metres_per_pixel, (py - oy) * metres_per_pixel)


func _px_rect(r: Array) -> Rect2:
	var x1 := (float(r[0]) - ox) * metres_per_pixel
	var z1 := (float(r[1]) - oy) * metres_per_pixel
	var x2 := (float(r[2]) - ox) * metres_per_pixel
	var z2 := (float(r[3]) - oy) * metres_per_pixel
	return Rect2(x1, z1, x2 - x1, z2 - z1)


func _surface_rect(srf: Dictionary) -> Rect2:
	if srf.has("rect_px"):
		return _px_rect(srf.rect_px)
	var r: Array = srf.world_rect
	return Rect2(float(r[0]), float(r[1]), float(r[2]) - float(r[0]), float(r[3]) - float(r[1]))


# -----------------------------------------------------------------------------
# Resources / materials
# -----------------------------------------------------------------------------

func _tex(name: String) -> Texture2D:
	if not name.contains("."):
		name += ".png"
	if not _tex_cache.has(name):
		var res = load(TEX_DIR + name)
		if res == null:
			push_warning("缺少纹理: " + name)
		_tex_cache[name] = res
	return _tex_cache[name] as Texture2D


func _plain_mat(color: Color, rough: float = 0.9, metal: float = 0.0) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = rough
	mat.metallic = metal
	return mat


func _cached_plain(key: String, color: Color, rough: float = 0.9, metal: float = 0.0) -> StandardMaterial3D:
	if not _mat_cache.has(key):
		_mat_cache[key] = _plain_mat(color, rough, metal)
	return _mat_cache[key] as StandardMaterial3D


func _facade_mat(style: String) -> StandardMaterial3D:
	var key := "facade_" + style
	if not _mat_cache.has(key):
		var mat := StandardMaterial3D.new()
		mat.albedo_texture = _tex(STYLE_TEX.get(style, "facade_concrete.png"))
		mat.roughness = 0.28 if style == "glass" else 0.82
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		_mat_cache[key] = mat
	return _mat_cache[key] as StandardMaterial3D


func _roof_mat(roof_name: String) -> StandardMaterial3D:
	var key := "roof_" + roof_name
	if not _mat_cache.has(key):
		var mat := StandardMaterial3D.new()
		mat.albedo_texture = _tex(roof_name)
		mat.roughness = 0.9
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		_mat_cache[key] = mat
	return _mat_cache[key] as StandardMaterial3D


func _gable_end_mat() -> StandardMaterial3D:
	if not _mat_cache.has("gable_end"):
		var mat := StandardMaterial3D.new()
		mat.albedo_texture = _tex("concrete_wall.png")
		mat.albedo_color = Color(0.92, 0.88, 0.80)
		mat.roughness = 0.88
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		_mat_cache["gable_end"] = mat
	return _mat_cache["gable_end"] as StandardMaterial3D


func _surface_mat(srf: Dictionary) -> Material:
	var mat := StandardMaterial3D.new()
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if srf.has("texture") and srf.texture != null and str(srf.texture) != "":
		var r := _surface_rect(srf)
		var tile := float(srf.get("tile_m", 4.0))
		mat.albedo_texture = _tex(str(srf.texture))
		mat.uv1_scale = Vector3(r.size.x / tile, r.size.y / tile, 1.0)
		mat.roughness = 0.92
	else:
		var c: Array = srf.color
		mat.albedo_color = Color(float(c[0]), float(c[1]), float(c[2]), 1.0)
		mat.roughness = 0.95
	return mat


# -----------------------------------------------------------------------------
# Low-level mesh helpers
# -----------------------------------------------------------------------------

func _add_plane(r: Rect2, y: float, mat: Material, node_name: String, cast_shadow: bool = false) -> MeshInstance3D:
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(maxf(r.size.x, 0.01), maxf(r.size.y, 0.01))
	var mi := MeshInstance3D.new()
	mi.name = node_name
	mi.mesh = mesh
	mi.material_override = mat
	mi.position = Vector3(r.position.x + r.size.x * 0.5, y, r.position.y + r.size.y * 0.5)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	return mi


func _add_box(parent: Node3D, pos: Vector3, size: Vector3, mat: Material, node_name: String = "Box", rot_y: float = 0.0) -> MeshInstance3D:
	var bm := BoxMesh.new()
	bm.size = size
	var mi := MeshInstance3D.new()
	mi.name = node_name
	mi.mesh = bm
	mi.material_override = mat
	mi.position = pos
	mi.rotation.y = rot_y
	parent.add_child(mi)
	return mi


func _collision_box(center: Vector3, size: Vector3, parent: Node3D = null) -> StaticBody3D:
	var body := StaticBody3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	var cs := CollisionShape3D.new()
	cs.shape = shape
	body.add_child(cs)
	body.position = center
	if parent != null:
		parent.add_child(body)
	else:
		add_child(body)
	return body


func _quad_indices(base: int) -> Array:
	return [base, base + 1, base + 2, base, base + 2, base + 3]


func _append_quad(verts: PackedVector3Array, normals: PackedVector3Array, uvs: PackedVector2Array, indices: PackedInt32Array,
		p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, n: Vector3,
		uv0: Vector2, uv1: Vector2, uv2: Vector2, uv3: Vector2) -> void:
	var base := verts.size()
	verts.append(p0); verts.append(p1); verts.append(p2); verts.append(p3)
	normals.append(n); normals.append(n); normals.append(n); normals.append(n)
	uvs.append(uv0); uvs.append(uv1); uvs.append(uv2); uvs.append(uv3)
	indices.append(base); indices.append(base + 1); indices.append(base + 2)
	indices.append(base); indices.append(base + 2); indices.append(base + 3)


func _make_wall_mesh(w: float, d: float, h: float, floor_h: float) -> ArrayMesh:
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	var indices := PackedInt32Array()
	var v_top := 0.0
	var v_bot := h / floor_h
	var u := func(length: float) -> float: return length / BAY_WIDTH
	# north wall (-Z)
	_append_quad(verts, normals, uvs, indices,
		Vector3(-w / 2.0, 0, -d / 2.0), Vector3(w / 2.0, 0, -d / 2.0),
		Vector3(w / 2.0, h, -d / 2.0), Vector3(-w / 2.0, h, -d / 2.0),
		Vector3(0, 0, -1),
		Vector2(0, v_bot), Vector2(u.call(w), v_bot), Vector2(u.call(w), v_top), Vector2(0, v_top))
	# south wall (+Z)
	_append_quad(verts, normals, uvs, indices,
		Vector3(-w / 2.0, 0, d / 2.0), Vector3(w / 2.0, 0, d / 2.0),
		Vector3(w / 2.0, h, d / 2.0), Vector3(-w / 2.0, h, d / 2.0),
		Vector3(0, 0, 1),
		Vector2(0, v_bot), Vector2(u.call(w), v_bot), Vector2(u.call(w), v_top), Vector2(0, v_top))
	# east wall (+X)
	_append_quad(verts, normals, uvs, indices,
		Vector3(w / 2.0, 0, -d / 2.0), Vector3(w / 2.0, 0, d / 2.0),
		Vector3(w / 2.0, h, d / 2.0), Vector3(w / 2.0, h, -d / 2.0),
		Vector3(1, 0, 0),
		Vector2(0, v_bot), Vector2(u.call(d), v_bot), Vector2(u.call(d), v_top), Vector2(0, v_top))
	# west wall (-X)
	_append_quad(verts, normals, uvs, indices,
		Vector3(-w / 2.0, 0, d / 2.0), Vector3(-w / 2.0, 0, -d / 2.0),
		Vector3(-w / 2.0, h, -d / 2.0), Vector3(-w / 2.0, h, d / 2.0),
		Vector3(-1, 0, 0),
		Vector2(0, v_bot), Vector2(u.call(d), v_bot), Vector2(u.call(d), v_top), Vector2(0, v_top))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func _make_flat_roof_mesh(w: float, d: float, h: float) -> ArrayMesh:
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	var indices := PackedInt32Array()
	var y := h + 0.035
	_append_quad(verts, normals, uvs, indices,
		Vector3(-w / 2.0, y, -d / 2.0), Vector3(w / 2.0, y, -d / 2.0),
		Vector3(w / 2.0, y, d / 2.0), Vector3(-w / 2.0, y, d / 2.0),
		Vector3(0, 1, 0),
		Vector2(0, 0), Vector2(w / 4.0, 0), Vector2(w / 4.0, d / 4.0), Vector2(0, d / 4.0))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh


func _make_gable_roof(w: float, d: float, h: float, rise: float) -> Dictionary:
	# Returns {"roof": ArrayMesh, "ends": ArrayMesh}; ridge follows the longer side.
	var roof_v := PackedVector3Array()
	var roof_n := PackedVector3Array()
	var roof_uv := PackedVector2Array()
	var roof_i := PackedInt32Array()
	var end_v := PackedVector3Array()
	var end_n := PackedVector3Array()
	var end_uv := PackedVector2Array()
	var end_i := PackedInt32Array()
	if w >= d:
		var slope_len := sqrt((d / 2.0) * (d / 2.0) + rise * rise)
		# north slope
		_append_quad(roof_v, roof_n, roof_uv, roof_i,
			Vector3(-w / 2.0, h, -d / 2.0), Vector3(w / 2.0, h, -d / 2.0),
			Vector3(w / 2.0, h + rise, 0), Vector3(-w / 2.0, h + rise, 0),
			Vector3(0, 1, 0),
			Vector2(0, 0), Vector2(w / 3.0, 0), Vector2(w / 3.0, slope_len / 3.0), Vector2(0, slope_len / 3.0))
		# south slope
		_append_quad(roof_v, roof_n, roof_uv, roof_i,
			Vector3(-w / 2.0, h, d / 2.0), Vector3(w / 2.0, h, d / 2.0),
			Vector3(w / 2.0, h + rise, 0), Vector3(-w / 2.0, h + rise, 0),
			Vector3(0, 1, 0),
			Vector2(0, slope_len / 3.0), Vector2(w / 3.0, slope_len / 3.0), Vector2(w / 3.0, 0), Vector2(0, 0))
		# gable end triangles
		for sx in [-1.0, 1.0]:
			var x: float = sx * w / 2.0
			var base := end_v.size()
			end_v.append(Vector3(x, h, -d / 2.0)); end_v.append(Vector3(x, h, d / 2.0)); end_v.append(Vector3(x, h + rise, 0))
			for k in 3:
				end_n.append(Vector3(sx, 0, 0))
			end_uv.append(Vector2(0, 0)); end_uv.append(Vector2(d / 3.0, 0)); end_uv.append(Vector2(d / 6.0, rise / 3.0))
			end_i.append(base); end_i.append(base + 1); end_i.append(base + 2)
	else:
		var slope_len := sqrt((w / 2.0) * (w / 2.0) + rise * rise)
		# west slope
		_append_quad(roof_v, roof_n, roof_uv, roof_i,
			Vector3(-w / 2.0, h, -d / 2.0), Vector3(-w / 2.0, h, d / 2.0),
			Vector3(0, h + rise, d / 2.0), Vector3(0, h + rise, -d / 2.0),
			Vector3(0, 1, 0),
			Vector2(0, 0), Vector2(d / 3.0, 0), Vector2(d / 3.0, slope_len / 3.0), Vector2(0, slope_len / 3.0))
		# east slope
		_append_quad(roof_v, roof_n, roof_uv, roof_i,
			Vector3(w / 2.0, h, -d / 2.0), Vector3(w / 2.0, h, d / 2.0),
			Vector3(0, h + rise, d / 2.0), Vector3(0, h + rise, -d / 2.0),
			Vector3(0, 1, 0),
			Vector2(0, slope_len / 3.0), Vector2(d / 3.0, slope_len / 3.0), Vector2(d / 3.0, 0), Vector2(0, 0))
		for sz in [-1.0, 1.0]:
			var z: float = sz * d / 2.0
			var base := end_v.size()
			end_v.append(Vector3(-w / 2.0, h, z)); end_v.append(Vector3(w / 2.0, h, z)); end_v.append(Vector3(0, h + rise, z))
			for k in 3:
				end_n.append(Vector3(0, 0, sz))
			end_uv.append(Vector2(0, 0)); end_uv.append(Vector2(w / 3.0, 0)); end_uv.append(Vector2(w / 6.0, rise / 3.0))
			end_i.append(base); end_i.append(base + 1); end_i.append(base + 2)

	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = roof_v
	arrays[Mesh.ARRAY_NORMAL] = roof_n
	arrays[Mesh.ARRAY_TEX_UV] = roof_uv
	arrays[Mesh.ARRAY_INDEX] = roof_i
	var rmesh := ArrayMesh.new()
	rmesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var arrays2 := []
	arrays2.resize(Mesh.ARRAY_MAX)
	arrays2[Mesh.ARRAY_VERTEX] = end_v
	arrays2[Mesh.ARRAY_NORMAL] = end_n
	arrays2[Mesh.ARRAY_TEX_UV] = end_uv
	arrays2[Mesh.ARRAY_INDEX] = end_i
	var emesh := ArrayMesh.new()
	emesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays2)
	return {"roof": rmesh, "ends": emesh}


# -----------------------------------------------------------------------------
# Ground and surfaces
# -----------------------------------------------------------------------------

func _build_ground() -> void:
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = _tex("grass.png")
	mat.uv1_scale = Vector3(360, 360, 1)
	mat.roughness = 1.0
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var mesh := PlaneMesh.new()
	mesh.size = Vector2(1800, 1800)
	var mi := MeshInstance3D.new()
	mi.name = "Ground"
	mi.mesh = mesh
	mi.material_override = mat
	mi.position = Vector3(0, 0, -240)
	add_child(mi)
	var body := StaticBody3D.new()
	body.name = "GroundCollision"
	var shape := BoxShape3D.new()
	shape.size = Vector3(1800, 0.4, 1800)
	var cs := CollisionShape3D.new()
	cs.shape = shape
	cs.position = Vector3(0, -0.2, -240)
	body.add_child(cs)
	add_child(body)


func _build_surfaces() -> void:
	for srf in layout.surfaces:
		var r := _surface_rect(srf)
		var y := float(srf.get("y", 0.02))
		_add_plane(r, y, _surface_mat(srf), "Surface_" + str(srf.name))
		_avoid.append(r.grow(0.2))
		stats.surfaces += 1
		if srf.get("parking_lines", false):
			_add_parking_lines(r, y)
		if srf.get("lane_marks", false):
			_add_lane_marks(r, y + 0.01)


func _make_quads_mesh(quads: Array, mat: Material, y: float) -> MeshInstance3D:
	# quads: Array of [Vector2(x1,z1), Vector2(x2,z2)] axis-aligned strips.
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	var indices := PackedInt32Array()
	for q in quads:
		var a: Vector2 = q[0]
		var b: Vector2 = q[1]
		var base := verts.size()
		verts.append(Vector3(a.x, y, a.y)); verts.append(Vector3(b.x, y, a.y))
		verts.append(Vector3(b.x, y, b.y)); verts.append(Vector3(a.x, y, b.y))
		for k in 4:
			normals.append(Vector3(0, 1, 0))
			uvs.append(Vector2(0, 0))
		indices.append(base); indices.append(base + 1); indices.append(base + 2)
		indices.append(base); indices.append(base + 2); indices.append(base + 3)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	return mi


func _add_parking_lines(r: Rect2, y: float) -> void:
	var quads: Array = []
	var line_w := 0.1
	var x_center := r.position.x + r.size.x * 0.5
	var slot_w := 2.8
	var z_rows := [r.position.y + 1.0, r.position.y + 12.5, r.position.y + r.size.y - 13.0, r.position.y + r.size.y - 1.0]
	# vertical bay lines in the two parking blocks
	for z0 in [z_rows[0], z_rows[2]]:
		var z1: float = float(z0) + 11.5
		var x := r.position.x + 2.0
		while x < r.end.x - 2.0:
			if absf(x - x_center) > 3.2:
				quads.append([Vector2(x, z0), Vector2(x + line_w, z1)])
			x += slot_w
	var mat := _cached_plain("marking_white", Color(0.92, 0.92, 0.88), 0.8)
	var mi := _make_quads_mesh(quads, mat, y + 0.008)
	mi.name = "ParkingLines"


func _add_lane_marks(r: Rect2, y: float) -> void:
	var quads: Array = []
	var horizontal := r.size.x >= r.size.y
	var white := _cached_plain("marking_white", Color(0.92, 0.92, 0.88), 0.8)
	var amber := _cached_plain("marking_yellow", Color(0.9, 0.75, 0.25), 0.8)
	if horizontal:
		var zc := r.position.y + r.size.y * 0.5
		var x := r.position.x + 2.0
		while x < r.end.x - 2.0:
			quads.append([Vector2(x, zc - 0.07), Vector2(minf(x + 3.0, r.end.x), zc + 0.07)])
			x += 9.0
		var ed: Array = []
		ed.append([Vector2(r.position.x, r.position.y + 0.5), Vector2(r.end.x, r.position.y + 0.62)])
		ed.append([Vector2(r.position.x, r.end.y - 0.62), Vector2(r.end.x, r.end.y - 0.5)])
		_make_quads_mesh(quads, amber, y).name = "LaneDashes"
		_make_quads_mesh(ed, white, y).name = "LaneEdges"
	else:
		var xc := r.position.x + r.size.x * 0.5
		var z := r.position.y + 2.0
		while z < r.end.y - 2.0:
			quads.append([Vector2(xc - 0.07, z), Vector2(xc + 0.07, minf(z + 3.0, r.end.y))])
			z += 9.0
		var ed: Array = []
		ed.append([Vector2(r.position.x + 0.5, r.position.y), Vector2(r.position.x + 0.62, r.end.y)])
		ed.append([Vector2(r.end.x - 0.62, r.position.y), Vector2(r.end.x - 0.5, r.end.y)])
		_make_quads_mesh(quads, amber, y).name = "LaneDashes"
		_make_quads_mesh(ed, white, y).name = "LaneEdges"


func _build_tracks() -> void:
	for t in layout.tracks:
		var c := _px(float(t.center_px[0]), float(t.center_px[1]))
		var mat := StandardMaterial3D.new()
		mat.albedo_texture = _tex("track_field.png")
		mat.roughness = 0.92
		mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		var mesh := PlaneMesh.new()
		# image is 177 m (long) x 97 m; long side maps along world Z after rotation
		mesh.size = Vector2(177.0, 97.0)
		var mi := MeshInstance3D.new()
		mi.name = "Track_" + str(t.name)
		mi.mesh = mesh
		mi.material_override = mat
		mi.position = Vector3(c.x, 0.034, c.z)
		mi.rotation.y = deg_to_rad(90.0)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		_avoid.append(Rect2(c.x - 54, c.z - 93, 108, 186))


func _build_courts() -> void:
	var cdata: Dictionary = layout.courts
	var cols: Array = cdata.cols_px
	var rows: Array = cdata.rows_px
	var size_m: Array = cdata.size_m
	var texs: Array = cdata.textures
	for ci in range(cols.size()):
		for ri in range(rows.size()):
			var center := _px(float(cols[ci]), float(rows[ri]))
			var tex_name: String = str(texs[(ci + ri) % texs.size()])
			var key := "court_" + tex_name
			if not _mat_cache.has(key):
				var m := StandardMaterial3D.new()
				m.albedo_texture = _tex(tex_name)
				m.roughness = 0.86
				m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				_mat_cache[key] = m
			var mesh := PlaneMesh.new()
			mesh.size = Vector2(float(size_m[0]), float(size_m[1]))
			var mi := MeshInstance3D.new()
			mi.name = "Court_%d_%d" % [ci, ri]
			mi.mesh = mesh
			mi.material_override = _mat_cache[key]
			mi.position = Vector3(center.x, 0.038, center.z)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
	_avoid.append(_px_rect([372, 468, 502, 1222]))


# -----------------------------------------------------------------------------
# Buildings
# -----------------------------------------------------------------------------

func _build_buildings() -> void:
	for b in layout.buildings:
		stats.buildings += 1
		for i in range(b.parts.size()):
			_add_building_part(b, b.parts[i], i)


func _add_building_part(b: Dictionary, rect_px: Array, index: int) -> void:
	var r := _px_rect(rect_px)
	var w := r.size.x
	var d := r.size.y
	if w < 0.5 or d < 0.5:
		return
	var style: String = str(b.get("style", "red_white"))
	var floors := int(b.get("floors", 5))
	var floor_h := float(b.get("floor_h", STYLE_FLOOR_H.get(style, 3.6)))
	var h := float(b.get("height_m", float(floors) * floor_h))
	var roof_name: String = str(b.get("roof", "roof_dark"))
	var gable := float(b.get("gable", 0.0))
	var center := Vector3(r.position.x + w * 0.5, 0.0, r.position.y + d * 0.5)

	var node := Node3D.new()
	node.name = "%s_%d" % [str(b.id), index]
	node.position = center
	add_child(node)

	# walls
	var wall_mi := MeshInstance3D.new()
	wall_mi.name = "Walls"
	wall_mi.mesh = _make_wall_mesh(w, d, h, floor_h)
	wall_mi.material_override = _facade_mat(style)
	node.add_child(wall_mi)

	if gable > 0.15:
		var gm := _make_gable_roof(w, d, h, gable)
		var roof_mi := MeshInstance3D.new()
		roof_mi.name = "GableRoof"
		roof_mi.mesh = gm.roof
		roof_mi.material_override = _roof_mat(roof_name)
		node.add_child(roof_mi)
		var ends_mi := MeshInstance3D.new()
		ends_mi.name = "GableEnds"
		ends_mi.mesh = gm.ends
		ends_mi.material_override = _gable_end_mat()
		node.add_child(ends_mi)
	else:
		var roof_mi := MeshInstance3D.new()
		roof_mi.name = "FlatRoof"
		roof_mi.mesh = _make_flat_roof_mesh(w, d, h)
		roof_mi.material_override = _roof_mat(roof_name)
		node.add_child(roof_mi)
		# parapet
		var trim := _cached_plain("parapet", Color(0.80, 0.78, 0.72), 0.9)
		var ph := 0.55
		var pt := 0.24
		_add_box(node, Vector3(0, h + ph * 0.5, -d * 0.5 + pt * 0.5), Vector3(w, ph, pt), trim, "ParapetN")
		_add_box(node, Vector3(0, h + ph * 0.5, d * 0.5 - pt * 0.5), Vector3(w, ph, pt), trim, "ParapetS")
		_add_box(node, Vector3(-w * 0.5 + pt * 0.5, h + ph * 0.5, 0), Vector3(pt, ph, d), trim, "ParapetW")
		_add_box(node, Vector3(w * 0.5 - pt * 0.5, h + ph * 0.5, 0), Vector3(pt, ph, d), trim, "ParapetE")

	_collision_box(center + Vector3(0, h * 0.5, 0), Vector3(w, h, d))
	_avoid.append(r.grow(0.8))
	stats.parts += 1


func _add_city_building(center_x: float, center_z: float, w: float, d: float, floors: int,
		style: String, roof: String, gable: float, floor_h: float = -1.0) -> void:
	if floor_h <= 0.0:
		floor_h = float(STYLE_FLOOR_H.get(style, 3.2))
	var h := float(floors) * floor_h
	var r := Rect2(center_x - w * 0.5, center_z - d * 0.5, w, d)
	var style_name := style if STYLE_TEX.has(style) else "concrete"
	var node := Node3D.new()
	node.position = Vector3(center_x, 0, center_z)
	add_child(node)
	var wall_mi := MeshInstance3D.new()
	wall_mi.mesh = _make_wall_mesh(w, d, h, floor_h)
	wall_mi.material_override = _facade_mat(style_name)
	node.add_child(wall_mi)
	if gable > 0.1:
		var gm := _make_gable_roof(w, d, h, gable)
		var roof_mi := MeshInstance3D.new()
		roof_mi.mesh = gm.roof
		roof_mi.material_override = _roof_mat(roof)
		node.add_child(roof_mi)
		var ends_mi := MeshInstance3D.new()
		ends_mi.mesh = gm.ends
		ends_mi.material_override = _gable_end_mat()
		node.add_child(ends_mi)
	else:
		var roof_mi := MeshInstance3D.new()
		roof_mi.mesh = _make_flat_roof_mesh(w, d, h)
		roof_mi.material_override = _roof_mat(roof)
		node.add_child(roof_mi)
	_collision_box(Vector3(center_x, h * 0.5, center_z), Vector3(w, h, d))
	stats.city += 1


func _build_city() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261222
	# North blocks (residential across the north road)
	for row_z in [-585.0, -615.0, -650.0]:
		var x := -330.0
		while x < 230.0:
			var w := rng.randf_range(34.0, 60.0)
			var d := rng.randf_range(14.0, 18.0)
			var gap := rng.randf_range(5.0, 10.0)
			if x + w > 245.0:
				break
			var floors := rng.randi_range(4, 6)
			var style := "cream" if rng.randf() < 0.65 else "dorm"
			var roof := "roof_red" if rng.randf() < 0.6 else "roof_dark"
			_add_city_building(x + w * 0.5, float(row_z), w, d, floors, style, roof, 2.2)
			x += w + gap
	# South blocks / towers
	var south_rows := [90.0, 135.0, 185.0, 245.0, 320.0, 410.0]
	for ri in range(south_rows.size()):
		var z: float = south_rows[ri]
		var x := -390.0 + rng.randf_range(0.0, 25.0)
		while x < 300.0:
			var w := rng.randf_range(26.0, 48.0)
			var d := rng.randf_range(14.0, 19.0)
			var gap := rng.randf_range(7.0, 13.0)
			if x + w > 330.0:
				break
			var floors := rng.randi_range(5, 7) if ri < 3 else rng.randi_range(10, 18)
			var style := "cream" if ri < 3 else "concrete"
			var roof := "roof_red" if rng.randf() < 0.45 else "roof_dark"
			if ri == 1 and rng.randf() < 0.25:
				_add_city_building(x + w * 0.5, z, w * 0.7, 26.0, rng.randi_range(3, 4), "concrete", "roof_blue", 0.0)
			else:
				_add_city_building(x + w * 0.5, z, w, d, floors, style, roof, 1.8 if ri < 3 else 0.0)
			x += w + gap
	# East blocks
	for col_x in [315.0, 365.0, 420.0, 480.0]:
		var z := -540.0
		while z < 40.0:
			var d := rng.randf_range(26.0, 44.0)
			var w := rng.randf_range(14.0, 18.0)
			var gap := rng.randf_range(6.0, 12.0)
			if z + d > 60.0:
				break
			var floors := rng.randi_range(4, 7) if rng.randf() < 0.8 else rng.randi_range(9, 15)
			var style := "cream" if col_x < 440.0 else "concrete"
			var roof := "roof_red" if rng.randf() < 0.35 else "roof_dark"
			_add_city_building(float(col_x), z + d * 0.5, w, d, floors, style, roof, 1.8 if floors < 8 else 0.0)
			z += d + gap
	# West side low blocks beyond the canal
	for z in [-480.0, -420.0, -350.0, -270.0, -180.0, -90.0, 0.0]:
		_add_city_building(-470.0 + rng.randf_range(-8, 8), float(z), rng.randf_range(26, 40), rng.randf_range(14, 18),
			rng.randi_range(4, 6), "cream", "roof_red" if rng.randf() < 0.5 else "roof_dark", 2.0)
	# Distant skyline towers
	var towers := [
		[-280.0, 520.0, 22.0, 26.0, 22], [-200.0, 560.0, 24.0, 22.0, 26],
		[-90.0, 600.0, 22.0, 22.0, 30], [30.0, 590.0, 24.0, 24.0, 28],
		[150.0, 620.0, 22.0, 22.0, 32], [280.0, 560.0, 24.0, 26.0, 26],
		[390.0, 480.0, 22.0, 22.0, 24], [360.0, 300.0, 24.0, 22.0, 24],
		[420.0, -80.0, 22.0, 26.0, 22], [400.0, -250.0, 24.0, 22.0, 22],
		[420.0, -470.0, 22.0, 24.0, 20], [200.0, 700.0, 26.0, 26.0, 34],
		[-120.0, 720.0, 24.0, 26.0, 30], [320.0, 760.0, 24.0, 24.0, 36],
	]
	for t in towers:
		_add_city_building(float(t[0]), float(t[1]), float(t[2]), float(t[3]), int(t[4]), "concrete", "roof_dark", 0.0, 3.1)


# -----------------------------------------------------------------------------
# Signage / landmarks
# -----------------------------------------------------------------------------

func _sign_quad(tex_name: String, center: Vector3, size: Vector2, rot_y: float = 0.0,
		parent: Node3D = null, alpha: bool = true) -> MeshInstance3D:
	var q := QuadMesh.new()
	q.size = size
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = _tex(tex_name)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if alpha:
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		mat.alpha_scissor_threshold = 0.2
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var mi := MeshInstance3D.new()
	mi.name = "Sign_" + tex_name.get_basename()
	mi.mesh = q
	mi.material_override = mat
	mi.position = center
	mi.rotation.y = rot_y
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if parent != null:
		parent.add_child(mi)
	else:
		add_child(mi)
	return mi


func _build_landmarks() -> void:
	_build_gate()
	_build_main_entrance()
	_build_glass_stair_tower()
	_build_sports_lights()
	_build_flagpole()
	_build_sculpture()
	_build_pavilions_and_pond()
	_build_grandstand()
	_build_axis_planters()
	_build_canal()
	_build_campus_signs()


func _build_main_entrance() -> void:
	# North-south axis entrance to the main building / glass hall.
	var gx := _px(803.0, 663.0).x
	var glass_south := _px(803.0, 714.0).z
	var glass_north := _px(803.0, 612.0).z
	var glass_h := 24.0
	var white := _cached_plain("entrance_white", Color(0.86, 0.84, 0.79), 0.8)
	var stone := _cached_plain("entrance_stone", Color(0.70, 0.68, 0.63), 0.85)
	var glass := _cached_plain("entrance_glass", Color(0.08, 0.13, 0.17), 0.18, 0.1)
	var dark := _cached_plain("entrance_dark", Color(0.16, 0.15, 0.14), 0.7)
	var gold := _cached_plain("entrance_gold", Color(0.78, 0.60, 0.22), 0.3, 0.6)

	# wide entrance steps
	_add_box(self, Vector3(gx, 0.09, glass_south + 3.0), Vector3(30.0, 0.18, 6.0), stone, "MainSteps1")
	_add_box(self, Vector3(gx, 0.18, glass_south + 2.1), Vector3(27.5, 0.36, 4.2), stone, "MainSteps2")
	_add_box(self, Vector3(gx, 0.27, glass_south + 1.2), Vector3(25.0, 0.54, 2.4), stone, "MainSteps3")

	# glass door wall and white portal frame
	var door := QuadMesh.new()
	door.size = Vector2(16.0, 4.6)
	var door_mat := StandardMaterial3D.new()
	door_mat.albedo_color = Color(0.07, 0.12, 0.16)
	door_mat.roughness = 0.12
	door_mat.metallic = 0.15
	var door_mi := MeshInstance3D.new()
	door_mi.mesh = door
	door_mi.material_override = door_mat
	door_mi.position = Vector3(gx, 2.65, glass_south + 0.09)
	add_child(door_mi)
	for dx in [-8.2, -4.1, 0.0, 4.1, 8.2]:
		_add_box(self, Vector3(gx + dx, 2.7, glass_south + 0.13), Vector3(0.18, 5.0, 0.10), white, "DoorMullion")
	_add_box(self, Vector3(gx, 5.2, glass_south + 0.13), Vector3(16.6, 0.22, 0.10), white, "DoorTransom")

	# cantilevered entrance canopy + columns
	_add_box(self, Vector3(gx, 5.35, glass_south + 2.4), Vector3(31.0, 0.34, 5.2), white, "MainCanopy")
	_add_box(self, Vector3(gx, 5.15, glass_south + 4.9), Vector3(31.0, 0.28, 0.28), dark, "MainCanopyEdge")
	for dx in [-14.0, -4.6, 4.6, 14.0]:
		_add_box(self, Vector3(gx + dx, 2.55, glass_south + 4.6), Vector3(0.5, 5.1, 0.5), white, "MainCanopyColumn")

	# white pilasters framing the glass hall
	var glass_west := _px(766.0, 663.0).x
	var glass_east := _px(840.0, 663.0).x
	for px in [glass_west, glass_east]:
		_add_box(self, Vector3(px, glass_h * 0.5, glass_south + 0.25), Vector3(1.5, glass_h + 0.6, 1.2), white, "GlassPilaster")
		_add_box(self, Vector3(px, glass_h * 0.5, glass_north - 0.25), Vector3(1.5, glass_h + 0.6, 1.2), white, "GlassPilasterN")
	# horizontal white band at the glass hall top
	_add_box(self, Vector3(gx, glass_h - 0.15, glass_south + 0.28), Vector3(glass_east - glass_west + 1.5, 0.55, 1.0), white, "GlassTopBand")

	# roof cupola + golden sphere
	var cupola := CylinderMesh.new()
	cupola.top_radius = 3.5
	cupola.bottom_radius = 3.9
	cupola.height = 1.4
	cupola.radial_segments = 24
	var cupola_mi := MeshInstance3D.new()
	cupola_mi.mesh = cupola
	cupola_mi.material_override = white
	cupola_mi.position = Vector3(gx, glass_h + 0.7, (glass_north + glass_south) * 0.5)
	add_child(cupola_mi)
	var dome := SphereMesh.new()
	dome.radius = 3.5
	dome.height = 1.75
	dome.is_hemisphere = true
	dome.radial_segments = 24
	dome.rings = 8
	var dome_mi := MeshInstance3D.new()
	dome_mi.mesh = dome
	dome_mi.material_override = _cached_plain("dome_metal", Color(0.62, 0.65, 0.68), 0.25, 0.75)
	dome_mi.position = Vector3(gx, glass_h + 1.35, (glass_north + glass_south) * 0.5)
	add_child(dome_mi)

	# white cornices on the long wings
	var mb: Dictionary = layout.buildings[3]
	var mr := _px_rect(mb.parts[0])
	var mh := float(mb.floors) * float(mb.floor_h)
	var zf := mr.end.y + 0.25
	if glass_west > mr.position.x:
		var lw := glass_west - mr.position.x
		_add_box(self, Vector3(mr.position.x + lw * 0.5, mh + 0.15, zf), Vector3(lw, 0.48, 0.6), white, "MainCorniceL")
	var rw := mr.end.x - glass_east
	if rw > 0.5:
		_add_box(self, Vector3(glass_east + rw * 0.5, mh + 0.15, zf), Vector3(rw, 0.48, 0.6), white, "MainCorniceR")

	# a few rooftop units
	for px in [700.0, 900.0, 955.0]:
		var rp := _px(px, 660.0)
		_add_box(self, Vector3(rp.x, mh + 1.0, rp.z), Vector3(4.5, 1.8, 3.0), dark, "RoofUnit")


func _build_gate() -> void:
	var g: Dictionary = layout.landmarks.gate
	var center := _px(float(g.center_px[0]), float(g.center_px[1]))
	_gate_center = center
	var node := Node3D.new()
	node.name = "SouthGate"
	node.position = center
	add_child(node)
	# 2025 photo evidence: light grey aluminium/stone panel gate, two tall side
	# towers, gold calligraphy, wide portal, low dark sliding fence inside.
	var stone := _cached_plain("gate_stone", Color(0.72, 0.73, 0.73), 0.78, 0.05)
	var stone_dark := _cached_plain("gate_stone_dark", Color(0.50, 0.51, 0.51), 0.85)
	var roof := _cached_plain("gate_roof", Color(0.32, 0.32, 0.31), 0.9)
	var glass := _cached_plain("gate_glass", Color(0.12, 0.21, 0.26), 0.15, 0.2)
	var opening := float(g.opening_m)
	var pillar_w := 4.6
	var pillar_x := opening * 0.5 + pillar_w * 0.5
	var pillar_h := 10.8
	var beam_h := 2.6
	var beam_y := 7.0
	var beam_w := opening + pillar_w * 2.0
	for side in [-1.0, 1.0]:
		var px: float = side * pillar_x
		_add_box(node, Vector3(px, pillar_h * 0.5, 0), Vector3(pillar_w, pillar_h, 3.8), stone, "GateTower")
		_add_box(node, Vector3(px, pillar_h + 0.14, 0), Vector3(pillar_w + 0.4, 0.28, 4.2), stone_dark, "GateTowerCap")
		# vertical panel joints on the tower front
		for zf in [1.92, -1.92]:
			for dx in [-1.15, 0.0, 1.15]:
				_add_box(node, Vector3(px + dx, pillar_h * 0.5, zf), Vector3(0.08, pillar_h - 0.5, 0.04), stone_dark, "GateTowerJoint")
		_collision_box(Vector3(px, pillar_h * 0.5, 0), Vector3(pillar_w, pillar_h, 3.8), node)
		# narrow blue notice boards at the portal base (as in the gate photo)
		_add_box(node, Vector3(px - side * 2.6, 2.3, 2.05), Vector3(0.8, 1.8, 0.08), glass, "GateNoticeBoard")
	# portal beam
	_add_box(node, Vector3(0, beam_y, 0), Vector3(beam_w, beam_h, 3.7), stone, "GateBeam")
	_add_box(node, Vector3(0, beam_y + beam_h * 0.5 + 0.12, 0), Vector3(beam_w + 0.6, 0.25, 4.1), stone_dark, "GateBeamCap")
	_add_box(node, Vector3(0, beam_y - beam_h * 0.5 - 0.08, 0), Vector3(beam_w, 0.16, 3.8), stone_dark, "GateBeamSoffit")
	# gold school name on both faces
	_sign_quad("sign_gate.png", Vector3(0, beam_y - 0.05, 1.88), Vector2(20.8, 2.6), 0.0, node, true)
	_sign_quad("sign_gate.png", Vector3(0, beam_y - 0.05, -1.88), Vector2(20.8, 2.6), PI, node, true)
	# side wings / guard rooms
	for side in [-1.0, 1.0]:
		var wing_w := 6.2
		var wing_x: float = side * (opening * 0.5 + pillar_w + wing_w * 0.5)
		_add_box(node, Vector3(wing_x, 2.1, 0), Vector3(wing_w, 4.2, 3.4), stone, "GateWing")
		_add_box(node, Vector3(wing_x, 4.33, 0), Vector3(wing_w + 0.4, 0.26, 3.8), stone_dark, "GateWingRoof")
		_collision_box(Vector3(wing_x, 2.1, 0), Vector3(wing_w, 4.2, 3.4), node)
		# windows on both faces
		for k in [-1.0, 1.0]:
			_add_box(node, Vector3(wing_x + k * 1.4, 2.7, 1.73), Vector3(1.7, 1.25, 0.06), glass, "GateWingWindowS")
			_add_box(node, Vector3(wing_x + k * 1.4, 2.7, -1.73), Vector3(1.7, 1.25, 0.06), glass, "GateWingWindowN")
		# guard booth door
		_add_box(node, Vector3(wing_x + side * 2.0, 1.3, 1.73), Vector3(1.0, 2.2, 0.06), stone_dark, "GateBoothDoor")

	# low sliding metal fence inside the portal (central passage left open)
	var fence_mat := StandardMaterial3D.new()
	fence_mat.albedo_texture = _tex("fence.png")
	fence_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	fence_mat.alpha_scissor_threshold = 0.35
	fence_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	fence_mat.uv1_scale = Vector3(2.6, 1.3, 1.0)
	fence_mat.roughness = 0.65
	for side in [-1.0, 1.0]:
		var panel_w := 6.4
		var panel_x: float = side * (4.1 + panel_w * 0.5)
		var q := QuadMesh.new()
		q.size = Vector2(panel_w, 2.0)
		var pmi := MeshInstance3D.new()
		pmi.mesh = q
		pmi.material_override = fence_mat
		pmi.position = Vector3(panel_x, 1.05, -0.3)
		pmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(pmi)
		_collision_box(Vector3(panel_x, 1.05, -0.3), Vector3(panel_w, 2.0, 0.2), node)
	# low stone kerb / pavement strip at the gate front
	_add_box(node, Vector3(0, 0.06, 3.4), Vector3(48.0, 0.12, 2.2), stone_dark, "GateApron")


func _build_glass_stair_tower() -> void:
	# Curved blue-green glass stair tower with vertical gold "教学楼" (2026 evidence).
	var p := _px(728.0, 1004.0)
	var node := Node3D.new()
	node.name = "TeachingGlassTower"
	node.position = p
	add_child(node)
	var tower := CylinderMesh.new()
	tower.top_radius = 3.6; tower.bottom_radius = 3.6; tower.height = 18.4; tower.radial_segments = 24
	var mi := MeshInstance3D.new()
	mi.mesh = tower
	mi.material_override = _facade_mat("glass")
	mi.position.y = 9.2
	node.add_child(mi)
	var white := _cached_plain("entrance_white", Color(0.86, 0.84, 0.79), 0.8)
	var pink := _cached_plain("tower_base", Color(0.76, 0.42, 0.38), 0.82)
	var top_cap := CylinderMesh.new()
	top_cap.top_radius = 3.9; top_cap.bottom_radius = 3.9; top_cap.height = 0.45; top_cap.radial_segments = 24
	var cap_mi := MeshInstance3D.new()
	cap_mi.mesh = top_cap
	cap_mi.material_override = white
	cap_mi.position.y = 18.55
	node.add_child(cap_mi)
	var base := CylinderMesh.new()
	base.top_radius = 3.72; base.bottom_radius = 3.72; base.height = 2.6; base.radial_segments = 24
	var base_mi := MeshInstance3D.new()
	base_mi.mesh = base
	base_mi.material_override = pink
	base_mi.position.y = 1.3
	node.add_child(base_mi)
	_sign_quad("sign_jiaoxue.png", Vector3(0.0, 12.2, 3.62), Vector2(2.1, 8.4), 0.0, node)


func _build_sports_lights() -> void:
	var concrete := _cached_plain("light_pole", Color(0.72, 0.74, 0.75), 0.5, 0.3)
	var lamp_mat := _cached_plain("light_head", Color(0.86, 0.86, 0.84), 0.4, 0.2)
	for px in [[82.0, 470.0], [372.0, 470.0], [82.0, 1210.0], [372.0, 1210.0]]:
		var p := _px(float(px[0]), float(px[1]))
		var pole := CylinderMesh.new()
		pole.top_radius = 0.16; pole.bottom_radius = 0.28; pole.height = 20.0; pole.radial_segments = 8
		var pmi := MeshInstance3D.new()
		pmi.mesh = pole
		pmi.material_override = concrete
		pmi.position = Vector3(p.x, 10.0, p.z)
		add_child(pmi)
		_add_box(self, Vector3(p.x, 20.0, p.z), Vector3(4.2, 1.1, 0.5), lamp_mat, "SportsLightHead")
		_add_box(self, Vector3(p.x, 19.6, p.z), Vector3(3.6, 0.5, 0.8), concrete, "SportsLightArm")


func _build_flagpole() -> void:
	var f: Dictionary = layout.landmarks.flagpole
	var p := _px(float(f.px[0]), float(f.px[1]))
	var node := Node3D.new()
	node.name = "Flagpole"
	node.position = p
	add_child(node)
	var stone := _cached_plain("gate_stone", Color(0.80, 0.77, 0.69), 0.86)
	_add_box(node, Vector3(0, 0.25, 0), Vector3(1.6, 0.5, 1.6), stone, "FlagBase")
	var pole_mesh := CylinderMesh.new()
	pole_mesh.top_radius = 0.07
	pole_mesh.bottom_radius = 0.12
	pole_mesh.height = float(f.height_m)
	pole_mesh.radial_segments = 8
	var pole := MeshInstance3D.new()
	pole.mesh = pole_mesh
	pole.material_override = _cached_plain("flagpole", Color(0.80, 0.82, 0.84), 0.35)
	pole.position.y = float(f.height_m) * 0.5 + 0.5
	node.add_child(pole)
	var flag := QuadMesh.new()
	flag.size = Vector2(2.6, 1.7)
	var fmat := StandardMaterial3D.new()
	fmat.albedo_texture = _tex("flag.png")
	fmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	fmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var flag_mi := MeshInstance3D.new()
	flag_mi.mesh = flag
	flag_mi.material_override = fmat
	flag_mi.position = Vector3(1.32, float(f.height_m) - 2.0, 0)
	flag_mi.rotation.y = deg_to_rad(25.0)
	node.add_child(flag_mi)
	_collision_box(Vector3(p.x, 0.35, p.z), Vector3(1.6, 0.7, 1.6))


func _build_sculpture() -> void:
	# 2025 gate photo: white standing figure in front of a beige stone "品"
	# frame sculpture, on a three-tier circular flower-bed base.
	var sc: Dictionary = layout.landmarks.sculpture
	var p := _px(float(sc.px[0]), float(sc.px[1]))
	var node := Node3D.new()
	node.name = "GateSculpture"
	node.position = p
	add_child(node)
	var stone := _cached_plain("sculpture_stone", Color(0.80, 0.76, 0.65), 0.84)
	var stone_dark := _cached_plain("sculpture_stone_dark", Color(0.66, 0.63, 0.55), 0.88)
	var white := _cached_plain("statue_white", Color(0.93, 0.93, 0.90), 0.72)
	var hedge := _cached_plain("hedge_plain", Color(0.18, 0.33, 0.15), 0.95)
	var tier_y := 0.0
	for radii in [[4.9, 0.36], [4.2, 0.34], [3.5, 0.34]]:
		var c := CylinderMesh.new()
		c.top_radius = float(radii[0])
		c.bottom_radius = float(radii[0]) + 0.08
		c.height = float(radii[1])
		c.radial_segments = 32
		var mi := MeshInstance3D.new()
		mi.mesh = c
		mi.material_override = stone if tier_y < 0.5 else stone_dark
		mi.position.y = tier_y + float(radii[1]) * 0.5
		node.add_child(mi)
		tier_y += float(radii[1])
	# low clipped hedge ring on the top tier
	var ring := CylinderMesh.new()
	ring.top_radius = 3.2
	ring.bottom_radius = 3.2
	ring.height = 0.38
	ring.radial_segments = 32
	var ring_mi := MeshInstance3D.new()
	ring_mi.mesh = ring
	ring_mi.material_override = hedge
	ring_mi.position.y = tier_y + 0.19
	node.add_child(ring_mi)
	# stone "品" frames behind the figure
	var frames := [[-1.7, tier_y + 1.05, 2.0], [1.7, tier_y + 1.05, 2.0], [0.0, tier_y + 3.05, 2.0]]
	for f in frames:
		var fx: float = float(f[0])
		var fy: float = float(f[1])
		var fl: float = float(f[2])
		var ft := 0.40
		var fd := 0.55
		_add_box(node, Vector3(fx, fy + fl * 0.5 - ft * 0.5, -0.15), Vector3(fl, ft, fd), stone, "PinTop")
		_add_box(node, Vector3(fx, fy - fl * 0.5 + ft * 0.5, -0.15), Vector3(fl, ft, fd), stone, "PinBottom")
		_add_box(node, Vector3(fx - fl * 0.5 + ft * 0.5, fy, -0.15), Vector3(ft, fl - 2.0 * ft, fd), stone, "PinLeft")
		_add_box(node, Vector3(fx + fl * 0.5 - ft * 0.5, fy, -0.15), Vector3(ft, fl - 2.0 * ft, fd), stone, "PinRight")
	# white standing figure on a low pedestal, slightly in front of the frames
	var sx := 0.0
	var sz := 1.15
	_add_box(node, Vector3(sx, tier_y + 0.24, sz), Vector3(1.25, 0.48, 1.25), stone_dark, "StatuePedestal")
	var base_y := tier_y + 0.48
	var skirt := CylinderMesh.new()
	skirt.top_radius = 0.22; skirt.bottom_radius = 0.52; skirt.height = 1.12; skirt.radial_segments = 16
	var skirt_mi := MeshInstance3D.new()
	skirt_mi.mesh = skirt
	skirt_mi.material_override = white
	skirt_mi.position = Vector3(sx, base_y + 0.56, sz)
	node.add_child(skirt_mi)
	var torso := CylinderMesh.new()
	torso.top_radius = 0.22; torso.bottom_radius = 0.30; torso.height = 0.72; torso.radial_segments = 14
	var torso_mi := MeshInstance3D.new()
	torso_mi.mesh = torso
	torso_mi.material_override = white
	torso_mi.position = Vector3(sx, base_y + 1.48, sz)
	node.add_child(torso_mi)
	var head := SphereMesh.new()
	head.radius = 0.21; head.height = 0.44; head.radial_segments = 16; head.rings = 8
	var head_mi := MeshInstance3D.new()
	head_mi.mesh = head
	head_mi.material_override = white
	head_mi.position = Vector3(sx, base_y + 2.03, sz)
	node.add_child(head_mi)
	# right arm raised, left arm down
	for arm in [[0.34, base_y + 1.83, 0.34, -0.55, 0.92], [-0.32, base_y + 1.35, 0.20, 0.16, 0.72]]:
		var ac := CylinderMesh.new()
		ac.top_radius = 0.065; ac.bottom_radius = 0.08; ac.height = float(arm[4]); ac.radial_segments = 8
		var ami := MeshInstance3D.new()
		ami.mesh = ac
		ami.material_override = white
		ami.position = Vector3(float(arm[0]), float(arm[1]), sz)
		ami.rotation.z = float(arm[3])
		node.add_child(ami)
	# collision footprint (planter)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 4.9
	shape.height = 1.15
	cs.shape = shape
	body.add_child(cs)
	body.position.y = 0.57
	node.add_child(body)


func _build_pavilions_and_pond() -> void:
	var pond: Dictionary = layout.landmarks.pond
	var pc := _px(float(pond.px[0]), float(pond.px[1]))
	var psize: Array = pond.size_m
	var pond_node := Node3D.new()
	pond_node.name = "Pond"
	pond_node.position = pc
	add_child(pond_node)
	var rim := CylinderMesh.new()
	rim.top_radius = 1.0; rim.bottom_radius = 1.0; rim.height = 0.18; rim.radial_segments = 40
	var rim_mat := _cached_plain("pond_rim", Color(0.36, 0.36, 0.34), 0.9)
	var rim_mi := MeshInstance3D.new()
	rim_mi.mesh = rim
	rim_mi.material_override = rim_mat
	rim_mi.position.y = 0.05
	rim_mi.scale = Vector3(float(psize[0]) * 0.5 + 0.9, 1.0, float(psize[1]) * 0.5 + 0.9)
	pond_node.add_child(rim_mi)
	var water := CylinderMesh.new()
	water.top_radius = 1.0; water.bottom_radius = 1.0; water.height = 0.12; water.radial_segments = 40
	var wmat := StandardMaterial3D.new()
	wmat.albedo_texture = _tex("water.png")
	wmat.albedo_color = Color(0.70, 0.88, 0.86, 1.0)
	wmat.roughness = 0.08
	wmat.metallic = 0.15
	wmat.uv1_scale = Vector3(6, 3, 1)
	var water_mi := MeshInstance3D.new()
	water_mi.mesh = water
	water_mi.material_override = wmat
	water_mi.position.y = 0.13
	water_mi.scale = Vector3(float(psize[0]) * 0.5, 1.0, float(psize[1]) * 0.5)
	water_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pond_node.add_child(water_mi)
	_pond_rect = Rect2(pc.x - float(psize[0]) * 0.5 - 1.0, pc.z - float(psize[1]) * 0.5 - 1.0,
		float(psize[0]) + 2.0, float(psize[1]) + 2.0)
	for pav in layout.landmarks.pavilions:
		_add_pavilion(pav)


func _add_pavilion(pav: Dictionary) -> void:
	var p := _px(float(pav.px[0]), float(pav.px[1]))
	var size := float(pav.get("size_m", 4.2))
	var node := Node3D.new()
	node.name = "Pavilion"
	node.position = p
	add_child(node)
	var stone := _cached_plain("pavilion_stone", Color(0.62, 0.60, 0.55), 0.88)
	var wood := _cached_plain("pavilion_wood", Color(0.42, 0.12, 0.08), 0.75)
	var roof := _cached_plain("pavilion_roof", Color(0.24, 0.10, 0.07), 0.8)
	var gold := _cached_plain("pavilion_gold", Color(0.80, 0.62, 0.22), 0.35, 0.5)
	var base := CylinderMesh.new()
	base.top_radius = size * 0.52; base.bottom_radius = size * 0.56; base.height = 0.45; base.radial_segments = 6
	var base_mi := MeshInstance3D.new()
	base_mi.mesh = base
	base_mi.material_override = stone
	base_mi.position.y = 0.22
	node.add_child(base_mi)
	for k in range(6):
		var ang := TAU * float(k) / 6.0
		var cx := cos(ang) * size * 0.36
		var cz := sin(ang) * size * 0.36
		_add_box(node, Vector3(cx, 1.95, cz), Vector3(0.22, 3.0, 0.22), wood, "PavilionColumn")
	var roof1 := CylinderMesh.new()
	roof1.top_radius = 0.08; roof1.bottom_radius = size * 0.78; roof1.height = size * 0.52; roof1.radial_segments = 6
	var r1 := MeshInstance3D.new()
	r1.mesh = roof1
	r1.material_override = roof
	r1.position.y = 3.45 + size * 0.26
	node.add_child(r1)
	var roof2 := CylinderMesh.new()
	roof2.top_radius = 0.05; roof2.bottom_radius = size * 0.42; roof2.height = size * 0.32; roof2.radial_segments = 6
	var r2 := MeshInstance3D.new()
	r2.mesh = roof2
	r2.material_override = roof
	r2.position.y = 3.45 + size * 0.52 + size * 0.16
	node.add_child(r2)
	var finial := SphereMesh.new()
	finial.radius = 0.15; finial.height = 0.34
	var fmi := MeshInstance3D.new()
	fmi.mesh = finial
	fmi.material_override = gold
	fmi.position.y = 3.45 + size * 0.52 + size * 0.32 + 0.16
	node.add_child(fmi)
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = size * 0.5
	shape.height = 0.6
	cs.shape = shape
	body.add_child(cs)
	body.position.y = 0.3
	node.add_child(body)


func _build_grandstand() -> void:
	var gs: Dictionary = layout.landmarks.grandstand
	var p := _px(float(gs.px[0]), float(gs.px[1]))
	var node := Node3D.new()
	node.name = "Grandstand"
	node.position = p
	add_child(node)
	var concrete := _cached_plain("stand_concrete", Color(0.60, 0.60, 0.58), 0.92)
	var roof := _cached_plain("stand_roof", Color(0.88, 0.89, 0.88), 0.7)
	var cols := [Color(0.14, 0.34, 0.62), Color(0.78, 0.34, 0.12), Color(0.16, 0.44, 0.62)]
	var length := float(gs.size_m[1])
	var depth := float(gs.size_m[0])
	var n := 6
	var step_d := depth / float(n)
	for i in range(n):
		var row_h := 0.6 * float(i + 1)
		var x := depth * 0.5 - step_d * (float(i) + 0.5)
		var mat := _plain_mat(cols[i % cols.size()], 0.8)
		_add_box(node, Vector3(x, row_h * 0.5, 0), Vector3(step_d + 0.03, row_h, length), mat, "StandTier")
		_add_box(node, Vector3(x, row_h + 0.04, 0), Vector3(step_d - 0.08, 0.08, length - 0.1), concrete, "StandStep")
	# canopy
	var roof_y := float(gs.get("height_m", 7.5))
	_add_box(node, Vector3(-0.4, roof_y, 0), Vector3(depth + 3.0, 0.32, length + 2.0), roof, "StandCanopy")
	for z in [-length * 0.5 + 2.0, 0.0, length * 0.5 - 2.0]:
		_add_box(node, Vector3(-depth * 0.5 - 0.4, roof_y * 0.5, z), Vector3(0.3, roof_y, 0.3), concrete, "StandColumn")
		_add_box(node, Vector3(depth * 0.5 + 0.9, roof_y * 0.5 - 0.3, z), Vector3(0.22, roof_y - 0.6, 0.22), concrete, "StandColumn")
	# back wall
	_add_box(node, Vector3(-depth * 0.5 - 0.2, 1.8, 0), Vector3(0.35, 3.6, length), concrete, "StandBackWall")
	_collision_box(Vector3(p.x, 1.8, p.z), Vector3(depth, 3.6, length))


func _build_axis_planters() -> void:
	var ap: Dictionary = layout.landmarks.axis_planters
	var x := float(ap.x_px)
	var y := float(ap.y0)
	var step := float(ap.spacing_px)
	var size_m: Array = ap.size_m
	var stone := _cached_plain("planter_stone", Color(0.66, 0.64, 0.58), 0.9)
	var hedge := _cached_plain("hedge_plain", Color(0.18, 0.33, 0.15), 0.95)
	while y <= float(ap.y1):
		var c := _px(x, y)
		_add_box(self, Vector3(c.x, 0.16, c.z), Vector3(float(size_m[0]) + 0.5, 0.32, float(size_m[1]) + 0.5), stone, "PlanterRim")
		_add_box(self, Vector3(c.x, 0.42, c.z), Vector3(float(size_m[0]), 0.75, float(size_m[1])), hedge, "PlanterHedge")
		_avoid.append(Rect2(c.x - 4, c.z - 3, 8, 6))
		y += step


func _build_canal() -> void:
	var c: Dictionary = layout.landmarks.canal
	var r: Array = c.world_rect
	var rect := Rect2(float(r[0]), float(r[1]), float(r[2]) - float(r[0]), float(r[3]) - float(r[1]))
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = _tex("water.png")
	mat.albedo_color = Color(0.62, 0.80, 0.78, 1.0)
	mat.uv1_scale = Vector3(rect.size.x / 8.0, rect.size.y / 8.0, 1.0)
	mat.roughness = 0.08
	mat.metallic = 0.10
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	_add_plane(rect, 0.008, mat, "CanalWater")
	_avoid.append(rect.grow(1.0))


func _build_campus_signs() -> void:
	# Vertical gold "综合楼" on the central glass hall (2025 gate photo evidence).
	var gx := _px(803.0, 663.0).x
	var z_face := _px(803.0, 714.0).z + 0.14
	_sign_quad("sign_zonghe.png", Vector3(gx, 14.2, z_face), Vector2(3.0, 11.6), 0.0)
	# Gym sign on south face
	for b in layout.buildings:
		if str(b.id) == "gym":
			var gr := _px_rect(b.parts[0])
			var gh := float(b.get("height_m", 12.0))
			var gz := gr.end.y + 0.07
			_sign_quad("sign_gym.png", Vector3((gr.position.x + gr.end.x) * 0.5, gh - 2.2, gz), Vector2(14.0, 3.5), 0.0)


# -----------------------------------------------------------------------------
# Boundary wall + fence
# -----------------------------------------------------------------------------

func _build_boundaries() -> void:
	var b: Array = layout.meta.campus_bounds_px
	_campus_rect = _px_rect(b)
	var gate := _gate_center
	var gap := 24.4
	var z_south := gate.z
	var x1 := _campus_rect.position.x
	var x2 := _campus_rect.end.x
	var z1 := _campus_rect.position.y
	# south boundary (left and right of the gate)
	_add_boundary_segment(Vector2(x1, z_south), Vector2(gate.x - gap, z_south))
	_add_boundary_segment(Vector2(gate.x + gap, z_south), Vector2(x2, z_south))
	# west / east / north
	_add_boundary_segment(Vector2(x1, z1), Vector2(x1, z_south))
	_add_boundary_segment(Vector2(x2, z1), Vector2(x2, z_south))
	_add_boundary_segment(Vector2(x1, z1), Vector2(x2, z1))


func _add_boundary_segment(a: Vector2, b: Vector2) -> void:
	var length := a.distance_to(b)
	if length < 0.5:
		return
	var mid := (a + b) * 0.5
	var horizontal := absf(b.x - a.x) >= absf(b.y - a.y)
	var node := Node3D.new()
	node.name = "Boundary"
	node.position = Vector3(mid.x, 0, mid.y)
	add_child(node)
	var base_mat := _cached_plain("wall_beige", Color(0.72, 0.69, 0.62), 0.92)
	var pillar_mat := _cached_plain("wall_pillar", Color(0.62, 0.58, 0.50), 0.92)
	var fence_mat := StandardMaterial3D.new()
	fence_mat.albedo_texture = _tex("fence.png")
	fence_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	fence_mat.alpha_scissor_threshold = 0.35
	fence_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	fence_mat.uv1_scale = Vector3(length / 2.4, 1.0, 1.0)
	fence_mat.roughness = 0.7
	fence_mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if horizontal:
		_add_box(node, Vector3(0, 0.4, 0), Vector3(length, 0.8, 0.35), base_mat, "WallBase")
		var q := QuadMesh.new()
		q.size = Vector2(length, 1.6)
		var fence := MeshInstance3D.new()
		fence.mesh = q
		fence.material_override = fence_mat
		fence.position.y = 0.8 + 0.8
		fence.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(fence)
		_collision_box(Vector3(mid.x, 1.4, mid.y), Vector3(length, 2.8, 0.35))
	else:
		_add_box(node, Vector3(0, 0.4, 0), Vector3(0.35, 0.8, length), base_mat, "WallBase")
		var q := QuadMesh.new()
		q.size = Vector2(length, 1.6)
		var fence := MeshInstance3D.new()
		fence.mesh = q
		fence.material_override = fence_mat
		fence.position.y = 0.8 + 0.8
		fence.rotation.y = PI * 0.5
		fence.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(fence)
		_collision_box(Vector3(mid.x, 1.4, mid.y), Vector3(0.35, 2.8, length))
	# pillars as one MultiMesh for this segment
	var count := int(length / 7.0) + 1
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var pm := BoxMesh.new()
	pm.size = Vector3(0.5, 2.5, 0.5)
	mm.mesh = pm
	mm.instance_count = count
	for i in range(count):
		var t := (float(i) / float(max(1, count - 1))) if count > 1 else 0.0
		var pos := a.lerp(b, t)
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(pos.x, 1.25, pos.y)))
	var mmi := MultiMeshInstance3D.new()
	mmi.name = "BoundaryPillars"
	mmi.multimesh = mm
	mmi.material_override = pillar_mat
	add_child(mmi)


# -----------------------------------------------------------------------------
# Vegetation
# -----------------------------------------------------------------------------

func _is_blocked(p: Vector2) -> bool:
	for r in _avoid:
		if r.has_point(p):
			return true
	if _pond_rect.size.x > 0.1 and _pond_rect.has_point(p):
		return true
	return false


func _add_tree_point(pos: Vector3, type: String, rng: RandomNumberGenerator) -> void:
	if not _tree_points.has(type):
		type = "broad"
	var bucket: Array = _tree_points[type]
	var base_scale := {"broad": 8.6, "light": 7.6, "willow": 7.4}
	bucket.append({
		"pos": pos,
		"scale": float(base_scale.get(type, 8.0)) * rng.randf_range(0.82, 1.22),
		"rot": rng.randf_range(0.0, TAU),
	})


func _build_vegetation() -> void:
	# scatter inside green zones
	for z in layout.green_zones:
		var r := _px_rect(z.rect_px)
		var rng := RandomNumberGenerator.new()
		rng.seed = int(z.seed)
		var want := int(z.count)
		var placed := 0
		var tries := 0
		while placed < want and tries < want * 40:
			tries += 1
			var x := rng.randf_range(r.position.x, r.end.x)
			var zz := rng.randf_range(r.position.y, r.end.y)
			if _is_blocked(Vector2(x, zz)):
				continue
			_add_tree_point(Vector3(x, 0, zz), str(z.type), rng)
			placed += 1
	# tree rows
	for row in layout.tree_rows:
		var rng := RandomNumberGenerator.new()
		rng.seed = int(row.get("y_px", row.get("y0", 0))) * 31 + int(row.get("x_px", row.get("x0", 0))) * 17
		if row.has("x_px"):
			var y := float(row.y0)
			while y <= float(row.y1):
				var jitter := rng.randf_range(-float(row.jitter_px), float(row.jitter_px))
				var p := _px(float(row.x_px) + jitter, y)
				if not _is_blocked(Vector2(p.x, p.z)):
					_add_tree_point(p, str(row.type), rng)
				y += float(row.spacing_px)
		else:
			var x := float(row.x0)
			while x <= float(row.x1):
				var jitter := rng.randf_range(-float(row.jitter_px), float(row.jitter_px))
				var p := _px(x, float(row.y_px) + jitter)
				if not _is_blocked(Vector2(p.x, p.z)):
					_add_tree_point(p, str(row.type), rng)
				x += float(row.spacing_px)
	# willows around the pond
	var pond: Dictionary = layout.landmarks.pond
	var pc := _px(float(pond.px[0]), float(pond.px[1]))
	var psize: Array = pond.size_m
	var rng := RandomNumberGenerator.new()
	rng.seed = 777
	for k in range(7):
		var ang := TAU * float(k) / 7.0 + 0.3
		var p := Vector3(pc.x + cos(ang) * (float(psize[0]) * 0.5 + 3.0), 0, pc.z + sin(ang) * (float(psize[1]) * 0.5 + 2.5))
		if not _is_blocked(Vector2(p.x, p.z)):
			_add_tree_point(p, "willow", rng)
	# trees along the canal, west bank and inside campus
	var z := -545.0
	while z < 55.0:
		var p := Vector3(-370.0, 0, z)
		if not _is_blocked(Vector2(p.x, p.z)):
			_add_tree_point(p, "broad" if rng.randf() < 0.6 else "light", rng)
		z += 13.0
	# road side trees outside the south road
	var x := -380.0
	while x < 380.0:
		for zz in [78.0, 84.0]:
			var p := Vector3(x + rng.randf_range(-2, 2), 0, zz)
			_add_tree_point(p, "light", rng)
		x += 17.0
	# build MultiMeshes
	for type in ["broad", "light", "willow"]:
		var bucket: Array = _tree_points[type]
		if bucket.is_empty():
			continue
		var leaf_name := "leaf_broad.png"
		if type == "light":
			leaf_name = "leaf_light.png"
		elif type == "willow":
			leaf_name = "leaf_willow.png"
		var mesh := _make_tree_mesh(leaf_name)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = mesh
		mm.instance_count = bucket.size()
		for i in range(bucket.size()):
			var item: Dictionary = bucket[i]
			var sc: float = float(item.scale)
			var basis := Basis(Vector3.UP, float(item.rot)).scaled(Vector3(sc * 0.95, sc, sc * 0.95))
			mm.set_instance_transform(i, Transform3D(basis, item.pos))
		var mmi := MultiMeshInstance3D.new()
		mmi.name = "Trees_" + type
		mmi.multimesh = mm
		add_child(mmi)
		stats.trees += bucket.size()


func _make_tree_mesh(leaf_tex_name: String) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	# trunk: 6-sided tapered prism in unit tree-height space
	var tv := PackedVector3Array()
	var tn := PackedVector3Array()
	var tuv := PackedVector2Array()
	var ti := PackedInt32Array()
	var sides := 6
	var rb := 0.035
	var rt := 0.018
	var th := 0.42
	for s in range(sides):
		var a0 := TAU * float(s) / float(sides)
		var a1 := TAU * float(s + 1) / float(sides)
		var x0 := cos(a0)
		var z0 := sin(a0)
		var x1 := cos(a1)
		var z1 := sin(a1)
		var base := tv.size()
		tv.append(Vector3(x0 * rb, 0, z0 * rb)); tv.append(Vector3(x1 * rb, 0, z1 * rb))
		tv.append(Vector3(x1 * rt, th, z1 * rt)); tv.append(Vector3(x0 * rt, th, z0 * rt))
		for k in 4:
			tn.append(Vector3(x0, 0, z0).normalized())
			tuv.append(Vector2(0, 0))
		ti.append(base); ti.append(base + 1); ti.append(base + 2)
		ti.append(base); ti.append(base + 2); ti.append(base + 3)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = tv
	arrays[Mesh.ARRAY_NORMAL] = tn
	arrays[Mesh.ARRAY_TEX_UV] = tuv
	arrays[Mesh.ARRAY_INDEX] = ti
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var bark := StandardMaterial3D.new()
	bark.albedo_texture = _tex("bark.png")
	bark.uv1_scale = Vector3(2, 2, 1)
	bark.roughness = 1.0
	mesh.surface_set_material(0, bark)
	# canopy: three crossed vertical cards
	var lv := PackedVector3Array()
	var ln := PackedVector3Array()
	var luv := PackedVector2Array()
	var li := PackedInt32Array()
	for k in range(3):
		var ang := PI * float(k) / 3.0
		var dir := Vector3(cos(ang), 0, sin(ang))
		var half := 0.5
		var base := lv.size()
		var p0 := dir * -half + Vector3(0, 0.24, 0)
		var p1 := dir * half + Vector3(0, 0.24, 0)
		var p2 := dir * half + Vector3(0, 1.02, 0)
		var p3 := dir * -half + Vector3(0, 1.02, 0)
		lv.append(p0); lv.append(p1); lv.append(p2); lv.append(p3)
		for j in 4:
			ln.append(Vector3(0, 1, 0))
		luv.append(Vector2(0, 1)); luv.append(Vector2(1, 1)); luv.append(Vector2(1, 0)); luv.append(Vector2(0, 0))
		li.append(base); li.append(base + 1); li.append(base + 2)
		li.append(base); li.append(base + 2); li.append(base + 3)
	var larr := []
	larr.resize(Mesh.ARRAY_MAX)
	larr[Mesh.ARRAY_VERTEX] = lv
	larr[Mesh.ARRAY_NORMAL] = ln
	larr[Mesh.ARRAY_TEX_UV] = luv
	larr[Mesh.ARRAY_INDEX] = li
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, larr)
	var leaf := StandardMaterial3D.new()
	leaf.albedo_texture = _tex(leaf_tex_name)
	leaf.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	leaf.alpha_scissor_threshold = 0.42
	leaf.cull_mode = BaseMaterial3D.CULL_DISABLED
	leaf.roughness = 1.0
	leaf.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	mesh.surface_set_material(1, leaf)
	return mesh


func _build_lamps() -> void:
	var points: Array = []
	# main axis lamps, alternating sides
	for y in range(840, 1290, 62):
		points.append(_px(712.0, float(y)))
		points.append(_px(816.0, float(y)))
	# a few around the plaza and the gym
	for px in [[640, 705], [890, 705], [640, 790], [890, 790], [560, 1310], [970, 1310], [90, 430], [1300, 430]]:
		points.append(_px(float(px[0]), float(px[1])))
	if points.is_empty():
		return
	var pole_mesh := CylinderMesh.new()
	pole_mesh.top_radius = 0.06
	pole_mesh.bottom_radius = 0.09
	pole_mesh.height = 5.8
	pole_mesh.radial_segments = 6
	var pole_mat := _cached_plain("lamp_pole", Color(0.20, 0.22, 0.24), 0.5, 0.3)
	var pm := MultiMesh.new()
	pm.transform_format = MultiMesh.TRANSFORM_3D
	pm.mesh = pole_mesh
	pm.instance_count = points.size()
	for i in range(points.size()):
		var p: Vector3 = points[i]
		pm.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(p.x, 2.9, p.z)))
	var pmmi := MultiMeshInstance3D.new()
	pmmi.name = "LampPoles"
	pmmi.multimesh = pm
	pmmi.material_override = pole_mat
	add_child(pmmi)
	var lamp_mesh := SphereMesh.new()
	lamp_mesh.radius = 0.18
	lamp_mesh.height = 0.4
	lamp_mesh.radial_segments = 8
	lamp_mesh.rings = 4
	var lamp_mat := StandardMaterial3D.new()
	lamp_mat.albedo_color = Color(1.0, 0.95, 0.82)
	lamp_mat.emission_enabled = true
	lamp_mat.emission = Color(1.0, 0.78, 0.42)
	lamp_mat.emission_energy_multiplier = 0.8
	lamp_mat.roughness = 0.3
	var lm := MultiMesh.new()
	lm.transform_format = MultiMesh.TRANSFORM_3D
	lm.mesh = lamp_mesh
	lm.instance_count = points.size()
	for i in range(points.size()):
		var p: Vector3 = points[i]
		lm.set_instance_transform(i, Transform3D(Basis.IDENTITY, Vector3(p.x, 5.85, p.z)))
	var lmmi := MultiMeshInstance3D.new()
	lmmi.name = "LampHeads"
	lmmi.multimesh = lm
	lmmi.material_override = lamp_mat
	add_child(lmmi)
