extends SceneTree
const Main=preload("res://scripts/main.gd")
const Pet=preload("res://scripts/desktop_pet.gd")
class MemoryState extends "res://scripts/pet_state.gd":
 func load_game():pass
 func save_game():pass
class ReviewApp extends "res://scripts/main.gd":
 func _ready():pass
 func _process(_delta):pass
class OfflineAccess extends "res://scripts/commerce_access.gd":
 func _request(_kind:String,_path:String,_data:Dictionary={},_bearer:String="",_method:int=HTTPClient.METHOD_POST):pass
var output=""
var records=[]
var checks=0
func ck(ok,label):
 checks+=1
 assert(ok,label)
func _initialize():call_deferred("run")
func capture(win:Window,name:String):
 var prior=win.get_parent()
 var vp=SubViewport.new();vp.size=win.size;vp.transparent_bg=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;vp.gui_embed_subwindows=true;root.add_child(vp)
 win.hide();win.popup_window=false;win.force_native=false;win.transient=false;win.exclusive=false;win.reparent(vp);win.position=Vector2i.ZERO;win.show();win.position=Vector2i.ZERO
 print("CAP ",name," embedded=",win.is_embedded()," pos=",win.position," visible=",win.visible," size=",win.size)
 for i in range(4):
  await process_frame
  if vp.size!=win.size:vp.size=win.size
  win.show();win.position=Vector2i.ZERO
  await RenderingServer.frame_post_draw
 if name in ["menu_0","meal_groups"]:
  for c in win.find_children("*","Button",true,false):
   if c.text in ["친구 바꾸기","오늘은 안녕"]:print("FOOTER ",name," ",c.text," ",c.get_global_rect()," visible=",c.is_visible_in_tree())
 if name=="menu_0":
  var g=win.find_child("CuteGarland",true,false)
  if output.ends_with("after"):
   ck(is_equal_approx(g.get_child(0).get_global_rect().position.y,6),"6px garland top")
   ck(is_equal_approx(g.get_parent().get_child(1).get_global_rect().position.y-g.get_child(0).get_global_rect().end.y,6),"6px header gap")
 var im=vp.get_texture().get_image();ck(im!=null and not im.is_invisible() and im.get_size().x>50,"capture "+name);im.save_png(output.path_join(name+".png"));records.append({"name":name,"width":im.get_width(),"height":im.get_height()});win.hide();win.reparent(prior);vp.queue_free()
 await process_frame
func run():
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--render-output="):output=arg.trim_prefix("--render-output=")
 ck(not output.is_empty() and OS.get_user_data_dir().replace("\\","/").begins_with(output.replace("\\","/")),"isolated data")
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 root.position=Vector2i(-32000,-32000);root.size=Vector2i(1,1);Engine.max_fps=120
 var app=ReviewApp.new();app.state=MemoryState.new();app.state.guide_seen=true;app.state.selected=5;app.state.growth={"5":36};app.app_theme=preload("res://scripts/cozy_ui.gd").theme();root.add_child(app)
 app.build_props();app.choose_friend(5);app.set_process(false);app.pet.set_process(false);app.pet.motion.autonomy=false;app.pet.hide();app.pet.view.refresh()
 var room=preload("res://scripts/furniture_room.gd").new();room.app=app;app.add_child(room);app.furniture_room=room;room.set_process(false)
 var menu=app.pet.menu;menu.add_item("계정·이용권 확인",900);menu.prepare()
 for section in range(4):
  menu.source=null;menu.section=section;menu.rebuild();await capture(menu,"menu_"+str(section))
 menu.source=menu.get_node("Foods");menu.rebuild();await capture(menu,"meal_groups")
 var food_group=menu.get_node("Foods").get_child(0);menu.source=food_group;menu.rebuild();await capture(menu,"meal_items")
 menu.source=menu.get_node("Friends");menu.rebuild();await capture(menu,"friends")
 menu.source=menu.get_node("Outfits");menu.rebuild();await capture(menu,"wardrobe_existing_hidden_route")
 room.open("home");await process_frame;await capture(room.panel,"furniture")
 room.open("home");room.space_picker.select(1);await capture(room.panel,"activity_space")
 room.open("toys");await capture(room.panel,"toys")
 var piece=room.pieces.get("table")
 if piece!=null:piece.open_size_editor();await capture(piece.size_editor,"furniture_size")
 var album=preload("res://scripts/v1_action_album.gd").new();app.add_child(album);album.open_for(app.pet);await create_timer(2.5).timeout;await capture(album,"album");album.hide()
 app.show_gift(5,["bowl","basket"]);app.advance_gift_notices(0)
 if is_instance_valid(app.gift_notice):await capture(app.gift_notice,"notice")
 app.show_info("사용법 · 함께 놀아요","놀이감을 꺼내 클릭하거나 친구를 데려다 놓아요.\n마우스 따라오기로 함께 산책해 보세요.");await capture(app.info,"help")
 var access=OfflineAccess.new();app.add_child(access);access.begin();access.show_account("구매·등록한 동물만 만나볼 수 있어요.\n계정 연결 후 이용권을 다시 확인해 주세요.");await capture(access.panel,"account");ck(not access.permits(5),"appearance cannot unlock account");access.free()
 var manager=preload("res://scripts/animal_pack_manager.gd").new();app.add_child(manager);manager.species_id="fox";manager.startup=false;manager.make_panel(5);manager.status.text="친구의 그림을 데려오고 있어요…";manager.progress.value=48;manager.retry.disabled=true;await capture(manager.panel,"download");ck(manager.retry.disabled,"disabled preserved");manager.free()
 # Callback contracts: use an isolated sink; no commerce, saves or actual action dispatch.
 menu.id_pressed.disconnect(app.pet.menu_action);var selected=[];menu.id_pressed.connect(func(id):selected.append(id));menu.source=null;menu.section=0;menu.rebuild()
 for child in menu.body.get_children():
  if child is Button and ("마우스 따라오기" in child.text):child.pressed.emit();await process_frame;ck(selected[-1]==23,"follow callback")
 if output.ends_with("after"):
  var icons=preload("res://scripts/ui_icons.gd")
  for id in ["play-toys","cursor-follow","play-guide","meal-basic","meal-hearty","meal-snack","meal-special","check-v1","secure-v1"]:ck(icons.texture(id)!=null,"icon "+id)
  ck(app.app_theme.default_font.get_font_name().contains("Pretendard"),"bundled font")
  for tab in menu.tabs:ck(tab.icon.get_width()==30,"30px tab icon")
  for child in menu.body.get_children():
   if child is Button:
    ck(child.icon.get_width()==40,"40px list icon")
    ck(child.alignment==HORIZONTAL_ALIGNMENT_LEFT,"left-aligned list label")
  ck(menu.friend_button.icon.get_width()==26,"26px footer icon")
  var banner=menu.find_child("CuteGarland",true,false)
  ck(banner!=null and banner.get_child(0).size.y==40,"40px repeated garland")
  ck(menu.heading.get_global_rect().position.y>=banner.get_global_rect().end.y,"garland does not overlap heading")

  for child in menu.body.get_children():
   if child is Button:ck(not "✓" in child.text and not "★" in child.text,"no emoji markers")
 FileAccess.open(output.path_join("render-records.json"),FileAccess.WRITE).store_string(JSON.stringify({"checks":checks,"screens":records},"\t"));print("UI14_RENDER PASS screens=",records.size()," checks=",checks);quit()
