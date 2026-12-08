extends Node
## Isolated otter preview using the live game motion and renderer; save writes disabled.
const Main=preload("res://scripts/main.gd")
const State=preload("res://scripts/pet_state.gd")
const Art=preload("res://scripts/smooth_species_art.gd")
var app
var panel: Window
var status: Label
var loop=true
var pause=0.0
var age=0.0
var captures=[]
var telemetry=[]
var capture_clock=0.0
const OUTPUT="res://design/otter-cute-master-v1/"
class PreviewState extends State:
	func load_game() -> void:
		guide_seen=true
		selected=1
		growth["1"]=36
		play_affection["1"]=70
	func save_game() -> void: pass
	func reward_activity(_species: int,_action: String) -> void: pass
func _ready() -> void:
	Art.manifests={}
	Art.banks={}
	# Calibrate banks against the new idle skin, never the old saturated coat.
	var idle=Image.load_from_file("res://assets/walk-v14/otter/adult-idle.png").get_region(Rect2i(0,0,256,256))
	preload("res://scripts/animal_tone.gd").references["1/adult"]=preload("res://scripts/animal_tone.gd").palette([idle])
	app=Main.new()
	app.state=PreviewState.new()
	add_child(app)
	var m=app.pet.motion
	m.rabbit_pilot=false
	m.smooth_walk_enabled=true
	m.autonomy=false
	m.resting=true
	m.joy_left=0
	m.voice_left=0
	m.outfit_style=0
	app.pet.view.warmed_art=""
	app.pet.view.prewarm_current_art()
	var usable=DisplayServer.screen_get_usable_rect()
	m.move_to(Vector2(usable.position)+Vector2(usable.size.x*.45,usable.size.y*.62))
	app.pet.title="기존 수달 · 원래 디자인 복원"
	panel=Window.new()
	panel.title="기존 수달 복원"
	panel.size=Vector2i(540,155)
	panel.position=usable.position+Vector2i(40,40)
	panel.always_on_top=true
	panel.close_requested.connect(func(): get_tree().quit())
	add_child(panel)
	var bg=ColorRect.new()
	bg.color=Color("faf6ee")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	panel.add_child(bg)
	var box=VBoxContainer.new()
	box.position=Vector2(20,20)
	panel.add_child(box)
	status=Label.new()
	status.text="기존 수달 성체\n원래 게임 디자인·걷기 사용"
	status.add_theme_color_override("font_color",Color("52634e"))
	box.add_child(status)
	var row=HBoxContainer.new()
	box.add_child(row)
	button(row,"걷기 반복",func(): loop=true; start_walk())
	button(row,"착지 후 멈추기",func(): loop=false; m.target=m.smooth_walk_cycle.destination if m.smooth_walk_cycle.active else m.feet)
	button(row,"닫기",func(): get_tree().quit())
	panel.show()
	start_walk()
func button(row,text,callback) -> void:
	var b=Button.new()
	b.text=text
	b.pressed.connect(callback)
	row.add_child(b)
func start_walk() -> void:
	var m=app.pet.motion
	if m.smooth_walk_cycle.active: return
	m.cancel_play()
	m.phase="wander"
	m.pilot_was_traveling=false
	m.pilot_settle_left=0
	m.travel_speed=0
	var stride=m.smooth_walk_cycle.stride_length(m,Art.spec(m))
	var direction=-1 if age<.1 else -m.facing
	m.target=(m.feet+Vector2(ceilf(85.0/stride)*stride*direction,0)).clamp(m.bounds.position,m.bounds.end)
	pause=0
func _process(delta: float) -> void:
	if not is_instance_valid(app) or not is_instance_valid(app.pet): return
	age+=delta
	var m=app.pet.motion
	if loop and m.phase=="idle" and not m.held and not m.carried:
		pause+=delta
		if pause>1.8: start_walk()
	if OS.get_cmdline_user_args().has("--capture"):
		telemetry.append({"time":age,"delta":delta,"index":app.pet.view.generated_sample.get("index",-1),"bank":app.pet.view.generated_sample.get("bank",""),"feet":[m.feet.x,m.feet.y],"scale":[app.pet.view.sprite.scale.x,app.pet.view.sprite.scale.y]})
		capture_clock+=delta
		if capture_clock>=.7:
			capture_clock=0
			capture()
		if age>12:
			var f=FileAccess.open(OUTPUT+"motion-playback.json",FileAccess.WRITE)
			f.store_string(JSON.stringify({"candidate_motion":true,"frames":60,"captures":captures,"telemetry":telemetry},"\t"))
			print("OTTER_WALK_CAPTURE_DONE ",captures.size())
			get_tree().quit()
func capture() -> void:
	await RenderingServer.frame_post_draw
	var dir=ProjectSettings.globalize_path(OUTPUT+"captures")
	DirAccess.make_dir_recursive_absolute(dir)
	app.pet.get_texture().get_image().save_png(dir+"/%04d.png"%captures.size())
	var m=app.pet.motion
	var s=app.pet.view.generated_sample
	captures.append({"time":age,"phase":m.phase,"index":s.get("index",-1),"bank":s.get("bank",""),"gait":m.walk_phase,"feet":[m.feet.x,m.feet.y],"scale":[app.pet.view.sprite.scale.x,app.pet.view.sprite.scale.y]})
