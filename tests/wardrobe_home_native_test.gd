extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const Wardrobe=preload("res://scripts/wardrobe_motion_art.gd")
const Home=preload("res://scripts/home_animation.gd")
class MemoryState extends "res://scripts/pet_state.gd":
	func load_game() -> void: pass
	func save_game() -> void: pass
var failures: Array=[]
var checks=0
func check(value: bool,context: String) -> void:
	checks+=1
	if not value: failures.append(context)
func _initialize() -> void: call_deferred("run")
func run() -> void:
	var species=0
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--species="): species=int(arg.trim_prefix("--species="))
	ProjectSettings.set_setting("testing/wardrobe_v3",true)
	var pet=Pet.new()
	pet.species=species
	pet.state=MemoryState.new()
	pet.state.growth[str(species)]=36
	pet.motion.rabbit_pilot=true
	pet.motion.smooth_walk_enabled=species>0
	root.add_child(pet)
	pet.set_process(false)
	var m=pet.motion
	m.autonomy=false
	m.resting=true
	m.outfit_style=0
	var folder="res://builds/wardrobe-home-native/"
	if species>0: folder+=Wardrobe.SPECIES[species]+"/"
	DirAccess.make_dir_recursive_absolute(folder)
	for style in Wardrobe.STYLES:
		Wardrobe.prewarm(style,species)
		m.set_meta("wardrobe_v3_style",style)
		var image=Image.create(1400,1400,false,Image.FORMAT_RGBA8)
		var row=0
		var activities=["home_sofa","home_tea","home_shelf","home_daybed","home_vanity","home_turntable","home_play_rug"]
		if OS.get_cmdline_user_args().has("--nap"): activities=["home_daybed"]
		for id in activities:
			m.phase="home_use"
			m.visit_id=id
			for i in range(120):
				m.elapsed=i/120.0*Home.duration(id)
				m.action_left=Home.duration(id)-m.elapsed
				pet.view.refresh()
				var sample=pet.view.generated_sample
				var ctx=style+"/"+id+"/"+str(i)
				check(sample.get("wardrobe_v3",false),ctx+" outfit missing")
				check(str(sample.get("wardrobe_bank","")).begins_with("home-"),ctx+" wrong bank")
				check(pet.view.sprite.material.get_shader_parameter("frame_mix")==0.0,ctx+" dissolve")
				var scale=absf(pet.view.sprite.scale.y)
				check(is_finite(scale) and scale>.1 and scale<2,ctx+" scale")
				if i in [0,20,40,60,80,100]:
					await process_frame
					await RenderingServer.frame_post_draw
					var shot=pet.get_texture().get_image()
					var bounds=Rect2i(pet.view.position+Vector2(0,0),Vector2i(256,256))
					var part=shot.get_region(bounds.intersection(Rect2i(Vector2i.ZERO,shot.get_size())))
					part.resize(200,200,Image.INTERPOLATE_LANCZOS)
					image.blit_rect(part,Rect2i(0,0,200,200),Vector2i((i/20)*200,row*200))
			row+=1
		image.save_png(folder+style+("-nap" if OS.get_cmdline_user_args().has("--nap") else "")+".png")
	var file=FileAccess.open(folder+("nap-report.json" if OS.get_cmdline_user_args().has("--nap") else "report.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify({"checks":checks,"failures":failures}))
	print("WARDROBE_HOME ",checks," checks, ",failures.size()," failures")
	quit(0 if failures.is_empty() else 1)
