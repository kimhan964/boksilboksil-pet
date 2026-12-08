extends SceneTree
const Furniture=preload("res://scripts/furniture_catalog.gd")
const Signature=preload("res://scripts/signature_furniture.gd")
func _initialize() -> void: call_deferred("run")
func run() -> void:
	root.size=Vector2i(990,690)
	root.title="동물별 고유 가구 원화 검수"
	root.theme=preload("res://scripts/cozy_ui.gd").theme()
	var bg=ColorRect.new()
	bg.color=Color("faf8f3")
	bg.size=Vector2(990,690)
	root.add_child(bg)
	var col=VBoxContainer.new()
	col.position=Vector2(24,18)
	col.size=Vector2(942,654)
	col.add_theme_constant_override("separation",16)
	root.add_child(col)
	var title=Label.new()
	title.add_theme_font_size_override("font_size",24)
	col.add_child(title)
	var grid=GridContainer.new()
	grid.columns=3
	grid.add_theme_constant_override("h_separation",14)
	grid.add_theme_constant_override("v_separation",14)
	col.add_child(grid)
	var cards=[]
	for kind in Signature.KINDS:
		var card=VBoxContainer.new()
		grid.add_child(card)
		var icon=TextureRect.new()
		icon.custom_minimum_size=Vector2(304,252)
		icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.material=Furniture.material()
		card.add_child(icon)
		var label=Label.new()
		label.text=Signature.KINDS[kind]
		label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		card.add_child(label)
		cards.append(icon)
	DirAccess.make_dir_recursive_absolute("res://builds/signature-furniture-review")
	var rendered=[]
	for species in range(16):
		var all_present=true
		for id in Signature.ids(species):
			if Furniture.texture(id)==null: all_present=false
		if not all_present: continue
		title.text=Signature.Animals.NAMES[species]+" · "+Signature.TYPES[species]+" · "+Signature.THEMES[species]
		var ids=Signature.ids(species)
		for i in range(6): cards[i].texture=Furniture.texture(ids[i])
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("res://builds/signature-furniture-review/"+Signature.Animals.IDS[species]+".png")
		rendered.append(Signature.Animals.IDS[species])
		Furniture.release_other_signatures((species+1)%16)
	print("SIGNATURE_GALLERY rendered: ",rendered)
	quit()
