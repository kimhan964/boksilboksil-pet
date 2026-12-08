extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
var output=""
func _initialize():call_deferred("run")
func run():
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 root.position=Vector2i(-32000,-32000);Engine.max_fps=120
 var vp=SubViewport.new();vp.size=Vector2i(240,220);vp.transparent_bg=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 var records=[]
 var folder=output.get_basename();DirAccess.make_dir_recursive_absolute(folder)
 for baby in [false,true]:
  for action in ["idle","walk0","walk15","walk30","walk45","jump","eat","drink","pet","carry","struggle","look","sniff","wave","stretch","groom","rub","toy","stumble","sneeze","emotion","sleep","rest","home_tea","home_shelf","home_play_rug"]:
   var m=Motion.new();m.species=8;m.growth_stage=0 if baby else 2;m.growth_scale=.93 if baby else 1.0;m.autonomy=false;m.smooth_walk_enabled=true;m.feet=Vector2(120,180);m.facing=1;m.outfit_style=0;m.action_left=10;m.elapsed=2.0;m.phase=action
   if action in ["wave","sniff","stretch","groom","sneeze"]:m.elapsed=1.05
   if action=="idle":m.phase="idle"
   if action=="sleep":m.phase="doze"
   if action.begins_with("walk"):m.phase="wander";m.target=m.feet+Vector2(1000,0);m.smooth_walk_cycle.beginning=false;m.advance_travel((float(action.trim_prefix("walk"))+.1)*1.4/60,1.0)
   if action=="jump":m.phase="playful";m.elapsed=.35
   if action=="rest":m.phase="relax"
   if action=="wave":m.phase="greet"
   if action=="toy":m.phase="prop_use";m.visit_id="plant"
   if action in ["stumble","sneeze"]:m.phase="silly";m.silly_kind=action;m.elapsed=.7
   if action=="carry":m.phase="carry";m.held=true;m.carried=true;m.pointer_grab=true;m.carry_elapsed=1.0
   if action=="eat":m.food_id=preload("res://scripts/animal_catalog.gd").DEFAULT_MEALS[8]
   if action.begins_with("home_"):m.phase="home_use";m.visit_id=action
   if action=="struggle":m.phase="carry";m.held=true;m.carried=true;m.pointer_grab=true;m.carry_elapsed=2.7
   if action=="emotion":m.phase="react";m.reaction="surprised";m.reaction_time=1.;m.reaction_duration=2.
   var v=View.new();v.motion=m;vp.add_child(v);v.position=m.feet-View.FEET;v.refresh(1./60)
   await process_frame;await RenderingServer.frame_post_draw
   var im=vp.get_texture().get_image();assert(im.get_used_rect().has_area());var file=("baby" if baby else "adult")+"_"+action+".png";im.save_png(folder.path_join(file))
   records.append({"file":file,"requested":action,"actual":v.generated_sample.get("action",""),"bank":v.generated_sample.get("bank",""),"index":v.generated_sample.get("index",0)});v.free()
 FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify(records,"  "));print("RENDER17 PASS 52 frames");quit()
