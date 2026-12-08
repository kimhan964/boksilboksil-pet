extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const State=preload("res://scripts/pet_state.gd")
const Wardrobe=preload("res://scripts/wardrobe_motion_art.gd")
var checks=0
var failures: Array=[]
func verify(value: bool,message: String) -> void:
	checks+=1
	if not value:
		push_error(message)
		failures.append(message)
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("testing/wardrobe_v3",true)
	var state=State.new()
	state.save_path="user://wardrobe-v3-selection-test.json"
	state.guide_seen=true
	for i in range(16): state.growth[str(i)]=36
	var pet=Pet.new()
	pet.state=state
	pet.motion.rabbit_pilot=true
	root.add_child(pet)
	pet.set_process(false)
	pet.motion.phase="idle"
	pet.motion.autonomy=false
	pet.motion.resting=true
	var menu=pet.menu
	menu.prepare()
	menu.section=4
	menu.rebuild()
	verify(menu.wardrobe_buttons.size()==4,"Four full-body outfit choices")
	verify(menu.color_buttons.is_empty(),"No unrelated fabric color controls")
	for species in range(16):
		for style in Wardrobe.STYLES:
			var portrait=Wardrobe.portrait(species,style)
			verify(portrait!=null and portrait.get_height()>70,"Missing dressed portrait %d/%s"%[species,style])
	menu.wardrobe_buttons[3].pressed.emit()
	verify(Wardrobe.selected(pet.motion)=="apron","Menu didn't equip apron")
	verify(state.wardrobe_styles.get("0")=="apron","Rabbit choice not stored")
	verify(pet.view.generated_sample.get("wardrobe_v3",false),"Actual renderer not dressed")
	verify(menu.wardrobe_buttons[3].disabled,"Equipped card not selected")
	state.wardrobe_styles["8"]="knit"
	state.save_game()
	var reloaded=State.new()
	reloaded.save_path=state.save_path
	reloaded.load_game()
	verify(reloaded.wardrobe_styles.get("0")=="apron" and reloaded.wardrobe_styles.get("8")=="knit","Per-species disk round trip failed")
	menu.show()
	await process_frame
	if DisplayServer.get_name()!="headless":
		await RenderingServer.frame_post_draw
		DirAccess.make_dir_recursive_absolute("res://builds/wardrobe-menu-v3")
		menu.get_texture().get_image().save_png("res://builds/wardrobe-menu-v3/rabbit.png")
	menu.wardrobe_buttons[0].pressed.emit()
	verify(Wardrobe.selected(pet.motion).is_empty(),"Cannot restore original appearance")
	verify(state.wardrobe_styles.get("8")=="knit","Changing rabbit erased cat")
	pet.motion.growth_stage=0
	menu.rebuild()
	verify(menu.wardrobe_buttons[1].disabled,"Adult textures should not replace baby")
	pet.menu_action(411)
	verify(Wardrobe.selected(pet.motion).is_empty(),"Bypassed baby availability")
	pet.menu.hide()
	pet.hide()
	var cat=Pet.new()
	cat.species=8
	cat.state=reloaded
	cat.motion.smooth_walk_enabled=true
	root.add_child(cat)
	cat.set_process(false)
	cat.motion.phase="idle"
	cat.motion.autonomy=false
	cat.motion.resting=true
	cat.view.refresh()
	verify(Wardrobe.selected(cat.motion)=="knit","Switching species did not restore cat's outfit")
	verify(cat.view.generated_sample.get("wardrobe_v3",false),"Cat outfit is not rendered")
	cat.menu.prepare()
	cat.menu.section=4
	cat.menu.rebuild()
	verify(cat.menu.wardrobe_buttons[2].disabled,"Cat selected card mismatch")
	cat.menu.wardrobe_buttons[1].pressed.emit()
	verify(reloaded.wardrobe_styles.get("8")=="vest" and reloaded.wardrobe_styles.get("0")=="apron","Cat selection overwrote rabbit")
	print("WARDROBE_SELECTION_V3 ","PASS" if failures.is_empty() else "FAIL", " ",checks," checks; failures=",failures)
	quit(0 if failures.is_empty() else 1)
