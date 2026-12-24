extends SceneTree
## Walk through the actual imported scene, using player input and physics only.
var game
var walker: CharacterBody3D
var failed := false

func _initialize() -> void:
	call_deferred("walk")

func leg(x: float, y: float, height: float) -> void:
	var goal := Vector3(x, height, -y)
	for tick in range(840):
		var d := goal - walker.position
		d.y = 0
		if d.length() < .32:
			break
		walker.set_look(atan2(-d.x,-d.z))
		Input.action_press("move_forward")
		await physics_frame
	Input.action_release("move_forward")
	for tick in 10:
		await physics_frame
	if walker.position.distance_to(goal) > .23:
		print("FAIL ",goal," stopped at ",walker.position)
		for j in walker.get_slide_collision_count():
			print(walker.get_slide_collision(j).get_collider().name)
		failed = true
	else:
		print("PASS ",goal," at ",walker.position)

func walk() -> void:
	game = load("res://main.tscn").instantiate()
	root.add_child(game)
	walker = game.player
	walker.position = Vector3(70,.12,-195.5)
	game._started = true
	walker.set_active(true)
	for i in 12:
		await physics_frame
	var route := [
		[77.1,202.6,.04], [81.4,206.9,.78], [81.44,210.81,.78],
		[81.44,221.1,.78], [81.44,226.05,2.665], [79.18,226.05,2.665],
		[79.18,221.1,4.55], [76.6,221.4,4.55]]
	for number in range(9,15):
		var left := 76.0-(47.5/6)*(number-8)
		route.append_array([
			[left+7.12,221.94,4.55], [left+7.12,215.48,4.55],
			[left+1.70,215.48,4.55], [left+1.70,218.23,4.55],
			[left+1.05,218.92,4.55], [left+1.05,221.94,4.55]])
	route.append_array([[76.7,221.94,4.55], [79.18,221.1,4.55],
		[79.18,226.05,2.665], [81.44,226.05,2.665], [81.44,221.1,.78],
		[81.44,210.31,.78], [81.4,207,.78], [75,200.5,0]])
	for target in route:
		await leg(target[0],target[1],target[2])
		if failed:
			break
	for door in game.builder.doors:
		print("Door ",door.center," open=",door.open)
		if not door.open:
			failed = true
	quit(1 if failed else 0)
