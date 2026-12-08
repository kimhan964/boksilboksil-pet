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
  for action in ["look","sniff","wave","stretch","groom","rub","toy","rest","stumble","sneeze"]:
   view.generated_last_action="";view.generated_transition=""
   var duration=float({"look":2.8,"sniff":2.4,"wave":2.4,"stretch":2.8,"groom":2.8,"rub":2.8,"toy":3.2,"rest":3.6,"stumble":4.8,"sneeze":2.4}[action]);var frames=[]
   if action in ["stumble","sneeze"]:duration=float(preload("res://scripts/slapstick.gd").DURATIONS[action])
   m.phase={"wave":"greet","toy":"prop_use","rest":"relax","stumble":"silly","sneeze":"silly"}.get(action,action)
   m.visit_id="plant" if action=="toy" else "";m.silly_kind=action if action in ["stumble","sneeze"] else ""
   m.joy_left=0;m.reaction="";m.held=false;m.carried=false;m.landing_left=0;m.stay_after_visit=false;m.hold_release={};m.pointer_grab=false
   var times=[]
   for i in range(33):times.append(duration*float(i)/32.0)
   var representatives=[duration*3.1/16,duration*6.1/16,duration*9.1/16,duration*12.1/16]
   if action=="stumble":representatives=[duration*15.1/60,duration*30.1/60,duration*40.1/60,duration*50.1/60]
   elif action=="sneeze":representatives=[.49,.97,1.45,1.93]
   elif action=="rest":representatives=[.36,2.76,1.66,3.3]
   times.append_array(representatives)
   for i in range(times.size()):
    m.elapsed=times[i];m.action_left=maxf(.001,duration-m.elapsed);view.position=m.feet-View.FEET;view.refresh(1.0/30.0)
    await process_frame
    await RenderingServer.frame_post_draw
    var im=viewport.get_texture().get_image();assert(im!=null and im.get_used_rect().has_area(),"Empty render")
    var filename="frames/%s_%s_%02d.png"%[age,action,i];assert(im.save_png(output.path_join(filename))==OK)
    var sample=view.generated_sample;assert(sample.action==("silly" if action in ["stumble","sneeze"] else action),"Wrong action: "+str(sample.action)+" expected "+action)
    assert(is_zero_approx(float(view.sprite.material.get_shader_parameter("frame_mix"))),"Runtime crossfade")
    var bounds=view.visible_pet_bounds();assert(bounds.position.x>=0 and bounds.end.x<=320 and bounds.position.y>=0 and bounds.end.y<=256,"Clipped body")
    frames.append({"file":filename,"t":m.elapsed,"index":sample.index,"action":sample.action,"scale":[view.sprite.scale.x,view.sprite.scale.y],"mouth":[sample.mouth.x,sample.mouth.y],"hand":[sample.hand.x,sample.hand.y],"texture_md5":view.sprite.texture.get_image().get_data().hex_encode().md5_text(),"bounds":[bounds.position.x,bounds.position.y,bounds.size.x,bounds.size.y]})
   records[age+"/"+action]=frames
  view.free()
 records["metadata"]={"renderer":RenderingServer.get_video_adapter_name(),"method":RenderingServer.get_current_rendering_method(),"viewport":[320,256],"save_access":"No PetState instantiated; isolated APPDATA"}
 FileAccess.open(output.path_join("render-records.json"),FileAccess.WRITE).store_string(JSON.stringify(records,"\t"))
 print("ACTIONS11_RENDER PASS");quit()
