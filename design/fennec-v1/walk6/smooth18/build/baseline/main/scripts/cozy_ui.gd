extends RefCounted
const PAPER="fff8ee"
const INK="4a3a33"
const SAGE="e3f0e5"
const BODY_SIZE=14
const CAPTION_SIZE=12
const TITLE_SIZE=20
const Icons=preload("res://scripts/ui_icons.gd")
static var skin: Theme
static func label(target: Label,role: String="body") -> void:
 target.add_theme_font_size_override("font_size",TITLE_SIZE if role=="title" else (CAPTION_SIZE if role=="caption" else BODY_SIZE))
 target.add_theme_color_override("font_color",Color(INK))
 target.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
 target.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
 if role=="title" and theme().has_font("title","Label"):target.add_theme_font_override("font",theme().get_font("title","Label"))
static func button(target: Button) -> void:
 target.add_theme_font_size_override("font_size",BODY_SIZE)
 target.alignment=HORIZONTAL_ALIGNMENT_CENTER
 decorate(target)
static func box(color: String,radius: int=24) -> StyleBoxFlat:
 var style=StyleBoxFlat.new();style.bg_color=Color(color);style.set_corner_radius_all(radius)
 style.border_color=Color("b9d3bd" if color in [SAGE,"dce5d2","e4ebdc"] else "e6d9c6");style.set_border_width_all(1);style.anti_aliasing=true;style.anti_aliasing_size=1.5
 style.content_margin_left=14;style.content_margin_right=14;style.content_margin_top=10;style.content_margin_bottom=10
 style.shadow_color=Color("4a3a3310");style.shadow_size=2;style.shadow_offset=Vector2(0,1)
 return style
static func outer_box() -> StyleBoxFlat:
 var b=box("fffefb",24);b.border_color=Color("cbb8a3");b.set_border_width_all(2);return b
static func icon_for(words: String) -> String:
 if "잠김" in words or "이용권" in words or "계정" in words:return "secure-v1"
 if "✓" in words or "선택됨" in words or "마치기" in words or "알겠" in words:return "check-v1"
 if "★" in words:return "sparkle-v1"
 if "놀이감" in words:return "play-toys"
 if "따라오" in words:return "cursor-follow"
 if "놀기 안내" in words:return "play-guide"
 if "기본 요리" in words or "기본 먹이" in words:return "meal-basic"
 if "든든" in words:return "meal-hearty"
 if "간식과 차" in words:return "meal-snack"
 if "별미" in words:return "meal-special"
 if "다운로드" in words or "데려오" in words:return "download-v1"
 if "성장" in words or "자랐" in words:return "grow-v1"
 if "교감" in words or "친밀" in words:return "friendship-v1"
 if "잠" in words or "쉬기" in words:return "sleep-v1"
 if "식탁" in words:return "table"
 if "간식" in words or "음식" in words:return "snack-v1"
 if "옷" in words or "의상" in words:return "decorate-v1"
 if "보관" in words or "치우기" in words:return "storage-v1"
 if "사용시간" in words or "시간" in words:return "time-v1"
 if "활동 공간" in words or "크기" in words or "설정" in words:return "settings-v1"
 if "가구" in words or "배치" in words:return "furniture-v1"
 if "도감" in words or "기록" in words:return "journal"
 if "안내" in words or "가이드" in words:return "help-v1"
 if "사용법" in words or "취향" in words:return "faq-v1"
 if "목표" in words:return "clover-v1"
 if "선물" in words or "새로운 생활" in words:return "gift-v1"
 if "친구" in words or "함께" in words:return "pet-v1"
 if "재생" in words:return "start-v1"
 if "일시 정지" in words:return "time-v1"
 if "닫기" in words or "안녕" in words:return "cloud-v1"
 return "sparkle-v1"
static func decorate(target: Button,id: String="",pixels: int=26) -> void:
 var words=target.text
 Icons.decorate(target,id if not id.is_empty() else icon_for(words),pixels)
 target.text=words.replace("✓","").replace("★","").strip_edges()
static func picture(id: String,size: int=28) -> TextureRect:
 var p=TextureRect.new();p.texture=Icons.texture(id);p.custom_minimum_size=Vector2(size,size);p.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;p.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED;p.mouse_filter=Control.MOUSE_FILTER_IGNORE
 return p
static func garland(parent: Node) -> void:
 # Repeat one proportional strip at 40px, with 6px top and header spacing.
 var margin=MarginContainer.new();margin.name="CuteGarland";margin.mouse_filter=Control.MOUSE_FILTER_IGNORE
 margin.add_theme_constant_override("margin_left",4);margin.add_theme_constant_override("margin_right",4)
 margin.add_theme_constant_override("margin_top",6)
 # Account for the existing parent's gap without changing its other rows.
 if parent is VBoxContainer:margin.add_theme_constant_override("margin_bottom",6-parent.get_theme_constant("separation"))
 margin.size_flags_horizontal=Control.SIZE_EXPAND_FILL;parent.add_child(margin)
 # Existing panel padding differs by screen; keep the strip 6px from the window top.
 var align_top=func():margin.add_theme_constant_override("margin_top",6-roundi(parent.get_global_rect().position.y))
 parent.item_rect_changed.connect(align_top);align_top.call_deferred()
 var im=Icons.texture("garland-strip-v1").get_image();im.resize(roundi(im.get_width()*40.0/im.get_height()),40,Image.INTERPOLATE_LANCZOS)
 var p=TextureRect.new();p.texture=ImageTexture.create_from_image(im);p.custom_minimum_size=Vector2(0,40)
 p.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;p.stretch_mode=TextureRect.STRETCH_TILE;p.mouse_filter=Control.MOUSE_FILTER_IGNORE
 margin.add_child(p)
