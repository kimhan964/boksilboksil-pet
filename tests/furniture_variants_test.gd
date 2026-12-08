extends SceneTree
const Main=preload("res://scripts/main.gd")
const State=preload("res://scripts/pet_state.gd")
const Catalog=preload("res://scripts/furniture_catalog.gd")
class MemoryState extends State:
	func load_game() -> void: pass
	func save_game() -> void: pass
var failures=[]
var checks=0
func check(ok: bool,message: String) -> void:
	checks+=1
	if not ok: failures.append(message); push_error(message)
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("commerce/enabled",false)
	ProjectSettings.set_setting("testing/unlock_all",true)
	var app=Main.new()
	app.state=MemoryState.new()
	app.state.guide_seen=true
	app.state.growth={"0":36}
	root.add_child(app)
	await process_frame
	app.set_process(false)
	app.pet.set_process(false)
	var room=app.furniture_room
	room.set_process(false)
	room.open()
	var native=DisplayServer.get_name()!="headless"
	var out="res://builds/furniture-v7-review"
	DirAccess.make_dir_recursive_absolute(out)
	for id in ["sofa","reading_chair","daybed","alarm_clock"]:
		room.place(id,Vector2(600,350),false)
		var piece=room.pieces[id]
		piece.set_mirrored(true)
		piece.set_user_scale(1.13)
		room.floor_piece(piece)
		var floor_y=piece.ground_point().y
		var last_texture: Texture2D
		for design in range(Catalog.design_names(id).size()):
			var tex=Catalog.texture(id,design)
			check(tex!=null and tex!=last_texture,"missing or repeated design: "+id+str(design))
			last_texture=tex
			room.set_furniture_style(id,{"design":design,"color":3})
			check(piece.sprite.texture==tex and piece.appearance.color==3,"world style: "+id)
			check(piece.mirrored and is_equal_approx(piece.user_scale,1.13),"mirror/size lost: "+id)
			check(absf(piece.ground_point().y-floor_y)<1.1,"floor moved: %s %d before=%.2f after=%.2f"%[id,design,floor_y,piece.ground_point().y])
			check(room.use_piece(id),"interaction lost: "+id)
			if native:
				await process_frame
				await RenderingServer.frame_post_draw
				piece.get_texture().get_image().save_png(out+"/%s-%d.png"%[id,design])
	room.open_style_editor("sofa")
	var editor=room.style_editor
	var before=app.state.furniture_styles.sofa.duplicate()
	editor.design_picker.select(1)
	editor.design_picker.item_selected.emit(1)
	for color in range(6):
		editor.colors[color].pressed.emit()
		check(editor.preview.material.get_shader_parameter("color_choice")==color,"preview color mismatch")
		if native:
			await process_frame
			await RenderingServer.frame_post_draw
			editor.get_texture().get_image().save_png(out+"/palette-%d.png"%color)
	editor.colors[4].pressed.emit()
	check(app.state.furniture_styles.sofa==before,"draft changed save before Apply")
	editor.hide()
	check(app.state.furniture_styles.sofa==before,"Cancel changed save")
	room.open_style_editor("sofa")
	editor=room.style_editor
	editor.design_picker.select(1)
	editor.design_picker.item_selected.emit(1)
	editor.colors[4].pressed.emit()
	if native:
		await process_frame
		await RenderingServer.frame_post_draw
		editor.get_texture().get_image().save_png(out+"/details.png")
		check(editor.apply_button.get_global_rect().end.y<=editor.size.y,"Apply button clipped")
	editor.apply_button.pressed.emit()
	check(app.state.furniture_styles.sofa.design==1 and app.state.furniture_styles.sofa.color==4,"Apply not saved")
	room.remove_piece("sofa")
	room.set_furniture_style("sofa",{"design":2,"color":2})
	room.place("sofa",Vector2(600,350),false)
	check(room.pieces.sofa.appearance.design==2 and room.pieces.sofa.appearance.color==2,"unplaced style lost")
	var saved=State.new()
	saved.save_path="user://furniture-v7-test-only.json"
	saved.furniture_styles=app.state.furniture_styles.duplicate(true)
	saved.save_game()
	var restored=State.new()
	restored.save_path=saved.save_path
	restored.load_game()
	check(restored.furniture_styles==saved.furniture_styles,"restart lost choices")
	DirAccess.remove_absolute(saved.save_path)
	if native:
		room.panel.show()
		await process_frame
		await RenderingServer.frame_post_draw
		room.panel.get_texture().get_image().save_png(out+"/list.png")
	print("FURNITURE_VARIANTS: ",checks," checks; failures=",failures)
	quit(0 if failures.is_empty() else 1)
