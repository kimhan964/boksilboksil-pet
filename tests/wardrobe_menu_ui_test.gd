extends SceneTree
const Main=preload("res://scripts/main.gd")
class MemoryState extends "res://scripts/pet_state.gd":
	func load_game() -> void: pass
	func save_game() -> void: pass
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("commerce/enabled",false)
	ProjectSettings.set_setting("testing/wardrobe_v3",true)
	var app=Main.new()
	app.state=MemoryState.new()
	app.state.guide_seen=true
	app.state.growth={"0":36}
	root.add_child(app)
	await process_frame
	app.set_process(false)
	app.pet.set_process(false)
	app.furniture_room.set_process(false)
	var menu=app.pet.menu
	menu.prepare()
	menu.section=4
	menu.rebuild()
	menu.show()
	await process_frame
	assert(menu.wardrobe_buttons.size()==4 and menu.color_buttons.is_empty())
	assert(menu.wardrobe_button.visible,"No direct wardrobe entry")
	menu.wardrobe_buttons[2].pressed.emit()
	await process_frame
	assert(app.pet.motion.get_meta("wardrobe_v3_style","")=="knit" and app.state.wardrobe_styles.get("0")=="knit","Wear button didn't equip")
	assert(menu.wardrobe_buttons[2].disabled,"Selected state missing")
	# Popup focus can change while another interactive preview is open.
	menu.show()
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		var folder=OS.get_cmdline_user_args()[0]
		assert(menu.get_texture().get_image().save_png(folder+"/wardrobe.png")==OK)
		menu.section=2
		menu.rebuild()
		await process_frame
		await RenderingServer.frame_post_draw
		assert(menu.get_texture().get_image().save_png(folder+"/menu-home.png")==OK)
		app.furniture_room.open("home")
		await create_timer(.1).timeout
		await RenderingServer.frame_post_draw
		assert(app.furniture_room.panel_done.get_global_rect().end.y<=app.furniture_room.panel.size.y)
		assert(app.furniture_room.panel.get_texture().get_image().save_png(folder+"/furniture.png")==OK)
	menu.section=4
	menu.rebuild()
	menu.wardrobe_buttons[0].pressed.emit()
	assert(app.pet.motion.get_meta("wardrobe_v3_style","").is_empty(),"Basic outfit could not be restored")
	print("WARDROBE_MENU_UI: PASS; direct entry, 4 whole-character outfits, equip/save, selected state, restore basic, native windows")
	quit()
