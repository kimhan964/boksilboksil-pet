extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Art=preload("res://scripts/generated_species_art.gd")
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
 var actions=["idle","jump","eat","drink","pet","carry","struggle","look","sniff","wave","stretch","groom","rub","toy","stumble","sneeze","emotion"]
 for age in ["adult","baby"]:
  var m=Motion.new();m.species=5;m.growth_stage=2 if age=="adult" else 0;m.growth_scale=1.0 if age=="adult" else .65;m.autonomy=false;m.rabbit_pilot=false;m.smooth_walk_enabled=true;m.feet=Vector2(160,222);m.facing=1;m.outfit_style=0
  var v=View.new();v.motion=m;vp.add_child(v)
  for action in actions:
   for j in range(5):
    m.held=false;m.carried=false;m.pointer_grab=false;m.hold_release={};m.landing_left=0;m.joy_left=0;m.reaction="";m.visit_id="";m.elapsed=0;m.action_left=10;m.walk_phase=0;m.carry_started_at=0;m.stay_after_visit=true
    m.phase="wander" if j==0 else {"jump":"playful","toy":"prop_use","stumble":"silly","sneeze":"silly","emotion":"react"}.get(action,action)
    if j>0:
     var k=j-1
     if action=="jump":m.elapsed=[.0,.08,.3,.58][k]
     elif action=="carry" or action=="struggle":
      m.held=true;m.carried=true;m.pointer_grab=true;m.carry_elapsed=([.0,.16,.4,1.0] if action=="carry" else [2.33,2.68,3.03,3.38])[k]
     elif action in ["stumble","sneeze"]:
      m.silly_kind=action;m.elapsed=float([15,30,40,50][k] if action=="stumble" else [12,24,36,48][k])/60*preload("res://scripts/slapstick.gd").DURATIONS[action]+.001
     elif action=="emotion":
      m.reaction=["surprised","happy","angry","sleepy"][k];m.reaction_time=1.0;m.reaction_duration=2.0
     elif action!="idle":
      m.elapsed=float([3,6,9,12][k])/16*float(Art.data(5).stages[age].sequences[action].duration)+.001
      if action=="eat":m.elapsed=[.6,1.5,2.5,3.8][k];m.food_id=preload("res://scripts/animal_catalog.gd").DEFAULT_MEALS[5]
      if action=="drink":m.visit_id="home_water";m.elapsed=[.6,1.5,2.5,3.8][k]
      if action=="toy":m.visit_id="plant"
    v.generated_last_action="";v.generated_transition="";v.position=m.feet-View.FEET;v.refresh(1.0/30)
    await process_frame
    await RenderingServer.frame_post_draw
    var im=vp.get_texture().get_image();assert(im.get_used_rect().has_area());var file="short_frames/%s_%s_%d.png"%[age,action,j];im.save_png(output.path_join(file))
    records.append({"age":age,"requested":action,"column":j,"actual":v.generated_sample.action,"bank":v.generated_sample.get("bank",""),"index":v.generated_sample.get("index",0),"file":file})
  v.free()
 FileAccess.open(output.path_join("short-render-records.json"),FileAccess.WRITE).store_string(JSON.stringify(records,"\t"))
 print("SHORT13_RENDER PASS records=",records.size());quit()
