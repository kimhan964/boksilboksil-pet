extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Catalog=preload("res://scripts/animal_catalog.gd")
class ReviewView extends View:
	func prewarm_current_art():pass
class ReplayPet extends Pet:
	var replay_cursor=Vector2(128,120)
	func update_mouse_region():pass
	func update_hover(delta: float, point: Vector2=Vector2.INF):super.update_hover(delta,replay_cursor if point==Vector2.INF else point)
var output=""
var evidence=[]
func _initialize():call_deferred("run")
func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	ProjectSettings.set_setting("commerce/enabled",false);Engine.max_fps=0
	root.position=Vector2i(-32000,-32000)
	var vp=SubViewport.new();vp.size=Vector2i(256,224);vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	RenderingServer.set_default_clear_color(Color.WHITE)
	var dot=Polygon2D.new();dot.color=Color("dc785a");dot.z_index=100
	var circle=PackedVector2Array()
	for n in range(16):circle.append(Vector2(cos(n*TAU/16),sin(n*TAU/16))*2)
	dot.polygon=circle;vp.add_child(dot)
	for species in [0,9,10,8,7,6,4,3]:
		for scene in ["pet","more","hug","five","watch","peace"]:
			var p=ReplayPet.new();p.menu=PopupMenu.new();p.ball_window=Window.new();p.view=ReviewView.new();p.view.motion=p.motion;vp.add_child(p.view);p.monitor_timer=-10000
			var m=p.motion;m.species=species;m.growth_stage=2;m.growth_scale=1;m.autonomy=false;m.rabbit_pilot=species==0;m.smooth_walk_enabled=species>0;m.feet=Vector2(128,190);m.target=m.feet;m.bounds=Rect2(30,30,200,190);m.rng.seed=123;m.affection=10
			p.advance_frame(0);var box=p.view.visible_pet_bounds();var origin=box.position+box.size*Vector2(.5,.2);p.replay_cursor=origin;p.requests.cursor(p,origin,0)
			if scene=="more":
				p.begin_pointer(origin)
				for n in range(120):p.move_pointer(origin+Vector2(sin(n*TAU/30)*12,0),1.0/60);p.advance_frame(1.0/60)
				p.release_pointer();p.advance_frame(1.0/60)
			elif scene=="peace":
				for n in range(8):p.begin_pointer(origin);p.release_pointer();p.advance_frame(.1)
				for n in range(125):p.advance_frame(1.0/60)
			else:p.requests.start(p,scene)
			for frame in range(360):
				var t=frame/60.0
				if scene in ["pet","hug","five"] and frame<120:p.replay_cursor=m.feet+Vector2(10,0) if frame<60 else p.replay_cursor.move_toward(origin,100.0/60)
				if scene in ["pet","more","peace"]:
					if frame==120:p.begin_pointer(origin)
					if frame>=120 and frame<240:
						p.replay_cursor=origin+Vector2(sin((frame-120)*TAU/30)*12,0);p.move_pointer(p.replay_cursor,1.0/60)
					if frame==240:p.release_pointer()
				elif scene=="hug":
					if frame==120:p.begin_pointer(origin)
					if frame>=120 and frame<300:
						p.replay_cursor=origin+Vector2(0,-minf(75,(frame-120)*3));p.move_pointer(p.replay_cursor,1.0/60)
					if frame==300:p.release_pointer()
				elif scene=="five" and frame==150:p.begin_pointer(origin);p.release_pointer()
				elif scene=="watch":p.replay_cursor=p.view.visible_pet_bounds().get_center()+p.view.position+Vector2(p.position) if frame>90 else Vector2(205,125)
				p.advance_frame(1.0/60);dot.position=p.replay_cursor
				if frame%5==0:
					await process_frame;await RenderingServer.frame_post_draw
					var name="%s-%s-%03d.png"%[Catalog.IDS[species],scene,frame/5]
					vp.get_texture().get_image().save_png(output.path_join(name))
					var success_text=p.requests.success_words(m)
					evidence.append({"file":name,"scene":scene,"species":species,"frame":frame,"request":p.requests.kind,"stage":p.requests.stage,"phrase":success_text if not success_text.is_empty() else p.requests.last_phrase,"success_text":success_text,"voice_text":m.voice_text,"reaction_words":m.reaction_words,"successes":p.requests.successes,"carried":m.carried,"comfort":p.requests.comfort_left,"action":p.view.generated_sample.action})
			p.view.free();p.menu.free();p.ball_window.free();p.free()
	FileAccess.open(output.path_join("evidence.json"),FileAccess.WRITE).store_string(JSON.stringify(evidence,"  "))
	print("REQUEST_PREVIEW PASS frames=",evidence.size());quit()
