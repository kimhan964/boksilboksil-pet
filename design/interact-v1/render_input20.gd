extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Catalog=preload("res://scripts/animal_catalog.gd")
class ReviewView extends View:
	func prewarm_current_art():pass
class ReplayPet extends Pet:
	var replay_cursor=Vector2(128,140)
	func update_mouse_region():pass
	func update_hover(delta: float, point: Vector2=Vector2.INF):
		super.update_hover(delta,replay_cursor if point==Vector2.INF else point)
var output=""
var evidence=[]
var vp
func _initialize():call_deferred("run")
func click_at(p):
	# Cursor already arrived through the per-frame speed-limited path.
	p.begin_pointer(p.replay_cursor);p.move_pointer(p.replay_cursor,0);p.release_pointer()

func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	ProjectSettings.set_setting("commerce/enabled",false);Engine.max_fps=0
	root.position=Vector2i(-32000,-32000)
	vp=SubViewport.new();vp.size=Vector2i(256,224);vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	RenderingServer.set_default_clear_color(Color.WHITE)
	var dot=Polygon2D.new();dot.color=Color("dc785a");dot.z_index=100
	var circle=PackedVector2Array()
	for n in range(16):circle.append(Vector2(cos(n*TAU/16),sin(n*TAU/16))*2)
	dot.polygon=circle;vp.add_child(dot)
	for species in [0,1,2,3,4,5,8,15]:
		var p=ReplayPet.new();p.menu=PopupMenu.new();p.ball_window=Window.new();p.view=ReviewView.new();p.view.motion=p.motion;vp.add_child(p.view);p.monitor_timer=-10000
		var m=p.motion;m.species=species;m.growth_stage=2;m.growth_scale=1;m.autonomy=false;m.rabbit_pilot=species==0;m.smooth_walk_enabled=species>0;m.feet=Vector2(128,190);m.target=m.feet;m.bounds=Rect2(0,0,1200,800);m.rng.seed=123
		p.advance_frame(0);var origin=Vector2(128,145);p.replay_cursor=origin
		for frame in range(1110):
			var t=frame/60.0
			if frame==0:p.begin_pointer(origin)
			if frame<180:
				p.replay_cursor=origin+Vector2(sin(t*TAU*1.3)*12,0)
				p.move_pointer(p.replay_cursor,1.0/60)
			if frame==180:p.release_pointer()
			if frame>=180:
				var box=p.view.visible_pet_bounds()
				var uv=Vector2(.65,.65) if frame<260 else Vector2(.5,.2)
				var destination=Vector2(p.position)+p.view.position+box.position+box.size*uv
				if frame>=750:destination=origin+Vector2(-40*cos((t-12.5)*TAU/6),0)
				p.replay_cursor=p.replay_cursor.move_toward(destination,100.0/60)
			if frame==222:click_at(p)
			if frame in [300,312]:click_at(p)
			if frame>=570 and frame<=612 and (frame-570)%6==0:click_at(p)
			p.advance_frame(1.0/60)
			dot.position=p.replay_cursor-Vector2(p.position)
			if frame%5==0:
				await process_frame;await RenderingServer.frame_post_draw
				var name=Catalog.IDS[species]+"-%03d.png"%(frame/5)
				vp.get_texture().get_image().save_png(output.path_join(name))
				evidence.append({"file":name,"frame":frame,"time":t,"cursor":[p.replay_cursor.x,p.replay_cursor.y],"phase":m.phase,"reaction":m.reaction,"action":p.view.generated_sample.action,"cel":p.view.generated_sample.index,"lean":p.player_interaction.lean,"click_count":p.player_interaction.clicks.size(),"deep_hearts":p.player_interaction.deep_hearts,"facing":m.facing,"startles":p.player_interaction.startle_count})
		p.view.free();p.menu.free();p.ball_window.free();p.free()
	FileAccess.open(output.path_join("input-evidence.json"),FileAccess.WRITE).store_string(JSON.stringify(evidence,"  "))
	print("INPUT_PREVIEW20 PASS frames=",evidence.size());quit()
