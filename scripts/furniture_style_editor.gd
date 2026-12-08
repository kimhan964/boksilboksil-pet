extends Window
## Draft-only preview: changing a swatch does not change placed furniture until Apply.
const Catalog=preload("res://scripts/furniture_catalog.gd")
const UI=preload("res://scripts/cozy_ui.gd")
var room
var item_id="sofa"
var draft: Dictionary
var preview: TextureRect
var design_picker: OptionButton
var colors: Array=[]
var apply_button: Button
func _init() -> void:
	visible=false
	force_native=true
func _ready() -> void:
	transient=false
	always_on_top=true
	unresizable=true
	title="가구 꾸미기"
	var single_design=Catalog.design_names(item_id).size()==1
	size=Vector2i(430,520 if single_design else 600)
	theme=room.app.app_theme
	draft=Catalog.normalize_style(room.app.state.furniture_styles.get(item_id,{}))
	draft.design=clampi(draft.design,0,Catalog.design_names(item_id).size()-1)
	close_requested.connect(hide)
	visibility_changed.connect(func(): room.app.request_layer_order())
	var bg=ColorRect.new()
	bg.color=Color("faf8f3")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var margin=MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left","right","top","bottom"]: margin.add_theme_constant_override("margin_"+side,20)
	add_child(margin)
	var col=VBoxContainer.new()
	col.add_theme_constant_override("separation",12)
	margin.add_child(col)
	var heading=Label.new()
	heading.text=Catalog.display_name(item_id) if single_design else "우리 집에 어울리게"
	UI.label(heading,"title")
	col.add_child(heading)
	var card=PanelContainer.new()
	card.add_theme_stylebox_override("panel",UI.box("fffdf8",16))
	col.add_child(card)
	preview=TextureRect.new()
	preview.custom_minimum_size=Vector2(0,176)
	preview.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	preview.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	preview.material=Catalog.material()
	card.add_child(preview)
	var design_label=Label.new()
	design_label.text="디자인"
	design_label.visible=not single_design
	UI.label(design_label)
	col.add_child(design_label)
	design_picker=OptionButton.new()
	design_picker.custom_minimum_size.y=44
	UI.button(design_picker)
	for name in Catalog.design_names(item_id): design_picker.add_item(name)
	design_picker.selected=draft.design
	design_picker.disabled=design_picker.item_count==1
	design_picker.visible=not single_design
	design_picker.item_selected.connect(func(index): draft.design=index; refresh())
	col.add_child(design_picker)
	var color_label=Label.new()
	color_label.text="색상"
	UI.label(color_label)
	col.add_child(color_label)
	var grid=GridContainer.new()
	grid.columns=3
	grid.add_theme_constant_override("h_separation",8)
	grid.add_theme_constant_override("v_separation",8)
	col.add_child(grid)
	for i in range(Catalog.COLOR_NAMES.size()):
		var button=Button.new()
		button.text=Catalog.COLOR_NAMES[i]
		button.custom_minimum_size=Vector2(0,42)
		button.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		button.toggle_mode=true
		UI.button(button)
		button.pressed.connect(func(): draft.color=i; refresh())
		grid.add_child(button)
		colors.append(button)
	var hint=Label.new()
	hint.text="미리 보고 적용해요. 가구마다 따로 저장돼요."
	UI.label(hint,"caption")
	col.add_child(hint)
	var spacer=Control.new()
	spacer.size_flags_vertical=Control.SIZE_EXPAND_FILL
	col.add_child(spacer)
	var actions=HBoxContainer.new()
	actions.add_theme_constant_override("separation",8)
	col.add_child(actions)
	var cancel=Button.new()
	cancel.text="취소"
	cancel.custom_minimum_size=Vector2(96,44)
	cancel.pressed.connect(hide)
	UI.button(cancel)
	actions.add_child(cancel)
	apply_button=Button.new()
	apply_button.text="적용하기"
	apply_button.custom_minimum_size.y=44
	apply_button.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	UI.button(apply_button)
	apply_button.pressed.connect(func(): room.set_furniture_style(item_id,draft); hide())
	actions.add_child(apply_button)
	refresh()
func refresh() -> void:
	preview.texture=Catalog.texture(item_id,draft.design)
	Catalog.apply_style(preview.material,draft,item_id)
	for i in range(colors.size()):
		var color=Color("f2f0e9") if i==0 else Catalog.COLORS[i].lightened(.46)
		var normal=UI.box(color.to_html(false),10)
		normal.border_color=Color("7c906d") if i==draft.color else Color("e4dfd4")
		normal.set_border_width_all(2 if i==draft.color else 1)
		colors[i].add_theme_stylebox_override("normal",normal)
		colors[i].add_theme_stylebox_override("pressed",normal)
		colors[i].set_pressed_no_signal(i==draft.color)
		colors[i].tooltip_text=Catalog.COLOR_NAMES[i]+(" · 선택됨" if i==draft.color else "")
