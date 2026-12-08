extends SceneTree
# Run with installed --main-pack; never instantiate the game's save-owning root.
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Smooth=preload("res://scripts/smooth_species_art.gd")
var output=""
var support_proof={}
var records={}
var viewport: SubViewport

func _initialize() -> void: call_deferred("run")

func landmark(im: Image,lo: int,hi: int) -> Vector2:
	var bottom=-1
	for y in range(255,189,-1):
		for x in range(lo,hi):
			if im.get_pixel(x,y).a>=.5:bottom=y;break
		if bottom>=0:break
	assert(bottom>=3,"Missing paw in source ROI")
	var best_start=lo;var best_end=lo;var start=-1
	for x in range(lo,hi+1):
		var filled=x<hi and im.get_pixel(x,bottom-3).a>=.5
		if filled and start<0:start=x
		if not filled and start>=0:
			if x-start>best_end-best_start:best_start=start;best_end=x
			start=-1
	return Vector2((best_start+best_end-1)*.5,bottom)

func capture(view,m,frame: int,name: String,cycle_id: int) -> Dictionary:
	view.position=m.feet-View.FEET
	view.refresh(1.0/30.0)
	await process_frame
	await RenderingServer.frame_post_draw
	var image=viewport.get_texture().get_image()
	assert(image!=null and image.get_used_rect().has_area(),"GPU capture empty")
	var filename="%s/%04d.png"%[name,frame]
	assert(image.save_png(output.path_join(filename))==OK)
	var sample=view.generated_sample
	var source=view.sprite.texture.get_image()
	var split=138 if m.species==5 else 128
	var left=landmark(source,split-40,split)
	var right=landmark(source,split,split+40)
	var lt=view.sprite.global_transform*left;var rt=view.sprite.global_transform*right
	var support=Vector2.ZERO
	if m.species==5 and sample.action=="walk":
		var point=support_proof.frames[int(sample.get("index",0))].support_source
		support=view.sprite.global_transform*Vector2(point[0],point[1])
	return {"frame":frame,"time":frame/30.0,"file":filename,"feet_x":m.feet.x,"feet_y":m.feet.y,"phase":m.walk_phase,"cycle":cycle_id,"cel":sample.get("index",0),"action":sample.action,"travel_speed":m.travel_speed,"support_segment":support_proof.frames[int(sample.get("index",0))].support_segment if m.species==5 else -1,"support_screen":[support.x,support.y],"left_screen":[lt.x,lt.y],"right_screen":[rt.x,rt.y],"paw_roi":[split-40,split,split+40],"sprite_scale":[view.sprite.scale.x,view.sprite.scale.y],"active":m.smooth_walk_cycle.active}

