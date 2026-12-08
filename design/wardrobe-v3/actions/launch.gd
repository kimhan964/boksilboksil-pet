extends SceneTree
## Full game UI and furniture, separate developer wardrobe save.
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("commerce/enabled",false)
	ProjectSettings.set_setting("testing/unlock_all",true)
	ProjectSettings.set_setting("testing/wardrobe_v3",true)
	var state=preload("res://scripts/pet_state.gd").new()
	state.save_path="user://wardrobe-actions-review.json"
	if not FileAccess.file_exists(state.save_path):
		for species in range(16): state.growth[str(species)]=36
		state.selected=0
		state.wardrobe_styles["0"]="apron"
		state.guide_seen=true
		state.save_game()
	var app=preload("res://scripts/main.gd").new()
	app.state=state
	root.add_child(app)
	current_scene=app
	await process_frame
	await process_frame
	app.pet.menu.section=4
	app.pet.open_menu()
	var food_menu=OS.get_cmdline_user_args().has("--food-menu")
	if food_menu:
		app.pet.menu.section=1
		app.pet.menu.open_source(app.pet.menu.get_node("Foods"))
	await process_frame
	await RenderingServer.frame_post_draw
	var image=app.pet.menu.get_texture().get_image()
	if image!=null:
		DirAccess.make_dir_recursive_absolute("res://builds/wardrobe-menu-v3")
		image.save_png("res://builds/wardrobe-menu-v3/food-menu.png" if food_menu else "res://builds/wardrobe-menu-v3/live-menu.png")
	print("WARDROBE_ACTIONS_REVIEW ready: native menu, 16 adult species, independent wardrobe save")
