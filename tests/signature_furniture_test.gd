extends SceneTree
const Main=preload("res://scripts/main.gd")
const State=preload("res://scripts/pet_state.gd")
const Furniture=preload("res://scripts/furniture_catalog.gd")
const Signature=preload("res://scripts/signature_furniture.gd")
class MemoryState extends State:
	func load_game() -> void: pass
	func save_game() -> void: pass
class Rights extends Node:
	var allowed=PackedStringArray(["rabbit","otter"])
	func permits(species: int) -> bool: return Signature.Animals.IDS[species] in allowed
var failures=[]
var checks=0
func check(ok: bool,message: String) -> void:
	checks+=1
	if not ok: failures.append(message); push_error(message)
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("commerce/enabled",false)
	var app=Main.new()
	app.state=MemoryState.new()
	app.state.guide_seen=true
	app.state.growth={"0":36,"1":36}
	root.add_child(app)
	await process_frame
	app.set_process(false)
	app.pet.set_process(false)
	var room=app.furniture_room
	room.set_process(false)
	var rights=Rights.new()
	root.add_child(rights)
	app.commerce_access=rights
	ProjectSettings.set_setting("commerce/enabled",true)
	check(Furniture.ITEMS.size()==Furniture.SHARED_ITEMS.size()+96,"96 catalog entries")
	for species in range(16):
		check(Signature.ids(species).size()==6,"six per species")
		for id in Signature.ids(species):
			check(Furniture.owner(id)==species,"owner mapping "+id)
			if OS.get_cmdline_user_args().has("--all-assets"):
				check(Furniture.texture(id)!=null,"missing asset "+id)
	room.open()
	check(room.collection_picker.item_count==2,"shared/signature sections")
	var rabbit_sofa=Signature.key(0,"sofa")
	var otter_sofa=Signature.key(1,"sofa")
	room.place(otter_sofa)
	check(not room.pieces.has(otter_sofa),"other active species placed")
	for id in Signature.ids(0):
		room.place(id,Vector2(420,280),false)
		check(room.pieces.has(id),"rabbit placement "+id)
		if not room.pieces.has(id): continue
		check(room.use_piece(id),"signature interaction "+id)
		check(app.pet.motion.visit_piece==id,"instance target "+id)
		check(not app.pet.motion.visit_id.contains("@"),"canonical action not preserved")
	var rabbit_table=Signature.key(0,"table")
	app.pet.motion.destinations=room.destinations().filter(func(d): return d.id=="home_food@"+rabbit_table)
	app.pet.motion.satiety=10
	app.pet.motion.initiative_cooldown=0
	check(app.pet.motion.try_initiative() and app.pet.motion.visit_id=="home_food" and app.pet.motion.visit_piece==rabbit_table,"hungry pet ignores signature table")
	for pair in [["eat","home_food"],["drink","home_water"],["default","home_tea"]]:
		check(room.use_piece(rabbit_table,pair[0]) and app.pet.motion.visit_id==pair[1] and room.active_piece()==rabbit_table,"table route "+pair[0])
	room.set_furniture_style(rabbit_sofa,{"color":3})
	room.save()
	var before=app.state.furniture[rabbit_sofa].duplicate()
	app.state.selected=1
	room.sync_signature()
	check(not room.pieces.has(rabbit_sofa) and app.state.furniture.has(rabbit_sofa),"inactive room lost")
	room.place(otter_sofa,Vector2(700,300),true)
	check(room.pieces.has(otter_sofa),"owned active pet furniture blocked")
	room.save()
	check(app.state.furniture[rabbit_sofa]==before,"switch erased saved layout")
	app.state.selected=0
	room.sync_signature()
	check(room.pieces.has(rabbit_sofa) and room.pieces[rabbit_sofa].appearance.color==3,"personal room/style not restored")
	rights.allowed=PackedStringArray()
	room.sync_signature()
	room.open_style_editor(rabbit_sofa)
	check(not is_instance_valid(room.style_editor),"revoked style editor opened")
	room.place(rabbit_sofa)
	check(not room.pieces.has(rabbit_sofa),"expired/revoked entitlement placed furniture")
	check(not room.use_piece(rabbit_sofa),"revoked furniture interaction")
	check(app.state.furniture.has(rabbit_sofa),"revocation erased layout")
	# The development-unlock switch must never bypass a live purchase check.
	ProjectSettings.set_setting("testing/unlock_all",true)
	check(not room.can_use(rabbit_sofa),"test unlock bypassed ownership")
	var saved=State.new()
	saved.save_path="user://signature-furniture-test-only.json"
	saved.furniture=app.state.furniture.duplicate(true)
	saved.furniture_styles=app.state.furniture_styles.duplicate(true)
	saved.save_game()
	var restored=State.new()
	restored.save_path=saved.save_path
	restored.load_game()
	check(restored.furniture.has(rabbit_sofa) and restored.furniture.has(otter_sofa),"restart discarded inactive rooms")
	check(restored.furniture_styles[rabbit_sofa].color==3,"restart discarded color")
	DirAccess.remove_absolute(saved.save_path)
	print("SIGNATURE_FURNITURE: ",checks," checks; failures=",failures)
	quit(0 if failures.is_empty() else 1)
