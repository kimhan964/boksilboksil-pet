extends SceneTree
const Main=preload("res://scripts/main.gd")
const State=preload("res://scripts/pet_state.gd")
const Signature=preload("res://scripts/signature_furniture.gd")
class MemoryState extends State:
	func load_game() -> void: pass
	func save_game() -> void: pass
var failures=[]
func check(ok: bool,message: String) -> void:
	if not ok: failures.append(message); push_error(message)
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("commerce/enabled",false)
	var app=Main.new()
	app.state=MemoryState.new()
	app.state.guide_seen=true
	app.state.home_initialized=true
	app.state.starter_layout_version=1
	app.state.auto_delivery_limit=0
	for species in range(16): app.state.growth[str(species)]=36
	root.add_child(app)
	await process_frame
	app.set_process(false)
	var room=app.furniture_room
	room.set_process(false)
	var out="res://builds/signature-furniture-review/"
	room.open()
	check(room.collection=="shared" and room.collection_picker.selected==0,"basic furniture not shown first")
	for id in ["sofa","table","play_rug"]:
		check(room.item_rows[id].visible and not room.buttons[id].disabled,"starter furniture hidden or locked: "+id)
	for i in range(3): await process_frame
	await RenderingServer.frame_post_draw
	room.panel.get_texture().get_image().save_png(out+"basic-shared-menu.png")
	room.collection_picker.select(1)
	room.collection_picker.item_selected.emit(1)
	for species in [0,1,7,0]:
		await app.choose_friend(species)
		app.pet.motion.autonomy=false
		room.open()
		for id in Signature.ids(species): room.place(id,Vector2(150+Signature.ids(species).find(id)*160,600),false)
		room.save()
		for i in range(3): await process_frame
		await RenderingServer.frame_post_draw
		check(app.pet.species==species,"visible animal did not switch")
		check(room.item_rows.keys().filter(func(id): return room.item_rows[id].visible).size()==6,"six visible signature rows")
		check(room.collection_picker.get_item_text(1).contains(Signature.TYPES[species]),"wrong MBTI header")
		check(room.panel_done.get_global_rect().end.y<=room.panel.size.y-8,"done button clipped")
		for id in room.pieces:
			check(room.Catalog.owner(id)==species,"other species furniture still visible")
			check(absf(room.pieces[id].ground_point().y-preload("res://scripts/living_space.gd").ground(Rect2(app.usable_screen())))<1.1,"floating furniture "+id)
		room.panel.get_texture().get_image().save_png(out+Signature.Animals.IDS[species]+"-menu.png")
		var sofa=Signature.key(species,"sofa")
		room.open_style_editor(sofa)
		for i in range(3): await process_frame
		await RenderingServer.frame_post_draw
		check(room.style_editor.apply_button.get_global_rect().end.y<=room.style_editor.size.y-8,"style apply clipped")
		room.style_editor.get_texture().get_image().save_png(out+Signature.Animals.IDS[species]+"-details.png")
		room.style_editor.hide()
		if species==0:
			check(room.use_piece(Signature.key(species,"table"),"drink"),"unique drinking table unavailable")
	check(app.state.furniture.size()==18,"switch lost another animal's room")
	print("SIGNATURE_NATIVE_REVIEW: failures=",failures)
	quit(0 if failures.is_empty() else 1)
