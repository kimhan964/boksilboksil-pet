extends PopupPanel
signal id_pressed(id: int)
const Catalog=preload("res://scripts/animal_catalog.gd")
const Food=preload("res://scripts/food_catalog.gd")
const Icons=preload("res://scripts/ui_icons.gd")
var entries: Array=[]
var section=0
var source: PopupMenu
var history: Array=[]
var body: VBoxContainer
var heading: Label
var detail: Label
var portrait: TextureRect
var tabs: Array=[]
var friend_button: Button
var wardrobe_button: Button
var wardrobe_buttons: Array=[]
var color_buttons: Array=[]
var scroll_area: ScrollContainer
const Outfits=preload("res://scripts/outfit_catalog.gd")
const Wardrobe=preload("res://scripts/wardrobe_motion_art.gd")
const SECTIONS=[[38,23,39],[15],[32,33],[26,18,14,9,10,900]]
const ACTION_ICONS={38:"play-toys",23:"cursor-follow",39:"play-guide"}
const FOOD_GROUP_ICONS={"Species0":"meal-basic","Species1":"meal-hearty","Species2":"meal-snack","Species3":"meal-special"}
func add_item(text: String, id: int) -> void:
	entries.append({"text":text,"id":id,"disabled":false,"checked":false,"check":false,"submenu":""})
func add_check_item(text: String,id: int) -> void:
	add_item(text,id)
	entries[-1].check=true
func add_submenu_item(text: String,path: String,id: int) -> void:
	add_item(text,id)
	entries[-1].submenu=path
func add_separator() -> void: pass
func get_item_index(id: int) -> int:
	for i in range(entries.size()):
		if entries[i].id==id: return i
	return -1
func set_item_text(index: int,text: String) -> void:
	if index>=0: entries[index].text=text
func set_item_checked(index: int,value: bool) -> void:
	if index>=0: entries[index].checked=value
func set_item_disabled(index: int,value: bool) -> void:
	if index>=0: entries[index].disabled=value

static func box(color: String, radius: int=14) -> StyleBoxFlat:
	var style=StyleBoxFlat.new()
	style.bg_color=Color(color)
	style.set_corner_radius_all(radius)
	style.content_margin_left=14
	style.content_margin_right=14
	style.content_margin_top=10
	style.content_margin_bottom=10
	return style

func _ready() -> void:
	transparent=true
	transparent_bg=true
	size=Vector2i(440,646)
	var skin=preload("res://scripts/cozy_ui.gd").theme()
	theme=skin
	var column=VBoxContainer.new()
	column.add_theme_constant_override("separation",12)
	add_child(column)
	var top=HBoxContainer.new()
	column.add_child(top)
	portrait=TextureRect.new()
	portrait.custom_minimum_size=Vector2(74,82)
	portrait.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	portrait.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	top.add_child(portrait)
	var title_column=VBoxContainer.new()
	title_column.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	top.add_child(title_column)
	var eyebrow=Label.new()
	eyebrow.text="복슬복슬펫 · 함께하는 하루"
	eyebrow.add_theme_color_override("font_color",Color("85906c"))
	eyebrow.add_theme_font_size_override("font_size",12)
	title_column.add_child(eyebrow)
	heading=Label.new()
	preload("res://scripts/cozy_ui.gd").label(heading,"title")
	title_column.add_child(heading)
	detail=Label.new()
	detail.add_theme_font_size_override("font_size",12)
	title_column.add_child(detail)
	var close=make_button("닫기",func(): hide())
	close.custom_minimum_size=Vector2(50,36)
	close.size_flags_vertical=Control.SIZE_SHRINK_BEGIN
	top.add_child(close)
	var tab_row=HBoxContainer.new()
	column.add_child(tab_row)
	for i in range(4):
		var button=make_button(["함께하기","식탁 준비","집 꾸미기","목표·해금"][i],func():
			section=i
			source=null
			history.clear()
			rebuild())
		button.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		Icons.decorate(button,["together","table","home","journal"][i],20)
		button.add_theme_constant_override("h_separation",4)
		for state_name in ["normal","hover","pressed","disabled","focus"]:
			var tab_skin=skin.get_stylebox(state_name,"Button").duplicate()
			tab_skin.content_margin_left=6
			tab_skin.content_margin_right=6
			button.add_theme_stylebox_override(state_name,tab_skin)
		button.add_theme_font_size_override("font_size",preload("res://scripts/cozy_ui.gd").BODY_SIZE)
		tab_row.add_child(button)
		tabs.append(button)
	var scroll=ScrollContainer.new()
	scroll_area=scroll
	scroll.custom_minimum_size=Vector2(0,350)
	scroll.size_flags_vertical=Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	column.add_child(scroll)
	body=VBoxContainer.new()
	body.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation",8)
	scroll.add_child(body)
	var footer=HBoxContainer.new()
	column.add_child(footer)
	friend_button=make_button("친구 바꾸기",func(): open_source(get_node("Friends")))
	friend_button.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	footer.add_child(friend_button)
	wardrobe_button=make_button("옷장",func(): section=4; source=null; history.clear(); rebuild())
	wardrobe_button.custom_minimum_size=Vector2(88,44)
	wardrobe_button.tooltip_text="우리 동물이 입은 모습을 보고 의상 고르기"
	wardrobe_button.expand_icon=true
	wardrobe_button.add_theme_constant_override("icon_max_width",24)
	footer.add_child(wardrobe_button)
	footer.add_child(make_button("오늘은 안녕",func(): hide(); id_pressed.emit(3)))
	about_to_popup.connect(prepare)
	if OS.get_cmdline_user_args().has("--v1-action-album"): open_v1_action_album.call_deferred()

