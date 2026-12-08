extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
func _initialize():call_deferred("run")
func run():
 var output=""
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 var folder=output.get_basename();DirAccess.make_dir_recursive_absolute(folder)
 root.position=Vector2i(-32000,-32000);Engine.max_fps=120
 var vp=SubViewport.new();vp.size=Vector2i(400,480);vp.transparent_bg=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 var actors=[];var views=[];var records=[]
 for style in range(4):
  for baby in [false,true]:
   var m=Motion.new();m.species=5;m.growth_stage=0 if baby else 2;m.growth_scale=.93 if baby else 1.;m.autonomy=false;m.smooth_walk_enabled=true;m.phase="wander";m.outfit_style=style;m.facing=1;m.bounds=Rect2(-10000,0,20000,10000);m.feet=Vector2(100 if not baby else 300,110+style*120);m.target=m.feet+Vector2(10000,0);m.smooth_walk_cycle.beginning=false
   var v=View.new();v.motion=m;vp.add_child(v);actors.append(m);views.append(v)
 for i in range(180):
  var row=[]
  for j in range(8):
   if i>0:actors[j].advance_travel(1./60,1.)
   views[j].position=actors[j].feet-View.FEET;views[j].refresh(1./60);row.append({"x":actors[j].feet.x,"cel":views[j].generated_sample.index,"sprite_x":views[j].sprite.global_position.x,"sprite_y":views[j].sprite.global_position.y})
  await process_frame;await RenderingServer.frame_post_draw
  var file=str(i)+".png";vp.get_texture().get_image().save_png(folder.path_join(file));records.append({"file":file,"time":i/60.,"actors":row})
 FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify(records));print("RENDER18 PASS 1440 actor frames, outfits 0..3");quit()