func sequence(species: int,name: String,cycles: int,baby: bool=false) -> void:
	DirAccess.make_dir_recursive_absolute(output.path_join(name))
	var m=Motion.new();m.species=species;m.growth_stage=0 if baby else 2;m.growth_scale=.65 if baby else 1.0;m.autonomy=false
	m.smooth_walk_enabled=true;m.rabbit_pilot=false;m.outfit_style=0;m.facing=1;m.phase="wander"
	m.bounds=Rect2(0,0,2000,1000);m.feet=Vector2(90,190)
	var spec=Smooth.spec(m);var stride=m.smooth_walk_cycle.stride_length(m,spec)
	m.target=m.feet+Vector2(stride*cycles,0)
	var view=View.new();view.motion=m;viewport.add_child(view)
	var frames=[];var completed=0;var stop_frame=-1
	for i in range(400):
		if i>0 and stop_frame<0:
			m.advance_travel(1.0/30.0,1.0);m.elapsed+=1.0/30.0
			if not m.smooth_walk_cycle.active:completed+=1
			if m.smooth_walk_cycle.arrived(m,spec):
				stop_frame=i;m.phase="idle"
		frames.append(await capture(view,m,i,name,completed))
		if stop_frame>=0 and i>=stop_frame+14:break
	assert(completed==cycles and stop_frame>=0,"Requested cycles/stop not captured")
	records[name]={"species":species,"cycle_seconds":spec.cycle_seconds,"stride_screen":stride,"completed_cycles":completed,"stop_frame":stop_frame,"frames":frames}
	if species==5 and not baby:
		DirAccess.make_dir_recursive_absolute(output.path_join("motion_cels"))
		var motion_records=[]
		m.phase="wander"
		for cel in range(0,60,2):
			m.walk_phase=(cel+.1)/60.0
			m.feet=Vector2(90+float(spec.travel_curve[cel])*stride,190)
			motion_records.append(await capture(view,m,cel,"motion_cels",0))
		records.motion_cels=motion_records
		DirAccess.make_dir_recursive_absolute(output.path_join("warp_legs"))
		var leg_records=[]
		m.phase="wander";m.feet=Vector2(160,190)
		for cel in range(60):
			if (cel>=9 and cel<=22) or (cel>=40 and cel<=52):
				m.walk_phase=(cel+.1)/60.0
				leg_records.append(await capture(view,m,cel,"warp_legs",0))
		records.warp_legs=leg_records
		DirAccess.make_dir_recursive_absolute(output.path_join("emotions"))
		for age in ["adult","baby"]:
			m.growth_stage=2 if age=="adult" else 0;m.growth_scale=1.0 if age=="adult" else .65
			var emotion_records=[]
			for kind in ["surprised","happy","angry","sleepy"]:
				m.feet=Vector2(160,190);m.phase="react";m.reaction=kind;m.reaction_duration=2.8;m.reaction_time=.9
				m.reaction_strength=1.0;m.reaction_words="";m.reaction_context=""
				view.position=m.feet-View.FEET;view.refresh(1.0/30.0)
				await process_frame
				await RenderingServer.frame_post_draw
				assert(view.generated_sample.action=="expression")
				var file="emotions/"+age+"-"+kind+".png"
				assert(viewport.get_texture().get_image().save_png(output.path_join(file))==OK)
				emotion_records.append({"kind":kind,"file":file,"action":view.generated_sample.action,"height":view.generated_sample.height})
			records["emotions" if age=="adult" else "emotions_baby"]=emotion_records
	view.free()

func run() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--render-output="):output=arg.trim_prefix("--render-output=")
	assert(not output.is_empty())
	assert(OS.get_user_data_dir().replace("\\","/").begins_with(output.replace("\\","/")),"User data must be isolated in render folder")
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	support_proof=JSON.parse_string(FileAccess.get_file_as_string(output.path_join("../build_slow/build-report.json")))
	root.position=Vector2i(-32000,-32000) # Offscreen host; SubViewport renders continuously.
	Engine.max_fps=120
	viewport=SubViewport.new();viewport.size=Vector2i(320,224);viewport.transparent_bg=true
	viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)
	await sequence(5,"fox",3)
	await sequence(5,"fox_baby",3,true)
	await sequence(4,"raccoon",1)
	records.metadata={"fps":30,"viewport":[320,224],"floor_y":190,"renderer":RenderingServer.get_video_adapter_name(),"rendering_method":RenderingServer.get_current_rendering_method(),"view_script":"res://scripts/desktop_pet_view.gd","motion_script":"res://scripts/desktop_pet_motion.gd","save_access":"No PetState or desktop_pet root; APPDATA and LOCALAPPDATA isolated","support_method":"Bottom 4px longest paw silhouette run, projected through actual Sprite2D global transform; anatomical support is an authored phase assumption."}
	FileAccess.open(output.path_join("render_metadata.json"),FileAccess.WRITE).store_string(JSON.stringify(records,"\t"))
	print("RENDER_WALK PASS fox_cycles=3 raccoon_cycles=1 30fps saved=",records.fox.frames.size()+records.fox_baby.frames.size()+records.raccoon.frames.size())
	quit()
