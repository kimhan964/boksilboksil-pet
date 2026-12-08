extends SceneTree
const Widget=preload("res://scripts/widget.gd")
const VisualApp=preload("res://tests/visual_app.gd")
const CELL=Vector2i(252,248)
const LABEL_HEIGHT=32
const EPS=.000001
var failures=0
var failure_messages={}
var checks=0
var sim_time=0.0
var next_key=.12
var seen_states={}
var keyboard_frames=0
var keyboard_references={}
var keyboard_bottom_min=1000
var keyboard_bottom_max=-1
func _initialize() -> void: run.call_deferred()
func check(ok: bool,message: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		if not failure_messages.has(message):
			failure_messages[message]=true
			push_error(message)
func reset_motion(app,tier: int) -> void:
	app.paused=false
	app.gift_effects=true
	app.bridge.connected=true
	app.bridge.key_delta=0
	app.report.tier=tier
	app.report.combo=[0,30,90,180,300][tier]
	app.report.remaining=1.0
	app.widget.load_friend()
	app.widget.combo_fx.advance(10,0,false,false)
	app.widget.motion_phase=0
	app.widget.body_offset=Vector2.ZERO
	app.widget.expression=Vector2.ZERO
	app.widget.previous_combo_tier=0
	sim_time=0
	next_key=.12
	seen_states.clear()
	step(app,0,true)
func step(app,delta: float,pressed: bool) -> void:
	app.bridge.key_delta=1 if pressed else 0
	app.widget.advance(delta,1 if pressed else 0)
	seen_states[app.widget.action_state]=true
	check(is_equal_approx(app.widget.combined_opacity(),1.0),"motion keeps combined opacity at1")
	var visible_count=int(app.widget.sprite.visible)+int(app.widget.action_sprite.visible)
	check(visible_count==1,"exactly one fully opaque pose sprite is visible")
	check(not app.widget.action_sprite.visible and app.widget.action_sprite.texture==null and app.widget.action_frames.is_empty(),"all special poses stay hidden and unloaded")
	check(app.widget.pin.modulate.a==1,"accessories never fade")
	for p in app.widget.combo_fx.particles: check(p.kind!=2,"no pose poof")
	var visible_sprite=app.widget.action_sprite if app.widget.action_sprite.visible else app.widget.sprite
	check(is_equal_approx(visible_sprite.modulate.a,1.0),"pose changes do not fade the animal")
	var keyboard_origin=visible_sprite.get_global_transform()*Vector2.ZERO
	check(keyboard_origin.distance_to(app.widget.root.to_global(Vector2(10,app.widget.keyboard_offsets[app.widget.action_index] if app.widget.action_sprite.visible else 0)))<=1.0,"keyboard sprite origin stays planted within1px")
	check(visible_sprite.global_rotation==0,"keyboard sprite never tilts")
	var actor=app.widget.action_sprite if app.widget.action_sprite.visible else app.widget.sprite
	var pose: Vector4=actor.material.get_shader_parameter("pose_motion")
	var base: Vector2=actor.material.get_shader_parameter("body_motion")
	check((base*200-Vector2(0,pose.z*200)).length()<=3.00001,"combined body translation is capped at3px")
	check(is_zero_approx(pose.w),"typing and poses never rotate")
	check(app.widget.sprite.material.get_shader_parameter("eye_expression")==Vector2.ZERO and app.widget.action_sprite.material.get_shader_parameter("eye_expression")==Vector2.ZERO,"original eyes at every tier")
	check(base.length()*200<=1.5+EPS,"base typing stays below1.5px")
	check(app.widget.combo_fx.particles.size()<=12,"particle cap")
	for side in [0,1]:
		var count_=0
		for p in app.widget.combo_fx.particles:
			if p.kind<2 and p.side==side: count_+=1
		check(count_<=1,"one rising particle per side")
	check(minf(pose.x,pose.y)>=.95-EPS and maxf(pose.x,pose.y)<=1.04+EPS,"body scale stays within0.95to1.04")
	check(app.widget.tap_offset<=1.0+EPS,"keypress spring saturates below1px")
	var canvas=Rect2(Vector2.ZERO,Vector2(app.widget.size)).grow(.05)
	check(canvas.encloses(app.widget.motion_bounds()),"transformed animal stays within native viewport")
func advance_to(app,target: float,fps: int,with_keys=false) -> void:
	while sim_time<target-EPS:
		var until=minf(target,sim_time+1.0/fps)
		if with_keys: until=minf(until,next_key)
		var delta=maxf(0,until-sim_time)
		step(app,delta,false)
		sim_time=until
		if with_keys and next_key<=sim_time+EPS:
			step(app,0,true)
			next_key+=.12
func sample(app) -> Dictionary:
	return {"state":app.widget.action_state,"index":app.widget.action_index,"position":app.widget.motion_root.position,"scale":app.widget.motion_root.scale,"rotation":app.widget.motion_root.rotation,"opacity":app.widget.combined_opacity()}
func compare_samples(expected: Dictionary,actual: Dictionary,fps: int,t: float) -> void:
	var context="%dHz at%.3fs"%[fps,t]
	check(actual.state==expected.state and actual.index==expected.index,"same pose state "+context)
	check(actual.position.distance_to(expected.position)<.15,"frame-rate-independent position "+context)
	check(actual.scale.distance_to(expected.scale)<.003,"frame-rate-independent scale "+context)
	check(absf(actual.rotation-expected.rotation)<.003,"frame-rate-independent rotation "+context)
	check(absf(actual.opacity-expected.opacity)<.001,"frame-rate-independent opacity "+context)
func capture_strip(app,title_: String,times: Array,fps: int=60,with_keys=false) -> void:
	var sheet=Image.create(CELL.x*4,(CELL.y+LABEL_HEIGHT)*3,false,Image.FORMAT_RGBA8)
	sheet.fill(Color("f6f0e6"))
	var labels=SubViewport.new()
	labels.size=sheet.get_size()
	labels.transparent_bg=true
	labels.render_target_update_mode=SubViewport.UPDATE_DISABLED
	app.add_child(labels)
	for i in range(times.size()):
		if title_=="tier-effects" and i%3==0: reset_motion(app,1+i/3)
		advance_to(app,float(times[i]),fps,with_keys)
		await process_frame
		await RenderingServer.frame_post_draw
		var frame=app.widget.get_texture().get_image()
		check(frame!=null and frame.get_size()==CELL,"native capture retains252x248viewport")
		var offset=Vector2i((i%4)*CELL.x,(i/4)*(CELL.y+LABEL_HEIGHT))
		if frame!=null and not frame.is_empty(): sheet.blend_rect(frame,Rect2i(Vector2i.ZERO,CELL),offset)
		var caption=Label.new()
		caption.position=Vector2(offset+Vector2i(4,CELL.y))
		caption.size=Vector2(CELL.x-8,LABEL_HEIGHT)
		caption.text="%s %.2fs · %s"%[("tier%d"%(1+i/3)) if title_=="tier-effects" else title_,times[i],["neutral","anticipate","settle","hold","exit prep","return"][app.widget.action_state]]
		caption.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		caption.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
		caption.add_theme_font_override("font",preload("res://scripts/cozy_ui.gd").body_font)
		caption.add_theme_font_size_override("font_size",14)
		caption.add_theme_color_override("font_color",Color("594d42"))
		labels.add_child(caption)
	labels.render_target_update_mode=SubViewport.UPDATE_ONCE
	await process_frame
	await RenderingServer.frame_post_draw
	sheet.blend_rect(labels.get_texture().get_image(),Rect2i(Vector2i.ZERO,sheet.get_size()),Vector2i.ZERO)
	var folder="res://builds/review"
	check(DirAccess.make_dir_recursive_absolute(folder)==OK,"capture output directory is available")
	check(sheet.save_png(folder+"/pose-motion-"+title_+".png")==OK,"native pose strip saves successfully")
	labels.queue_free()
	await process_frame
	await process_frame
func check_keyboard_pixels(app) -> void:
	var actor=app.widget.action_sprite if app.widget.action_sprite.visible else app.widget.sprite
	var material_=actor.material as ShaderMaterial
	var key=actor.texture.get_instance_id()
	var motion=material_.get_shader_parameter("pose_motion")
	if not keyboard_references.has(key):
		material_.set_shader_parameter("pose_motion",Vector4(1,1,0,0))
		await process_frame
		await RenderingServer.frame_post_draw
		keyboard_references[key]=app.widget.get_texture().get_image()
		material_.set_shader_parameter("pose_motion",motion)
	await process_frame
	await RenderingServer.frame_post_draw
	var frame=app.widget.get_texture().get_image()
	var reference: Image=keyboard_references[key]
	var top=float(material_.get_shader_parameter("keyboard_top"))
	# Same cel at rest is the oracle: compare ALL protected rows, not just a pivot.
	# Two raster pixels exclude the filter footprint at the soft body boundary.
	var first=ceili(16+actor.position.y+200*top)+2
	var mismatch=0
	for y in range(first,211):
		for x in range(26,226):
			var a=frame.get_pixel(x,y)
			var b=reference.get_pixel(x,y)
			if maxf(maxf(absf(a.r-b.r),absf(a.g-b.g)),maxf(absf(a.b-b.b),absf(a.a-b.a)))>.025: mismatch+=1
	check(mismatch==0,"rendered keyboard rows remain at rest (0px displacement, <=1px requirement)")
	var bottom=-1
	for y in range(210,175,-1):
		var solid=0
		for x in range(66,186):
			if frame.get_pixel(x,y).a>.8: solid+=1
		if solid>60:
			bottom=y
			break
	keyboard_bottom_min=mini(keyboard_bottom_min,bottom)
	keyboard_bottom_max=maxi(keyboard_bottom_max,bottom)
	check(bottom>=0 and keyboard_bottom_max-keyboard_bottom_min<=1,"keyboard raster baseline stays within1px across all cel swaps and sequence frames")
	keyboard_frames+=1
func check_native_keyboards(app) -> void:
	for tier in [1,2,3,4]:
		reset_motion(app,tier)
		app.widget.combo_fx.hide()
		keyboard_references.clear()
		keyboard_bottom_min=1000
		keyboard_bottom_max=-1
		var duration=.5
		for i in range(ceili(duration*60)+1):
			advance_to(app,minf(duration,i/60.0),60,true)
			await check_keyboard_pixels(app)
		app.widget.combo_fx.show()
	if failures==0: print("KEYBOARD_PIXELS_PASS: %d native frames, all protected rows unchanged"%keyboard_frames)
func check_frame_rates(app,tier: int) -> void:
	var reference=[]
	var times=[.04,.16,.30,.42,.70,.85,1.05,1.22]
	for fps in [60,30,144]:
		reset_motion(app,tier)
		for i in range(times.size()):
			advance_to(app,times[i],fps,true)
			var current=sample(app)
			if fps==60: reference.append(current)
			else: compare_samples(reference[i],current,fps,times[i])
func run() -> void:
	var app=VisualApp.new()
	root.add_child(app)
	app.scale_factor=1.0
	app.text_scale=1.0
	app.bridge.connected=true
	app.widget=Widget.new()
	app.widget.app=app
	app.add_child(app.widget)
	for tier in [1,2,3,4]:
		check_frame_rates(app,tier)
		reset_motion(app,tier)
		advance_to(app,.12,60,true)
		check(is_equal_approx(app.widget.motion_root.position.y,Widget.MOTION_HOME.y-2),"every tier uses2px hop")
		advance_to(app,12,60,true)
		check(app.widget.action_time==0 and app.widget.hop_time==.32,"continued input never starts a pose or repeats hop")
	for run_ in range(2):
		app.report.combo=0
		app.report.tier=0
		step(app,.5,false)
		for tier in [1,2,3,4,2,4]:
			app.report.tier=tier
			app.report.combo=[0,30,90,180,300][tier]
			step(app,0,true)
			for frame in range(24): step(app,1.0/60,true)
	app.gift_effects=false
	step(app,.1,true)
	check(app.widget.combo_fx.particles.is_empty() and app.widget.combo_fx.judgment==0 and not app.widget.combo_fx.aura.visible,"effects off clears all visuals")
	app.paused=true
	step(app,.4,false)
	check(app.widget.action_state==0,"pause returns to neutral")
	for species in range(16):
		app.species=species
		for hat in ["","wizard","sleepcap","jester"]:
			for tier in [1,3,4]:
				reset_motion(app,tier)
				app.widget.pin.kind=hat
				advance_to(app,1.25,30,true)
	app.species=0
	if DisplayServer.get_name()!="headless" and "--capture" in OS.get_cmdline_user_args():
		await check_native_keyboards(app)
		reset_motion(app,1)
		await capture_strip(app,"hop",[0,.025,.05,.075,.10,.15,.20,.24,.28,.32,.40,.50])
		await capture_strip(app,"tier-effects",[.05,.20,.50,.05,.20,.50,.05,.20,.50,.05,.20,.50])
	await process_frame
	await process_frame
	app.queue_free()
	await process_frame
	await process_frame
	if failures==0: print("POSE_MOTION_PASS: %d checks; all poses unloaded/disabled, four-tier hop, original eyes, caps, particles, opacity, keyboard, bounds,30/60/144Hz"%checks)
	quit(1 if failures else 0)