static func dialog_header(dialog: AcceptDialog,id: String) -> void:
 var b=outer_box();b.content_margin_top=96;dialog.add_theme_stylebox_override("panel",b)
 var header=Node2D.new();dialog.add_child(header)
 var banner=VBoxContainer.new();banner.position=Vector2(14,0);header.add_child(banner);garland(banner)
 var p=picture(id,36);p.position=Vector2(18,52);p.size=Vector2(36,36);header.add_child(p)
 var resize_banner=func():banner.size=Vector2(dialog.size.x-28,52)
 dialog.size_changed.connect(resize_banner);resize_banner.call()
static func heading(parent: Node,words: String,id: String="") -> Label:
 var row=HBoxContainer.new();row.add_theme_constant_override("separation",8);parent.add_child(row);row.add_child(picture(icon_for(words) if id.is_empty() else id,28))
 var title=Label.new();title.text=words;title.size_flags_horizontal=Control.SIZE_EXPAND_FILL;title.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;label(title,"title");row.add_child(title);return title
static func badge(target: Button,id: String) -> void:
 var p=picture(id,18);p.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT);p.position=Vector2(-24,5);p.size=Vector2(18,18);target.add_child(p)
static func load_font(path: String) -> Font:
 var f=FontFile.new();f.data=FileAccess.get_file_as_bytes(path)
 return f
static func theme() -> Theme:
 if skin!=null:return skin
 skin=Theme.new();var fallback=SystemFont.new();fallback.font_names=PackedStringArray(["Malgun Gothic","sans-serif"])
 var font=load_font("res://assets/ui-cute-fonts/PretendardVariable.woff2");font.fallbacks=[fallback];skin.default_font=font;skin.default_font_size=BODY_SIZE
 var title=load_font("res://assets/ui-cute-fonts/MaruBuri-Regular.woff2");title.fallbacks=[font];skin.set_font("title","Label",title)
 for type in ["Button","OptionButton","CheckBox","CheckButton"]:
  for state in ["normal","hover","pressed","disabled","focus"]:
   var color={"normal":"fffefb","hover":SAGE,"pressed":SAGE,"disabled":"eee9df","focus":"fffefb00"}[state];var b=box(color,24)
   if state=="disabled":b.border_color=Color("e6d9c6");b.shadow_size=0
   if state=="pressed":b.shadow_size=1;b.shadow_offset=Vector2(0,1)
   if state=="focus":b.border_color=Color("b9d3bd");b.shadow_size=0
   skin.set_stylebox(state,type,b)
  for key in ["font_color","font_hover_color","font_pressed_color","font_focus_color"]:skin.set_color(key,type,Color(INK))
  skin.set_color("font_disabled_color",type,Color("8c8176"))
  skin.set_constant("h_separation",type,7)
 for type in ["CheckBox","CheckButton","PopupMenu"]:
  for n in ["checked","radio_checked","checked_disabled","radio_checked_disabled"]:skin.set_icon(n,type,Icons.small("check-v1",18))
  for n in ["unchecked","radio_unchecked","unchecked_disabled","radio_unchecked_disabled"]:skin.set_icon(n,type,Icons.small("cloud-v1",18))
 skin.set_icon("arrow","OptionButton",Icons.small("clover-v1",14))
 for type in ["Label","PopupMenu","LineEdit","SpinBox","TextEdit"]:skin.set_color("font_color",type,Color(INK));skin.set_color("font_hover_color",type,Color(INK))
 for type in ["Panel","PanelContainer","AcceptDialog","PopupPanel","PopupMenu"]:skin.set_stylebox("panel",type,box("fffefb",24))
 for type in ["AcceptDialog","PopupPanel","PopupMenu"]:skin.set_stylebox("panel",type,outer_box())
 skin.set_stylebox("hover","PopupMenu",box(SAGE,16));skin.set_color("font_disabled_color","PopupMenu",Color("8c8176"))
 for type in ["LineEdit","TextEdit"]:
  for state in ["normal","focus","read_only"]:skin.set_stylebox(state,type,box("fffefb",16))
  skin.set_color("caret_color",type,Color(INK));skin.set_color("selection_color",type,Color("a9c6b2"))
 for type in ["HSlider","VSlider","HScrollBar","VScrollBar","ProgressBar"]:
  for state in ["slider","scroll","scroll_focus","background","fill","grabber_area","grabber_area_highlight","grabber","grabber_highlight","grabber_pressed"]:
   var b=box(SAGE if state in ["fill","grabber_area","grabber_area_highlight","grabber","grabber_highlight","grabber_pressed"] else "f6efe2",8);b.shadow_size=0;b.content_margin_top=3;b.content_margin_bottom=3;b.content_margin_left=3;b.content_margin_right=3;skin.set_stylebox(state,type,b)
 for type in ["HSlider","VSlider"]:
  for n in ["grabber","grabber_highlight","grabber_disabled"]:skin.set_icon(n,type,Icons.small("clover-v1",20))
 return skin
