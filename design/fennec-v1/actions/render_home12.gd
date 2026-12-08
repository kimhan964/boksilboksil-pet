extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Home=preload("res://scripts/home_animation.gd")
var output=""
var records={}
func _initialize():call_deferred("run")
func run():
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--render-output="):output=arg.trim_prefix("--render-output=")
 assert(not output.is_empty())
 assert(OS.get_user_data_dir().replace("\\","/").begins_with(output.replace("\\","/")))
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 root.position=Vector2i(-32000,-32000);Engine.max_fps=120
 var vp=SubViewport.new();vp.size=Vector2i(320,256);vp.transparent_bg=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 for age in ["adult","baby"]:
  var m=Motion.new();m.species=5;m.growth_stage=2 if age=="adult" else 0;m.growth_scale=1.0 if age=="adult" else .65;m.autonomy=false;m.rabbit_pilot=false;m.smooth_walk_enabled=true;m.feet=Vector2(160,222);m.facing=1;m.outfit_style=0
  var view=View.new();view.motion=m;vp.add_child(view)
  for kind in ["rest","tea","read","nap","groom","music","play"]:
   m.phase="home_use";m.visit_id={"rest":"home_sofa","tea":"home_tea","read":"home_shelf","nap":"home_lamp","groom":"home_vanity","music":"home_record_player","play":"home_play_rug"}[kind];m.action_left=10
   view.generated_last_action="";view.generated_transition=""
   var frames=[]
   for i in range(6):
    var j=Home.TRACKS[kind].find(i);var direct=j<0
    m.elapsed=Home.CYCLE_DURATIONS[kind]*(1.0+(maxi(0,j)+.2)/Home.TRACKS[kind].size())
    view.position=m.feet-View.FEET;view.refresh(1.0/30)
    assert(view.generated_sample.get("home_animation",false),"Home route lost")
    assert(view.generated_sample.bank==kind,"Wrong bank")
    if direct:
     view.sprite.texture=Home.frames(m,kind)[i];view.sprite.material.set_shader_parameter("next_frame",view.sprite.texture);view.generated_sample.index=i
    assert(view.generated_sample.index==i,"Wrong pose")
    await process_frame
    await RenderingServer.frame_post_draw
    var im=vp.get_texture().get_image();assert(im.get_used_rect().has_area())
    var filename="frames/%s_%s_%d.png"%[age,kind,i];assert(im.save_png(output.path_join(filename))==OK)
    var bounds=view.visible_pet_bounds();assert(bounds.position.x>=0 and bounds.end.x<=320 and bounds.position.y>=0 and bounds.end.y<=256,"Clipped")
    frames.append({"file":filename,"index":i,"bank":kind,"direct_cell_selection":direct,"scale":view.sprite.scale.x,"bounds":[bounds.position.x,bounds.position.y,bounds.size.x,bounds.size.y]})
   records[age+"/"+kind]=frames
  view.free()
 records.metadata={"renderer":RenderingServer.get_video_adapter_name(),"method":RenderingServer.get_current_rendering_method(),"viewport":[320,256],"note":"rest/music pose 6 rendered by direct cell selection: existing shared tracks omit it"}
 FileAccess.open(output.path_join("render-records.json"),FileAccess.WRITE).store_string(JSON.stringify(records,"\t"))
 print("ACTIONS12_RENDER PASS");quit()
