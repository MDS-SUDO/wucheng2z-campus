extends Node3D
## Blender is the sole source of geometry. Collider coordinates are already Y-up.

func build() -> void:
	var scene := load("res://assets/models/campus.glb") as PackedScene
	var campus := scene.instantiate()
	add_child(campus)
	var seen := {}
	var windows := {}
	for mesh in campus.find_children("*", "MeshInstance3D", true, false):
		for surface in mesh.mesh.get_surface_count():
			var material := mesh.mesh.surface_get_material(surface) as StandardMaterial3D
			if material != null and material.resource_name.begins_with("Pane"):
				if not windows.has(material):
					var pane := ShaderMaterial.new()
					pane.shader = preload("res://scripts/window.gdshader")
					pane.set_shader_parameter("tint", material.albedo_color)
					pane.set_shader_parameter("sky_map", preload("res://assets/textures/summer.jpg"))
					windows[material] = pane
				mesh.set_surface_override_material(surface, windows[material])
				continue
			if material == null or seen.has(material):
				continue
			seen[material] = true
			if material.resource_name.begins_with("lesson") or material.resource_name.begins_with("back"):
				# Preserve contrast in shaded chalk strokes on the WebGL renderer.
				material.emission_enabled = true
				material.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
				material.emission = Color.WHITE
				material.emission_texture = material.albedo_texture
				material.emission_energy_multiplier = .22
			material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			if material.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
				material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				material.alpha_scissor_threshold = 0.45
				if material.resource_name == "leaf":
					material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				material.cull_mode = BaseMaterial3D.CULL_DISABLED
	var boxes: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/collisions.json"))
	var bodies := {}
	for row in boxes:
		if not bodies.has(row[0]):
			var body := StaticBody3D.new()
			body.name = str(row[0]) + "_Solid"
			add_child(body)
			bodies[row[0]] = body
		var shape := BoxShape3D.new()
		shape.size = Vector3(row[4], row[5], row[6])
		var collider := CollisionShape3D.new()
		collider.shape = shape
		collider.position = Vector3(row[1], row[2], row[3])
		# The recessed entrance and walkable stair ramp follow the court diagonal.
		if row.size() == 9:
			collider.rotation = Vector3(row[8], row[7], 0)
		bodies[row[0]].add_child(collider)
	_setup_interior(campus)

# Door meshes are separate objects in the same GLB as the building. Both the
# collision box and mesh rotate about the jamb, including at the 45° entrance.
var doors: Array[Dictionary] = []
var nearby := -1
var room_entries := {}
var room_lights: Array[OmniLight3D] = []

func _leaf(campus: Node3D, part: String, hinge: Vector3, yaw: float, span: float, angle: float) -> Dictionary:
	var pivot := StaticBody3D.new()
	pivot.name = part + "_Solid"
	pivot.position = hinge
	pivot.rotation.y = yaw
	add_child(pivot)
	var mesh := campus.find_child(part, true, false) as MeshInstance3D
	mesh.reparent(pivot, true)
	var collision := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(abs(span), 2.25, .083)
	collision.shape = box
	collision.position = Vector3(span * .5, 1.125, 0)
	pivot.add_child(collision)
	return {"body":pivot, "rest":yaw, "swing":angle}

