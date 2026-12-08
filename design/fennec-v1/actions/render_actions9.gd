extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Art=preload("res://scripts/generated_species_art.gd")
const F=preload("res://scripts/fennec_prototype.gd")
var output=""
var viewport: SubViewport
var records={}
func _initialize() -> void:call_deferred("run")
func run() -> void:
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--render-output="):output=arg.trim_prefix("--render-output=")
 assert(not output.is_empty())
 assert(OS.get_user_data_dir().replace("\\","/").begins_with(output.replace("\\","/")))
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 root.position=Vector2i(-32000,-32000);Engine.max_fps=120
 viewport=SubViewport.new();viewport.size=Vector2i(320,256);viewport.transparent_bg=true;viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(viewport)
 for age in ["adult","baby"]:
  var m=Motion.new();m.species=5;m.growth_stage=2 if age=="adult" else 0;m.growth_scale=1.0 if age=="adult" else .65;m.autonomy=false;m.rabbit_pilot=false;m.smooth_walk_enabled=true;m.feet=Vector2(160,222);m.facing=1;m.outfit_style=0
  var view=View.new();view.motion=m;viewport.add_child(view)
  for action in ["idle","jump","eat","drink","sleep","pet"]:
   view.generated_last_action="";view.generated_transition=""
   var duration=float({"idle":1.0,"jump":.9,"eat":5.5,"drink":5.5,"sleep":3.6,"pet":2.4}[action]);var frames=[]
   m.phase={"idle":"idle","jump":"signature","eat":"eat","drink":"drink","sleep":"doze","pet":"pet"}[action]
   m.visit_id="home_water" if action=="drink" else ("meal" if action=="eat" else "")
   m.food_id=5;m.joy_left=0;m.reaction="";m.held=false;m.carried=false;m.landing_left=0;m.stay_after_visit=false
   for i in range(33):
    m.elapsed=duration*float(i)/32.0;m.action_left=maxf(.001,duration-m.elapsed);view.position=m.feet-View.FEET;view.refresh(1.0/30.0)
    await process_frame
    await RenderingServer.frame_post_draw
    var im=viewport.get_texture().get_image();assert(im!=null and im.get_used_rect().has_area(),"Empty render")
    var filename="frames/%s_%s_%02d.png"%[age,action,i];assert(im.save_png(output.path_join(filename))==OK)
    var sample=view.generated_sample;assert(sample.action==action,"Wrong action: "+str(sample.action)+" expected "+action)
    assert(is_zero_approx(float(view.sprite.material.get_shader_parameter("frame_mix"))),"Runtime crossfade")
    var bounds=view.visible_pet_bounds();assert(bounds.position.x>=0 and bounds.end.x<=320 and bounds.position.y>=0 and bounds.end.y<=256,"Clipped body")
    frames.append({"file":filename,"t":m.elapsed,"index":sample.index,"action":sample.action,"scale":[view.sprite.scale.x,view.sprite.scale.y],"mouth":[sample.mouth.x,sample.mouth.y],"hand":[sample.hand.x,sample.hand.y],"texture_md5":view.sprite.texture.get_image().get_data().hex_encode().md5_text(),"bounds":[bounds.position.x,bounds.position.y,bounds.size.x,bounds.size.y]})
   records[age+"/"+action]=frames
  view.free()
 records["metadata"]={"renderer":RenderingServer.get_video_adapter_name(),"method":RenderingServer.get_current_rendering_method(),"viewport":[320,256],"save_access":"No PetState instantiated; isolated APPDATA"}
 FileAccess.open(output.path_join("render-records.json"),FileAccess.WRITE).store_string(JSON.stringify(records,"\t"))
 print("ACTIONS9_RENDER PASS");quit()
