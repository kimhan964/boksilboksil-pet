extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const Wardrobe=preload("res://scripts/wardrobe_motion_art.gd")
const Slap=preload("res://scripts/slapstick.gd")
class MemoryState extends "res://scripts/pet_state.gd":
	func load_game() -> void: pass
	func save_game() -> void: pass
var failures=[]
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("testing/wardrobe_v3",true)
	var pet=Pet.new()
	pet.species=3
	pet.state=MemoryState.new()
	pet.state.growth["3"]=36
	pet.motion.smooth_walk_enabled=true
	root.add_child(pet)
	pet.set_process(false)
	var m=pet.motion
	m.autonomy=false
	m.resting=false
	var folder="res://builds/wardrobe-slapstick-native/"
	DirAccess.make_dir_recursive_absolute(folder)
	for style in Wardrobe.STYLES:
		m.set_meta("wardrobe_v3_style",style)
		var sheet=Image.create(1280,448,false,Image.FORMAT_RGBA8)
		for k in range(2):
			var kind=["stumble","sneeze"][k]
			m.phase="silly"
			m.silly_kind=kind
			for i in range(60):
				m.elapsed=(i+.05)/60.0*Slap.DURATIONS[kind]
				pet.view.refresh()
				if pet.view.generated_sample.get("wardrobe_bank","")!="silly-"+kind: failures.append(style+kind+str(i))
				var expected=Wardrobe.frames(style,"silly-"+kind,3)[Slap.frame_index(kind,m.elapsed)]
				if pet.view.sprite.texture!=expected: failures.append("timing mismatch "+style+kind+str(i))
				if i in [0,12,24,36,59]:
					await process_frame
					await RenderingServer.frame_post_draw
					var image=pet.get_texture().get_image().get_region(Rect2i(Vector2i(pet.view.position),Vector2i(256,224)))
					sheet.blit_rect(image,Rect2i(0,0,256,224),Vector2i([0,12,24,36,59].find(i)*256,k*224))
			sheet.save_png(folder+style+".png")
	print("WARDROBE_SLAPSTICK_NATIVE: ","PASS 360 dressed frames" if failures.is_empty() else failures)
	quit(0 if failures.is_empty() else 1)
