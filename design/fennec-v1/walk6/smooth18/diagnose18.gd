extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Smooth=preload("res://scripts/smooth_species_art.gd")
func _initialize():call_deferred("run")
func run():
 var output=""
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 var records=[]
 for species in [5,8,4]:
  for baby in [false,true]:
   var m=Motion.new();m.species=species;m.growth_stage=0 if baby else 2;m.growth_scale=.93 if baby else 1.;m.phase="wander";m.autonomy=false;m.smooth_walk_enabled=true;m.bounds=Rect2(-100000,0,200000,10000);m.feet=Vector2(100,190);m.target=Vector2(10000,190);m.smooth_walk_cycle.beginning=false
   var meta=Smooth.spec(m);var samples=[];var step=float(meta.cycle_seconds)/240.;var start=m.feet.x
   var folder=output.get_basename()+"/"+str(species)+("_baby" if baby else "_adult");DirAccess.make_dir_recursive_absolute(folder)
   var frames=Smooth.frames(species,"baby" if baby else "adult")
   for i in range(frames.size()):frames[i].get_image().save_png(folder.path_join(str(i)+".png"))
   for i in range(960):
    m.advance_travel(step,1.0);var s=Smooth.sample(m,"walk")
    samples.append({"t":(i+1)*step,"x":m.feet.x,"phase":m.walk_phase,"cel":s.index,"root_x":s.root_offset.x,"root_y":s.root_offset.y})
   records.append({"species":species,"age":"baby" if baby else "adult","metadata":meta,"scale":preload("res://scripts/animal_catalog.gd").visual_height(species)*m.growth_scale/float(meta.reference_height),"speed_px_s":(m.feet.x-start)/(960*step),"samples":samples,"folder":folder})
 FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify(records));print("DIAGNOSE18 PASS 6 banks 5760 ticks");quit()
