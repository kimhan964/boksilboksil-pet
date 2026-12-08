extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Interaction=preload("res://scripts/player_interaction.gd")
const Catalog=preload("res://scripts/animal_catalog.gd")
class ReviewView extends View:
	func prewarm_current_art():pass
var vp
var output=""
var count=0
func _initialize():call_deferred("run")
func snap(p,name):
	p.view.refresh(1.0/60)
	await process_frame
	await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(output.path_join(name+".png"));count+=1
func setup(p,kind,t):
	var m=p.motion
	m.phase="idle";m.elapsed=t;m.reaction="";m.joy_left=0;m.carried=false;m.held=false;m.pointer_grab=false;m.hold_release.clear()
	var i=Interaction.new();p.player_interaction=i;i.clock=t;m.set_meta("interaction20",i)
	if kind=="stroke":
		p.begin_pointer(Vector2(128,100));p.move_pointer(Vector2(138,100),.2)
		i.advance(m,0);i.lean=.065*sin(t*5);m.elapsed=t
	elif kind=="belly":
		i.show(m,"happy",1.1);m.reaction_time=t;i.pulse_at=t-.12;i.pulse_size=.04;i.lean=.025*sin(t*16)
	elif kind=="wave":i.show(m,"wave",1);m.reaction_time=t
	elif kind=="sulk":i.show(m,"angry",2);m.reaction_time=t
func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	ProjectSettings.set_setting("commerce/enabled",false);Engine.max_fps=144
	root.position=Vector2i(-32000,-32000)
	vp=SubViewport.new();vp.size=Vector2i(256,224);vp.transparent_bg=false;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	RenderingServer.set_default_clear_color(Color.WHITE);root.add_child(vp)
	for species in range(16):
		for age in ["adult","baby"]:
			var p=Pet.new();p.menu=PopupMenu.new();p.view=ReviewView.new();p.view.motion=p.motion;vp.add_child(p.view)
			var m=p.motion;m.species=species;m.growth_stage=0 if age=="baby" else 2;m.growth_scale=.93 if age=="baby" else 1.0;m.rabbit_pilot=species==0;m.smooth_walk_enabled=species>0;m.autonomy=false;m.facing=1
			var name=Catalog.IDS[species]+"-"+age
			p.view.refresh()
			for kind in ["original","stroke","belly","wave","sulk"]:
				setup(p,kind,.314 if kind=="stroke" else .3)
				await snap(p,name+"-"+kind)
			for outfit in range(1,4):
				m.outfit_style=outfit;setup(p,"stroke",.314)
				await snap(p,name+"-outfit"+str(outfit))
			m.outfit_style=0
			if species in [0,1,2,3,4,5,8,15] and age=="adult":
				for k in range(4):
					var kind=["stroke","belly","wave","sulk"][k]
					for frame in range(16):
						setup(p,kind,float(frame)/16.0)
						await snap(p,name+"-anim-%d-%02d"%[k,frame])
			p.view.free();p.menu.free();p.free()
	print("INTERACT20_RENDER PASS frames=",count);quit()
