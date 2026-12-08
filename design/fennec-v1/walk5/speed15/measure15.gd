extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Smooth=preload("res://scripts/smooth_species_art.gd")
const Catalog=preload("res://scripts/animal_catalog.gd")
const State=preload("res://scripts/pet_state.gd")
func _initialize():call_deferred("run")
func run():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 var rows=[]
 for species in range(1,16):
  for baby in [false,true]:
   var state=State.new();state.growth={str(species):0 if baby else 36}
   var m=Motion.new();m.species=species;m.growth_stage=0 if baby else 2;m.growth_scale=state.growth_scale(species);m.smooth_walk_enabled=true;m.autonomy=false;m.phase="wander";m.feet=Vector2(1000,1000);m.target=Vector2(100000,1000);m.bounds=Rect2(0,0,200000,20000)
   var meta=Smooth.spec(m);var stride=m.smooth_walk_cycle.stride_length(m,meta);var duration=float(meta.cycle_seconds)
   m.smooth_walk_cycle.beginning=false
   for i in range(4800):m.advance_travel(duration*10.0/4800,1.0)
   rows.append({"species":Catalog.IDS[species],"id":species,"age":"baby" if baby else "adult","growth_scale":m.growth_scale,"scale":Catalog.visual_height(species)*m.growth_scale/float(meta.reference_height),"cycle_s":duration,"stride_px":stride,"speed_px_s":(m.feet.x-1000)/(duration*10),"formula_px_s":stride/duration,"metadata":meta})
 var out=""
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--out="):out=arg.trim_prefix("--out=")
 FileAccess.open(out,FileAccess.WRITE).store_string(JSON.stringify(rows,"  "));print("MEASURE15 PASS rows=",rows.size());quit()
