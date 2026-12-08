extends SceneTree
const Signature=preload("res://scripts/signature_furniture.gd")
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("commerce/enabled",false)
	ProjectSettings.set_setting("testing/unlock_all",true)
	ProjectSettings.set_setting("testing/wardrobe_v3",true)
	var state=preload("res://scripts/pet_state.gd").new()
	state.save_path="user://signature-furniture-review.json"
	if not FileAccess.file_exists(state.save_path):
		state.guide_seen=true
		state.home_initialized=true
		state.starter_layout_version=1
		state.auto_delivery_limit=0
		for species in range(16): state.growth[str(species)]=36
		for i in range(6): state.furniture[Signature.ids(0)[i]]=[130+i*165,600,false,1.0,0]
		state.save_game()
	var app=preload("res://scripts/main.gd").new()
	app.state=state
	root.add_child(app)
	current_scene=app
	await process_frame
	await process_frame
	if OS.get_cmdline_user_args().has("--play"):
		print("SIGNATURE_FURNITURE_REVIEW ready: current source, gameplay without opening furniture panel")
		return
	app.furniture_room.open()
	await process_frame
	await RenderingServer.frame_post_draw
	DirAccess.make_dir_recursive_absolute("res://builds/signature-furniture-review")
	app.furniture_room.panel.get_texture().get_image().save_png("res://builds/signature-furniture-review/live-list.png")
	print("SIGNATURE_FURNITURE_REVIEW ready: animal/MBTI furniture, isolated review save; current source")
