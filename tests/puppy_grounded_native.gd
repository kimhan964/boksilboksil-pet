extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const Smooth=preload("res://scripts/smooth_species_art.gd")
const Wardrobe=preload("res://scripts/wardrobe_motion_art.gd")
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
	pet.set_process(false)
	var m=pet.motion
	m.autonomy=false
	m.resting=false
	m.bounds=Rect2(0,0,2000,1000)
	var out="res://builds/puppy-grounded-native/"
	DirAccess.make_dir_recursive_absolute(out)
	var results=[]
	for label in ["adult","baby","vest","knit","apron"]:
		m.cancel_play()
		m.growth_stage=0 if label=="baby" else 2
		m.growth_scale=.93 if label=="baby" else 1.0
		m.set_meta("wardrobe_v3_style",label if label in Wardrobe.STYLES else "")
		var spec=Smooth.spec(m)
		var stride=m.smooth_walk_cycle.stride_length(m,spec)
		var sheet=Image.create(1536,448,false,Image.FORMAT_RGBA8)
		var captured={}
		var seen={}
		var shifts=[]
		for direction in [1,-1]:
			m.cancel_play()
			m.feet=Vector2(600,700)
			m.target=m.feet+Vector2(1000*direction,0)
			m.phase="wander"
			var start=m.feet
			var seconds=0.0
			var steps=0
			var max_scale=0.0
			var min_scale=100.0
			while seconds<spec.cycle_seconds-.00001:
				m.advance_travel(1.0/60,1.0)
				seconds+=1.0/60
				pet.view.refresh()
				var sample=pet.view.generated_sample
				assert(sample.bank=="walk")
				assert(pet.view.sprite.texture!=null)
				seen[sample.index]=true
				max_scale=maxf(max_scale,absf(pet.view.sprite.scale.y))
				min_scale=minf(min_scale,absf(pet.view.sprite.scale.y))
				var slot=int(m.walk_phase*6)
				var key=str(direction)+"/"+str(slot)
				if not captured.has(key):
					captured[key]=true
					await process_frame
					await RenderingServer.frame_post_draw
					var im=pet.get_texture().get_image().get_region(Rect2i(Vector2i(pet.view.position),Vector2i(256,224)))
					sheet.blit_rect(im,Rect2i(0,0,256,224),Vector2i(slot*256,0 if direction==1 else 224))
				steps+=1
			assert(absf(m.feet.distance_to(start)-stride)<.1)
			assert(max_scale-min_scale<.00001)
			shifts.append({"direction":direction,"seconds":seconds,"distance":m.feet.distance_to(start),"scale_range":[min_scale,max_scale]})
		sheet.save_png(out+label+".png")
		assert(seen.size()==60)
		results.append({"label":label,"frames":seen.size(),"travel":shifts})
	FileAccess.open(out+"report.json",FileAccess.WRITE).store_string(JSON.stringify(results,"\t"))
	print("PUPPY_GROUNDED_NATIVE PASS: 5 appearances, both directions, 60 frames, constant scale, 1.8-second stride")
	pet.free()
	quit()
