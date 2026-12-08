extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
var output=""
func _initialize():call_deferred("run")
func run():
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--render-output="):output=arg.trim_prefix("--render-output=")
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 root.position=Vector2i(-32000,-32000);Engine.max_fps=120
 var vp=SubViewport.new();vp.size=Vector2i(320,256);vp.transparent_bg=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 for species in [4,6]:
  for age in [2,0]:
   var m=Motion.new();m.species=species;m.growth_stage=age;m.growth_scale=1.0 if age==2 else .65;m.autonomy=false;m.rabbit_pilot=false;m.smooth_walk_enabled=true;m.feet=Vector2(160,222);m.facing=1;m.outfit_color=0
   var v=View.new();v.motion=m;vp.add_child(v)
   for style in [1,2,3]:
    m.outfit_style=style
    for action in ["idle","wander","doze"]:
     m.stay_after_visit=true;m.phase=action;m.elapsed=1.5;m.action_left=10;m.walk_phase=.25;v.position=m.feet-View.FEET;v.refresh(1.0/30)
     await process_frame
     await RenderingServer.frame_post_draw
     vp.get_texture().get_image().save_png(output.path_join("%d_%d_%d_%s.png"%[species,age,style,action]))
     if action=="doze":
      v.outfit_layer.visible=false
      await process_frame
      await RenderingServer.frame_post_draw
      vp.get_texture().get_image().save_png(output.path_join("%d_%d_%d_%s_bare.png"%[species,age,style,action]))
      v.outfit_layer.visible=true
   v.free()
 print("OUTFITS13_OTHER PASS");quit()
