extends SceneTree
const Main=preload("res://scripts/main.gd")
class ReadOnlyState extends "res://scripts/pet_state.gd":
	func save_game() -> void: pass
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("commerce/enabled",false)
	ProjectSettings.set_setting("testing/unlock_all",true)
	ProjectSettings.set_setting("testing/wardrobe_v3",true)
	Engine.max_fps=60
	var app=Main.new()
	app.state=ReadOnlyState.new()
	app.state.save_path="user://signature-furniture-review.json"
	root.add_child(app)
	await process_frame
	var m=app.pet.motion
	var age=0.0
	var first=-1.0
	var captures=0
	var frames={}
	var prone_seconds=0.0
	var phases={}
	var capture_times=[0.0,.7,1.4,2.2,2.95,3.6,4.2,4.7]
	var out="res://builds/slapstick-longer-gameplay/"
	DirAccess.make_dir_recursive_absolute(out)
	var sheet=Image.create(1024,448,false,Image.FORMAT_RGBA8)
	while age<125:
		await process_frame
		age+=root.get_process_delta_time()
		phases[m.phase]=float(phases.get(m.phase,0))+root.get_process_delta_time()
		if m.silly_kind=="stumble":
			if first<0:
				first=age
				print("LIVE_STUMBLE_STARTED species=",m.species," seconds=",first," route=",m.silly_followup," target=",m.visit_id)
			if app.pet.view.generated_sample.get("slapstick",false):
				var index=int(app.pet.view.generated_sample.index)
				frames[index]=true
				if index==30: prone_seconds+=root.get_process_delta_time()
			if captures<8 and m.elapsed>=capture_times[captures]:
				await RenderingServer.frame_post_draw
				var im=app.pet.get_texture().get_image().get_region(Rect2i(Vector2i(app.pet.view.position),Vector2i(256,224)))
				im.save_png(out+"frame-%02d.png"%captures)
				sheet.blit_rect(im,Rect2i(0,0,256,224),Vector2i(captures%4*256,captures/4*224))
				captures+=1
		elif first>=0: break
	var report={"species":m.species,"first_seconds":first,"captures":captures,"rendered_indices":frames.size(),"phases":phases,"cooldown":m.slapstick.cooldown,"resume_phase":m.phase,"needs":[m.satiety,m.hydration,m.energy],"outfit":m.outfit_style,"wardrobe":m.get_meta("wardrobe_v3_style","")}
	report.prone_seconds=prone_seconds
	sheet.save_png(out+"contact.png")
	FileAccess.open(out+"report.json",FileAccess.WRITE).store_string(JSON.stringify(report,"\t"))
	var ok=first>=29.8 and captures==8 and frames.size()>45 and prone_seconds>=1.55 and float(phases.get("silly",0))>=4.75
	print("SLAPSTICK_LIVE_GAMEPLAY ","PASS " if ok else "FAIL ",JSON.stringify(report))
	app.free()
	quit(0 if ok else 1)