func set_friend_count(count: int) -> void:
	if friend_button!=null: friend_button.visible=count>1

func make_button(text: String, action: Callable) -> Button:
	var button=Button.new()
	button.text=text
	button.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	button.pressed.connect(action)
	return button

func prepare() -> void:
	var pet=get_parent()
	heading.text=Catalog.NAMES[pet.species]
	detail.text="%s  ·  교감 %d"%[pet.state.GROWTH_NAMES[pet.state.growth_stage(pet.species)],int(pet.state.play_affection.get(str(pet.species),0))]
	portrait.texture=pet.view.sprite.texture
	wardrobe_button.icon=Wardrobe.portrait(pet.species,"vest")
	source=null
	history.clear()
	rebuild()
	var screen=DisplayServer.screen_get_usable_rect(DisplayServer.get_screen_from_rect(Rect2i(position,size)))
	position=Vector2i(Vector2(position).clamp(Vector2(screen.position),Vector2((screen.end-size).max(screen.position))))

func open_v1_action_album() -> void:
	hide()
	show_v1_action_album.call_deferred()

func show_v1_action_album() -> void:
	var pet=get_parent()
	var app=pet.get_parent()
	var album=app.get_node_or_null("V1ActionAlbum")
	if album==null:
		album=preload("res://scripts/v1_action_album.gd").new()
		album.name="V1ActionAlbum"
		app.add_child(album)
	album.open_for(pet)

func open_source(next: PopupMenu) -> void:
	history.append(source)
	source=next
	rebuild()

