extends SceneTree
## Local development entry point. Never package this as the purchase launcher.
const Main = preload("res://scripts/main.gd")
const State = preload("res://scripts/pet_state.gd")

func _initialize() -> void:
	call_deferred("start_review")

func start_review() -> void:
	ProjectSettings.set_setting("commerce/enabled", false)
	ProjectSettings.set_setting("testing/unlock_all", true)
	ProjectSettings.set_setting("testing/wardrobe_v3", true)
	var state = State.new()
	state.save_path = "user://friends-local-full-review.json"
	if not FileAccess.file_exists(state.save_path) and FileAccess.file_exists("user://friends-release.json"):
		DirAccess.copy_absolute("user://friends-release.json", state.save_path)
	var app = Main.new()
	app.state = state
	root.add_child(app)
	current_scene = app
	await process_frame
	print("LOCAL_FULL_REVIEW: species=16 commerce=", ProjectSettings.get_setting("commerce/enabled"), " unlocks=", state.test_unlocks(), " autonomy=", app.pet.motion.autonomy, " save=", state.save_path)
	if OS.get_cmdline_user_args().has("--show-goals"):
		await process_frame
		app.pet.menu.section=3
		app.pet.open_menu()
	if OS.get_cmdline_user_args().has("--show-wardrobe"):
		await process_frame
		app.pet.menu.section=4
		app.pet.open_menu()
