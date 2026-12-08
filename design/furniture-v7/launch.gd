extends SceneTree
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("commerce/enabled",false)
	ProjectSettings.set_setting("testing/unlock_all",true)
	ProjectSettings.set_setting("testing/wardrobe_v3",true)
	var state=preload("res://scripts/pet_state.gd").new()
	state.save_path="user://furniture-v7-review.json"
	if not FileAccess.file_exists(state.save_path):
		state.guide_seen=true
		for species in range(16): state.growth[str(species)]=36
		state.furniture_styles.sofa={"design":1,"color":4,"finish":0}
		state.save_game()
	var app=preload("res://scripts/main.gd").new()
	app.state=state
	root.add_child(app)
	current_scene=app
	await process_frame
	await process_frame
	app.furniture_room.open()
	await process_frame
	await RenderingServer.frame_post_draw
	DirAccess.make_dir_recursive_absolute("res://builds/furniture-v7-review")
	app.furniture_room.panel.get_texture().get_image().save_png("res://builds/furniture-v7-review/live-list.png")
	app.furniture_room.open_style_editor("sofa")
	await process_frame
	await RenderingServer.frame_post_draw
	app.furniture_room.style_editor.get_texture().get_image().save_png("res://builds/furniture-v7-review/live-details.png")
	print("FURNITURE_V7_REVIEW ready: design/color detail menu, separate review save")