func rebuild() -> void:
	wardrobe_buttons.clear()
	color_buttons.clear()
	if is_instance_valid(scroll_area):
		scroll_area.custom_minimum_size.y=180 if section in [1,2] else 350
		size=Vector2i(440,720 if section==4 else (460 if section in [1,2] else 646))
		if source!=null and source.name=="Foods":
			scroll_area.custom_minimum_size.y=310
			size.y=646
		call_deferred("fit_menu_to_screen")
	for child in body.get_children():
		body.remove_child(child)
		child.queue_free()
	for i in range(tabs.size()):
		var tab_skin=box("dce5d2" if i==section and source==null else "f2f0e9")
		tab_skin.border_color=Color("98a68b" if i==section and source==null else "e4dfd4")
		tab_skin.set_border_width_all(1)
		tab_skin.content_margin_left=6
		tab_skin.content_margin_right=6
		tabs[i].add_theme_stylebox_override("normal",tab_skin)
	if section==4 and source==null:
		add_wardrobe()
		return
	if source!=null:
		body.add_child(make_button("‹  돌아가기",func(): source=history.pop_back(); rebuild()))
		var pet=get_parent()
		if source.name=="Foods":
			var help=Label.new()
			help.text=pet.state.food_progress(pet.species)
			help.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
			body.add_child(help)
			var basic=int(Catalog.DEFAULT_MEALS[pet.species])
			var quick=make_button("기본 먹이 · "+Food.title_for(pet.species,basic),func(): hide(); pet.activity_requested.emit(100+basic))
			quick.disabled=not pet.state.food_available(pet.species,basic)
			style_action(quick)
			quick.icon=Food.icon_for(pet.species,basic)
			style_food_icon(quick)
			body.add_child(quick)
		for i in range(source.item_count):
			if source.is_item_separator(i): continue
			var item_index=i
			var model=source
			var button=make_button(("✓  " if model.is_item_checked(i) else "")+model.get_item_text(i),func():
				var path=model.get_item_submenu(item_index)
				if not path.is_empty(): open_source(model.get_node(path))
				else:
					hide()
					model.id_pressed.emit(model.get_item_id(item_index)))
			button.disabled=model.is_item_disabled(i)
			var food_id=model.get_item_id(i)-100
			if food_id>=0 and food_id<32:
				button.disabled=not pet.state.food_available(pet.species,food_id)
				button.text=("잠김 · " if button.disabled else "")+model.get_item_text(i)
				if int(pet.state.meals.get(str(pet.species),Catalog.DEFAULT_MEALS[pet.species]))==food_id: button.text+=" · 선택됨"
				button.text+="\n"+pet.state.food_hint(pet.species,food_id)
				button.icon=Food.icon_for(pet.species,food_id)
				button.expand_icon=true
				button.add_theme_constant_override("icon_max_width",44)
			style_action(button)
			if source.name=="Foods":
				var group_path=model.get_item_submenu(i)
				Icons.decorate(button,FOOD_GROUP_ICONS.get(group_path,"meal-basic"),44)
				style_food_icon(button)
			body.add_child(button)
		return
	if section in [0,3]:
		var album_button=make_button("행동 도감 · 움직임과 만나는 방법",open_v1_action_album)
		style_action(album_button)
		Icons.decorate(album_button,"journal",28)
		body.add_child(album_button)
	var caption=Label.new()
	caption.text=[
		"놀이감을 꺼내 클릭하거나 동물을 데려다 놓아 함께 놀아요.\n마우스 따라오기로 함께 산책해 보세요.",
		"메뉴를 골라 식탁을 준비해요.\n식탁을 클릭하거나 동물을 데려다 놓으면 이용해요.",
		"소파·식탁·조명 등 가구를 한곳에서 배치해요.\n드래그로 이동 · 우클릭으로 좌우 반전",
		"가구와 놀이감을 하나씩 모아 우리 집을 꾸며요."
	][section]
	caption.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	body.add_child(caption)
	if section!=3: add_section_actions()

	if section==0:
		var progress_hint=Label.new()
		progress_hint.text="놀이감 해금 · 함께 놀기 완료 횟수를 쌓아요.\n모든 친구의 활동을 합산하며, 열린 물품은 유지돼요."
		progress_hint.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		preload("res://scripts/cozy_ui.gd").label(progress_hint,"caption")
		body.add_child(progress_hint)
		for row in preload("res://scripts/play_catalog.gd").rows(get_parent().state,get_parent().species): add_play_card(row)
	if section==3:
		add_goal_summary()
		var rows=get_parent().state.unlock_rows(get_parent().species)
		for row in rows:
			if not row.earned: add_unlock_card(row)
		for row in rows:
			if row.earned: add_unlock_card(row)
		add_section_actions()

