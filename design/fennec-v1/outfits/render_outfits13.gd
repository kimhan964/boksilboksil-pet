extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
var output=""
var records=[]
func _initialize():call_deferred("run")
func run():
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--render-output="):output=arg.trim_prefix("--render-output=")
 assert(OS.get_user_data_dir().replace("\\","/").begins_with(output.replace("\\","/")))
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 root.position=Vector2i(-32000,-32000);Engine.max_fps=120
 var vp=SubViewport.new();vp.size=Vector2i(320,256);vp.transparent_bg=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 for age in ["adult","baby"]:
  var m=Motion.new();m.species=5;m.growth_stage=2 if age=="adult" else 0;m.growth_scale=1.0 if age=="adult" else .65;m.autonomy=false;m.rabbit_pilot=false;m.smooth_walk_enabled=true;m.feet=Vector2(160,222);m.facing=1;m.outfit_color=0
  var v=View.new();v.motion=m;vp.add_child(v)
  for style in [0,1,2,3]:
   m.outfit_style=style
   var actions=["idle","walk0","walk30","eat","sleep","home_tea"] if style>0 else ["wave0","wave3","wave6","wave9","wave12","wave15"]
   for action in actions:
    m.phase={"walk0":"wander","walk30":"wander","sleep":"doze","home_tea":"home_use"}.get(action,"wave" if action.begins_with("wave") else action)
    m.visit_id="home_tea" if action=="home_tea" else ("home_food" if action=="eat" else "");m.food_id=preload("res://scripts/animal_catalog.gd").DEFAULT_MEALS[5];m.elapsed=1.5;m.action_left=10;m.walk_phase=.501 if action=="walk30" else 0;m.stay_after_visit=true
    if action.begins_with("wave"):m.elapsed=float(action.trim_prefix("wave"))/16*2.4+.001
    v.generated_last_action="";v.generated_transition="";v.position=m.feet-View.FEET;v.refresh(1.0/30)
    if action.begins_with("wave"):assert(v.generated_sample.action=="wave","wave routing")
    if action=="home_tea":assert(not v.generated_sample.get("home_animation",false),"home gate must remain")
    await process_frame
    await RenderingServer.frame_post_draw
    var im=vp.get_texture().get_image();assert(im.get_used_rect().has_area());var file="frames/%s_%d_%s.png"%[age,style,action];im.save_png(output.path_join(file))
    var actual=v.generated_sample.action
    var material=v.outfit_layer.fitting_material
    var lying=material.get_shader_parameter("lying")==true if style>0 else false
    var edge=float(material.get_shader_parameter("head_boundary")) if style>0 else 0.0
    var global_edge=v.sprite.global_transform*Vector2(edge,edge)
    # Exact same pose, hide only garment: confirms overlay visibility and masking.
    v.outfit_layer.visible=false
    await process_frame
    await RenderingServer.frame_post_draw
    var bare=vp.get_texture().get_image();var barefile="frames/%s_%d_%s_bare.png"%[age,style,action];bare.save_png(output.path_join(barefile));v.outfit_layer.visible=true
    records.append({"age":age,"style":style,"requested":action,"actual":actual,"file":file,"bare":barefile,"cel":v.generated_sample.get("index",0),"mouth":str(v.generated_sample.get("mouth")),"lying":lying,"head_edge":[global_edge.x,global_edge.y]})
  v.free()
 FileAccess.open(output.path_join("render-records.json"),FileAccess.WRITE).store_string(JSON.stringify(records,"\t"))
 print("OUTFITS13_RENDER PASS records=",records.size());quit()
