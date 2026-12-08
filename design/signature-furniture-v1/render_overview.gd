extends SceneTree
const Furniture=preload("res://scripts/furniture_catalog.gd")
const Signature=preload("res://scripts/signature_furniture.gd")
func _initialize() -> void: call_deferred("run")
func run() -> void:
	root.size=Vector2i(1260,1000)
	root.title="16가지 동물 · MBTI 인테리어"
	root.theme=preload("res://scripts/cozy_ui.gd").theme()
	var paper=ColorRect.new()
	paper.color=Color("faf8f3")
	paper.size=Vector2(1260,1000)
	root.add_child(paper)
	var heading=Label.new()
	heading.text="동물 · MBTI에 어울리는 우리 집"
	heading.position=Vector2(28,18)
	heading.add_theme_font_size_override("font_size",24)
	root.add_child(heading)
	var grid=GridContainer.new()
	grid.columns=4
	grid.position=Vector2(28,65)
	grid.add_theme_constant_override("h_separation",18)
	grid.add_theme_constant_override("v_separation",12)
	root.add_child(grid)
	for species in range(16):
		var card=VBoxContainer.new()
		card.custom_minimum_size=Vector2(287,218)
		grid.add_child(card)
		var icon=TextureRect.new()
		icon.custom_minimum_size=Vector2(287,166)
		icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.texture=Furniture.texture(Signature.key(species,"sofa"))
		icon.material=Furniture.material()
		card.add_child(icon)
		var name=Label.new()
		name.text=Signature.Animals.NAMES[species].split(" · ")[1]+" · "+Signature.TYPES[species]
		name.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		card.add_child(name)
		var theme_name=Label.new()
		theme_name.text=Signature.THEMES[species]
		theme_name.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		theme_name.add_theme_color_override("font_color",Color("6a7862"))
		card.add_child(theme_name)
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("res://builds/signature-furniture-review/overview.png")
	quit()