func _setup_interior(campus: Node3D) -> void:
	var entry := Vector3(85.5, .78, -211) + Vector3(-1,0,1).normalized()*7.65
	var axis := Vector3(1,0,1).normalized()
	doors.append({"center":entry, "open":false, "t":0.0, "leaves":[
		_leaf(campus,"EntryLeft",entry-axis,-PI/4,.99,PI/2),
		_leaf(campus,"EntryRight",entry+axis,-PI/4,-.99,-PI/2)]})
	var lights := [[29.4,6.73,-221.58,4,1.14],[80.12,7.28,-221.3,5,.77],
		[80.33,4.97,-226.11,5.85,1.78],[81.41,3.62,-221.63,4.85,.9],
		[80.31,3.67,-216.11,5.5,.74],[81.2,3.91,-211.93,4.1,.84],[81,3.7,-208.6,5.4,.88]]
	for number in range(9,15):
		var part := "Nine" if number == 9 else "Room%d" % number
		# Keep each classroom's fill lights from bleeding through partitions.
		var layer := 1 << (number-8)
		for suffix in ["Class","Teacher","Standard","Identity","Supplies","Desks*"]:
			for obj in campus.find_children(part+suffix,"MeshInstance3D",true,false):
				obj.layers = layer
		var front_x := 0.0
		# The width and centre come from the imported leaf, with no duplicate floor plan.
		for front in [true,false]:
			var key := part + ("Front" if front else "Rear")
			var mesh := campus.find_child(key,true,false) as MeshInstance3D
			var bounds := mesh.global_transform * mesh.get_aabb()
			var span := bounds.size.x * (1.0 if front else -1.0)
			var center := Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z)
			var hinge := center - Vector3.RIGHT*span*.5
			doors.append({"center":center,"open":false,"t":0.0,
				"leaves":[_leaf(campus,key,hinge,0,span,-signf(span)*PI/2)]})
			if front:
				front_x = center.x
			else:
				room_entries[number] = center
		var back_x: float = room_entries[number].x
		var scale_x := (back_x-front_x)/7.67
		var left := front_x-1.325*scale_x
		for offset in [2.55,7.58]:
			lights.append([left+offset*scale_x,6.61,-211.45,5.3,1.72,layer])
			lights.append([left+offset*scale_x,7.07,-215.35,5.6,.82,layer])
			lights.append([left+offset*scale_x,7.27,-221.6,4.85,.7])
	for data in lights:
		var light := OmniLight3D.new()
		light.position = Vector3(data[0],data[1],data[2])
		light.omni_range = data[3]
		light.light_energy = data[4]
		light.light_cull_mask = data[5] if data.size() > 5 else 1
		light.light_color = Color("fff6e6") if data[2] != -211.45 else Color("fffdf8")
		light.omni_attenuation = .69
		light.light_specular = .24
		add_child(light)
		if light.light_cull_mask != 1:
			light.distance_fade_enabled = true
			light.distance_fade_begin = 10
			light.distance_fade_length = 5
			room_lights.append(light)

func _process(_delta: float) -> void:
	# Keep far rooms out of the Compatibility renderer's light list.
	var camera := get_viewport().get_camera_3d()
	if camera:
		for light in room_lights:
			light.visible = light.global_position.distance_squared_to(camera.global_position) < 256.0

# Classroom doors swing away from the approaching walker, on either side.
func open_door(door: Dictionary, walker: CharacterBody3D) -> void:
	if door.open:
		return
	if door.t == 0.0 and door.leaves.size() == 1:
		door.direction = -1.0 if walker.position.z > door.center.z else 1.0
	door.open = true

func interact(walker: CharacterBody3D) -> void:
	if nearby < 0:
		return
	var door := doors[nearby]
	if door.open and walker.global_position.distance_to(door.center) < .86:
		return
	if door.open:
		door.open = false
	else:
		open_door(door,walker)

func door_step(walker: CharacterBody3D, delta: float) -> String:
	nearby = -1
	var best := 2.18
	for i in doors.size():
		var door := doors[i]
		var offset: Vector3 = door.center - walker.global_position
		if absf(offset.y) < 1.35:
			offset.y = 0
			var dist := offset.length()
			var toward := offset.normalized()
			if dist < best and -walker.global_basis.z.dot(toward) > .48:
				nearby = i
				best = dist
				if dist < 1.05 and walker.velocity.dot(toward) > .12:
					open_door(door,walker)
		var t := move_toward(float(door.t),1.0 if door.open else 0.0,delta*2.55)
		if t != door.t:
			door.t = t
			for leaf in door.leaves:
				leaf.body.rotation.y = leaf.rest + leaf.swing*door.get("direction",1.0)*smoothstep(0,1,t)
	if nearby < 0:
		return ""
	if doors[nearby].open:
		return "E  关门" if best > .86 else ""
	return "向前推门   ·   E  或鼠标左键开门"
