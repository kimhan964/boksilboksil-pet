extends SceneTree
const Main=preload("res://scripts/main.gd")
const State=preload("res://scripts/pet_state.gd")
class MemoryState extends State:
	func load_game() -> void:
		selected=3
		guide_seen=true
		growth["3"]=36
	func save_game() -> void: pass
func _initialize() -> void: call_deferred("run")
func run() -> void:
	ProjectSettings.set_setting("testing/wardrobe_v3",true)
	var app=Main.new()
	app.state=MemoryState.new()
	root.add_child(app)
	await process_frame
	app.set_process(false)
	var m=app.pet.motion
	m.cancel_play()
	m.set_meta("wardrobe_v3_style","vest")
	m.autonomy=true
	m.resting=false
	m.social_cooldown=999
	m.satiety=100
	m.hydration=100
	m.energy=100
	var origin=m.feet
	m.visit(origin+Vector2(-250,0),"home_use","home_sofa@sofa",true)
	var output="res://builds/wardrobe-slapstick-native/route-"
	var captures=0
	var seen=false
	var age=0.0
	var first=-1.0
	var destination=Vector2.ZERO
	while age<55:
		await process_frame
		age+=root.get_process_delta_time()
		if m.silly_kind=="stumble":
			if not seen:
				first=age
				destination=m.target
			seen=true
			if m.elapsed>captures*.6 and captures<5:
				await RenderingServer.frame_post_draw
				var im=app.pet.get_texture().get_image()
				im.get_region(im.get_used_rect().grow(16).intersection(Rect2i(Vector2i.ZERO,im.get_size()))).save_png(output+str(captures)+".png")
				captures+=1
		elif seen: break
		elif m.phase!="visit":
			m.visit(origin+Vector2(-250 if m.feet.x>origin.x-125 else 0,0),"home_use","home_sofa@sofa",true)
	var ok=seen and captures>=4 and first>=29.8 and m.phase=="visit" and m.target==destination and m.visit_id=="home_sofa"
	print("SLAPSTICK_NATIVE_ROUTE: ","PASS" if ok else "FAIL"," first=",first," captures=",captures," resumed=",m.phase)
	app.free()
	quit(0 if ok else 1)