func add_goal_summary() -> void:
	var state=get_parent().state
	var card=PanelContainer.new()
	card.add_theme_stylebox_override("panel",box("e5eadd"))
	body.add_child(card)
	var column=VBoxContainer.new()
	column.add_theme_constant_override("separation",8)
	card.add_child(column)
	var title=Label.new()
	title.text="우리 집 교감 · %d"%state.home_points()
	preload("res://scripts/cozy_ui.gd").label(title,"body")
	column.add_child(title)
	var goal=Label.new()
	goal.text=state.goal_text(get_parent().species)
	goal.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	column.add_child(goal)
	var help=Label.new()
	help.text="놀이·돌봄·휴식·독서·음악의 완료 횟수로 열려요.\n모든 친구의 활동을 합산하고, 열린 물품은 유지돼요."
	if state.test_unlocks(): help.text+="\n검수용: 모두 사용 가능 · 아래는 일반 플레이 해금 조건"
	preload("res://scripts/cozy_ui.gd").label(help,"caption")
	help.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	column.add_child(help)
	var tip=Label.new()
	tip.text="같은 교감 행동은 8초, 식사·물·가구 이용은 45초 간격으로 기록해요."
	tip.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	preload("res://scripts/cozy_ui.gd").label(tip,"caption")
	body.add_child(tip)

func add_section_actions() -> void:
	for id in SECTIONS[section]:
		var index=get_item_index(id)
		if index<0: continue
		var item=entries[index]
		var text=("✓  " if item.checked else "")+item.text
		if item.disabled: text+="\n"+get_parent().state.action_hint(get_parent().species,id)
		if not item.submenu.is_empty(): text+="  ›"
		var button=make_button(text,func():
			if not item.submenu.is_empty(): open_source(get_node(item.submenu))
			else: hide(); id_pressed.emit.call_deferred(item.id))
		button.disabled=item.disabled
		if item.disabled: button.tooltip_text=get_parent().state.action_hint(get_parent().species,id)
		style_action(button)
		var section_icon=["together","table","home","journal"][section]
		Icons.decorate(button,ACTION_ICONS.get(id,section_icon),32 if ACTION_ICONS.has(id) else 28)
		body.add_child(button)


func style_action(button: Button) -> void:
	button.custom_minimum_size.y=44
	preload("res://scripts/cozy_ui.gd").button(button)
	button.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART

func style_food_icon(button: Button) -> void:
	button.custom_minimum_size.y=60
	button.expand_icon=true
	button.icon_alignment=HORIZONTAL_ALIGNMENT_LEFT
	button.alignment=HORIZONTAL_ALIGNMENT_CENTER
	button.add_theme_constant_override("icon_max_width",44)
	button.add_theme_constant_override("h_separation",12)

func choose_outfit(id: int) -> void:
	# Keep the wardrobe open and update both the pet and selected card.
	get_parent().menu_action(id)
	portrait.texture=get_parent().view.sprite.texture
	rebuild()

func fit_menu_to_screen() -> void:
	if DisplayServer.get_name()=="headless": return
	var usable=DisplayServer.screen_get_usable_rect(DisplayServer.get_screen_from_rect(Rect2i(position,size)))
	if size.y>usable.size.y-16: size.y=usable.size.y-16
	var target=Vector2i(Vector2(position).clamp(Vector2(usable.position),Vector2((usable.end-size).max(usable.position))))
	if position!=target: position=target

