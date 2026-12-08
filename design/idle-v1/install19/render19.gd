extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Catalog=preload("res://scripts/animal_catalog.gd")
class ReviewView extends View:
	func prewarm_current_art()->void:pass
var output=""
var vp:SubViewport
var rows=[]
var candidate=false
func _initialize():call_deferred("run")
func snap(view,m,name):
	view.refresh(1.0/60)
	await process_frame
	await RenderingServer.frame_post_draw
	var im=vp.get_texture().get_image()
	im.save_png(output.path_join(name+".png"))
	var s=view.generated_sample
	rows.append({"file":name+".png","species":m.species,"age":s.stage,"action":s.action,"index":s.index,"idle19":s.get("idle19",false),"transition":s.get("idle19_transition",false),"sprite_scale":[view.sprite.scale.x,view.sprite.scale.y],"position":[view.sprite.position.x,view.sprite.position.y],"coefficients":str(s.get("idle19_coefficients",Vector3.ZERO))})
func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	ProjectSettings.set_setting("commerce/enabled",false)
	candidate=FileAccess.file_exists("res://scripts/idle19_art.gd")
	Engine.max_fps=120
	root.position=Vector2i(-32000,-32000)
	vp=SubViewport.new();vp.size=Vector2i(256,224);vp.transparent_bg=false;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	RenderingServer.set_default_clear_color(Color.WHITE);root.add_child(vp)
	var bg=ColorRect.new();bg.color=Color.WHITE;bg.size=Vector2(256,224);vp.add_child(bg)
	for s in range(16):
		for age in ["adult","baby"]:
			var m=Motion.new();m.species=s;m.growth_stage=0 if age=="baby" else 2;m.growth_scale=.93 if age=="baby" else 1.0
			m.rabbit_pilot=s==0;m.smooth_walk_enabled=s>0;m.autonomy=false;m.phase="idle";m.facing=1
			var view=ReviewView.new();view.motion=m;vp.add_child(view)
			var name=Catalog.IDS[s]+"-"+age
			await snap(view,m,name+"-zero")
			var cycle=4.8
			var delay=0.0
			if candidate and m.has_meta("idle19_state") and not m.get_meta("idle19_state").is_empty():
				cycle=float(view.generated_sample.idle19_cycle);delay=float(m.get_meta("idle19_state").delay)
			m.elapsed=delay+cycle*20.01/60.0
			await snap(view,m,name+"-breath")
			if candidate:
				for outfit in range(1,4):
					m.outfit_style=outfit;m.outfit_color=0
					await snap(view,m,name+"-outfit"+str(outfit))
				m.outfit_style=0
				await snap(view,m,name+"-transition0")
				m.phase="wander";m.elapsed=0;m.walk_phase=0
				for i in range(1,6):
					m.elapsed=(i-1)/30.0;m.walk_phase=(i-1)/60.0
					await snap(view,m,name+"-transition"+str(i))
			view.free()
	FileAccess.open(output.path_join("render-evidence.json"),FileAccess.WRITE).store_string(JSON.stringify({"candidate":candidate,"rows":rows},"  "))
	print("IDLE19_RENDER PASS frames=",rows.size());quit()
