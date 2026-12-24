extends SceneTree
## Runtime acceptance checks against the actual imported PackedScene and physics space.
var failures := 0

func check(passed: bool, message: String) -> void:
	if not passed:
		failures += 1
	print("PASS " if passed else "FAIL ", message)

func _initialize() -> void:
	call_deferred("verify")

func verify() -> void:
	var campus := Node3D.new()
	campus.set_script(load("res://scripts/model_campus.gd"))
	root.add_child(campus)
	campus.build()
	await physics_frame
	await physics_frame
	for name in ["Teaching04", "Dormitory07"]:
		var part := campus.find_child(name, true, false) as MeshInstance3D
		var bounds: AABB = part.global_transform * part.get_aabb()
		var height := 20.1 if name == "Teaching04" else 23.2
		check(abs(bounds.end.y - height) < .015 and abs(bounds.position.y) < .01, "%s %s" % [name,bounds])
	var space := campus.get_world_3d().direct_space_state
	var rays := [
		# The former tower on the west end of the east wing is now clear.
		["", Vector3(32,1,-202), Vector3(32,1,-210)],
		["EntryRight", Vector3(76.35,1,-201.15), Vector3(85.35,1,-210.15)],
		# Open switchback landing and direct access to the classroom corridor.
		["", Vector3(81.44,3.55,-226.05), Vector3(79.18,3.55,-226.05)],
		["", Vector3(79.18,5.55,-221.1), Vector3(75,5.55,-221.1)],
		["CourtStair_East", Vector3(71,1,-121.5), Vector3(80,1,-130.5)],
		["CourtStair_West", Vector3(-71,1,-121.5), Vector3(-80,1,-130.5)],
		["SouthGate", Vector3(14,1,10), Vector3(14,1,-5)],
		["", Vector3(0,1,30), Vector3(0,1,-35)],
		["PinMemorial", Vector3(0,.8,-33), Vector3(0,.8,-50)],
		["MainHall", Vector3(0,2,-290), Vector3(0,2,-310)],
		["Teaching04", Vector3(24,2,-435), Vector3(24,2,-455)],
		["Dormitory07", Vector3(190,2,-504), Vector3(190,2,-524)],
		["GrandstandSouth", Vector3(-285,1,-90), Vector3(-315,1,-90)],
		["Ground", Vector3(0,1,30), Vector3(0,-2,30)],
		["Perimeter", Vector3(0,1,70), Vector3(0,1,82)]
	]
	var pitch := 47.5/6
	var original := {}
	for n in range(9,15):
		var key := "Nine" if n==9 else "Room%d"%n
		var left := 76-(n-8)*pitch
		for part in ["Class","Teacher","Standard","Supplies","Rear","Front"]:
			var obj := campus.find_child(key+part,true,false) as MeshInstance3D
			var bounds := obj.global_transform * obj.get_aabb()
			bounds.position.x -= left
			if n==9:
				original[part] = bounds
			var reference: AABB = original[part]
			check(bounds.size.distance_to(reference.size)<.001 and bounds.position.distance_to(reference.position)<.001,
				"%s%s same local size and placement" % [key,part])
		for door in ["Front","Rear"]:
			var x: float = left + (1.049 if door=="Front" else 7.121)
			rays.append([key+door,Vector3(x,6,-221),Vector3(x,6,-219)])
		rays.append(["",Vector3(left+1.72,5.1,-215.48),Vector3(left+7.1,5.1,-215.48)])
		rays.append([key+"Class",Vector3(left+3.8,6,-213),Vector3(left+3.8,6,-210)])
		rays.append([key+"Class",Vector3(left+.8,6,-214),Vector3(left-.1,6,-214)])
	for ray in rays:
		var result := space.intersect_ray(PhysicsRayQueryParameters3D.create(ray[1], ray[2]))
		var found := "" if result.is_empty() else str(result.collider.name).trim_suffix("_Solid")
		check(ray[0] == found, "ray %s to %s returned %s" % [ray[1], ray[2], found if found else "clear"])
	quit(failures)