func add_wardrobe() -> void:
	var pet=get_parent()
	var note=Label.new()
	note.text=Catalog.NAMES[pet.species]+"의 작은 옷장 · 입은 모습을 보고 골라요."
	note.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	preload("res://scripts/cozy_ui.gd").label(note)
	body.add_child(note)
	var summary=Label.new()
	var current=Wardrobe.selected(pet.motion)
	summary.text="입고 있어요 · "+("기본 모습" if current.is_empty() else Wardrobe.STYLE_NAMES[Wardrobe.STYLES.find(current)])
	preload("res://scripts/cozy_ui.gd").label(summary,"caption")
	body.add_child(summary)
	var grid=GridContainer.new()
	grid.columns=2
	grid.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation",10)
	grid.add_theme_constant_override("v_separation",10)
	body.add_child(grid)
	for style in range(4):
		var style_id="" if style==0 else str(Wardrobe.STYLES[style-1])
		var selected=current==style_id
		var card=PanelContainer.new()
		card.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		var paper=box("eef2e7" if selected else "fffdf8",12)
		paper.border_color=Color("98a68b" if selected else "e4dfd4")
		paper.set_border_width_all(2 if selected else 1)
		card.add_theme_stylebox_override("panel",paper)
		grid.add_child(card)
		var column=VBoxContainer.new()
		column.add_theme_constant_override("separation",6)
		card.add_child(column)
		var image=TextureRect.new()
		image.custom_minimum_size=Vector2(0,112)
		image.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
		image.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		image.texture=Wardrobe.basic_portrait(pet.motion) if style==0 else Wardrobe.portrait(pet.species,style_id)
		column.add_child(image)
		var title=Label.new()
		title.text="기본 모습" if style==0 else Wardrobe.STYLE_NAMES[style-1]
		title.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		preload("res://scripts/cozy_ui.gd").label(title)
		title.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		column.add_child(title)
		var ready=style==0 or (ProjectSettings.get_setting("testing/wardrobe_v3",false) and pet.motion.growth_stage>0 and image.texture!=null)
		var caption="입고 있어요" if selected else ("기본으로" if style==0 else "입기")
		if not ready: caption="성장 후 준비 중" if pet.motion.growth_stage==0 else "업데이트 준비 중"
		var button=make_button(caption,func(): choose_outfit(410+style))
		style_action(button)
		button.custom_minimum_size.y=40
		button.disabled=selected or not ready
		column.add_child(button)
		wardrobe_buttons.append(button)
	var hint=Label.new()
	hint.text="동물별로 저장해요 · 성체 의상 동작 검수 중"
	hint.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	preload("res://scripts/cozy_ui.gd").label(hint,"caption")
	body.add_child(hint)

func add_unlock_card(row: Dictionary) -> void:
	var card=PanelContainer.new()
	card.add_theme_stylebox_override("panel",box("f1f4ec" if row.open else "ffffff",12))
	body.add_child(card)
	var column=VBoxContainer.new()
	column.add_theme_constant_override("separation",7)
	card.add_child(column)
	var title=Label.new()
	var title_row=HBoxContainer.new()
	title_row.add_theme_constant_override("separation",12)
	column.add_child(title_row)
	var thumb=TextureRect.new()
	thumb.texture=preload("res://scripts/furniture_catalog.gd").texture(str(row.id).trim_prefix("home_"))
	thumb.custom_minimum_size=Vector2(48,48)
	thumb.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	thumb.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	thumb.modulate=Color.WHITE if row.open else Color(.75,.75,.75,.7)
	title_row.add_child(thumb)
	title.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	title.text=("해금 완료  ·  " if row.earned else ("검수용 열림  ·  " if row.open else "해금 준비  ·  "))+row.get("category","가구")+" · "+row.title
	title.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	title_row.add_child(title)
	var hint=Label.new()
	hint.text=row.hint
	hint.add_theme_font_size_override("font_size",12)
	hint.add_theme_color_override("font_color",Color("817d73"))
	hint.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	column.add_child(hint)
	var bar=ProgressBar.new()
	bar.custom_minimum_size.y=7
	bar.show_percentage=false
	bar.value=row.progress*100
	column.add_child(bar)

func add_play_card(row: Dictionary) -> void:
	var card=PanelContainer.new()
	card.add_theme_stylebox_override("panel",box("f1f4ec" if row.open else "ffffff",12))
	body.add_child(card)
	var line=HBoxContainer.new()
	line.add_theme_constant_override("separation",12)
	card.add_child(line)
	var picture=TextureRect.new()
	picture.texture=preload("res://scripts/play_catalog.gd").icon(row.id)
	picture.custom_minimum_size=Vector2(52,60)
	picture.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	line.add_child(picture)
	var text_column=VBoxContainer.new()
	text_column.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	text_column.add_theme_constant_override("separation",5)
	line.add_child(text_column)
	for text in [row.title,row.description,row.hint]:
		var label=Label.new()
		label.text=text
		label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
		preload("res://scripts/cozy_ui.gd").label(label,"body" if text==row.title else "caption")
		text_column.add_child(label)
	if not row.open:
		var progress=ProgressBar.new()
		progress.custom_minimum_size.y=7
		progress.show_percentage=false
		progress.value=row.progress*100
		text_column.add_child(progress)
