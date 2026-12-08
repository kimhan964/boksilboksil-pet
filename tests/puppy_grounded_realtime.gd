extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
class MemoryState extends "res://scripts/pet_state.gd":
	func load_game() -> void: pass
	func save_game() -> void: pass
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("testing/wardrobe_v3",true)
	Engine.max_fps=60
	var pet=Pet.new()
	pet.species=9
	pet.state=MemoryState.new()
	pet.state.growth["9"]=36
	pet.motion.smooth_walk_enabled=true
	root.add_child(pet)
	var m=pet.motion
	m.cancel_play()
	m.autonomy=false
	m.resting=false
	m.social_cooldown=999
	m.target=m.feet+Vector2(220,0)
	m.phase="wander"
	var origin=m.feet
	var age=0.0
	var captures=0
	var frames={}
	var rows=[]
	var output="res://builds/puppy-grounded-native/realtime-"
	while age<3.7:
		await process_frame
		age+=root.get_process_delta_time()
		var sample=pet.view.generated_sample
		if sample.get("bank","")=="walk": frames[sample.index]=true
		if age>=captures*.3 and captures<12:
			await RenderingServer.frame_post_draw
			var im=pet.get_texture().get_image()
			im.get_region(Rect2i(Vector2i(pet.view.position),Vector2i(256,224))).save_png(output+str(captures)+".png")
			rows.append({"seconds":age,"feet":m.feet.x,"index":sample.get("index",-1)})
			captures+=1
	var spec=preload("res://scripts/smooth_species_art.gd").spec(m)
	var expected=m.smooth_walk_cycle.stride_length(m,spec)*age/float(spec.cycle_seconds)
	FileAccess.open(output+"report.json",FileAccess.WRITE).store_string(JSON.stringify(rows,"\t"))
	print("PUPPY_REALTIME measured: frames=",frames.size()," distance=",m.feet.x-origin.x," expected=",expected," captures=",captures)
	if frames.size()!=60 or absf((m.feet.x-origin.x)-expected)>=5.0 or captures!=12:
		pet.free()
		quit(1)
		return
	print("PUPPY_REALTIME PASS: ",age,"s, ",frames.size()," frames, distance=",m.feet.x-origin.x," captures=",captures)
	pet.free()
	quit()
