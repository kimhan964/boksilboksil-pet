extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Smooth=preload("res://scripts/smooth_species_art.gd")
func _initialize():call_deferred("run")
func run():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 var checks=0
 for baby in [false,true]:
  for facing in [-1,1]:
   var m=Motion.new();m.species=5;m.growth_stage=0 if baby else 2;m.growth_scale=.93 if baby else 1.;m.smooth_walk_enabled=true;m.phase="wander";m.autonomy=false;m.feet=Vector2(1000,1000);m.target=m.feet+Vector2(facing*10000,0);m.bounds=Rect2(-100000,0,200000,20000);m.smooth_walk_cycle.beginning=false
   var spec=Smooth.spec(m);assert(spec.count==60 and spec.travel_sample_mode=="linear" and absf(spec.cycle_seconds-1.)<.00001);assert(Smooth.frames(5,"baby" if baby else "adult").size()==60);checks+=2
   var target=8.329653170888736 if baby else 9.066785257389185
   for i in range(600):
    var before=m.feet.x;m.advance_travel(1./60,1.);var dx=(m.feet.x-before)*facing;assert(dx>0 and absf(dx-target/60)<.0002);checks+=1
   assert(absf(absf(m.feet.x-1000)/10-target)<.001);checks+=1
 print("SMOOTH18_TEST PASS checks=",checks," continuous_60hz_ticks=2400");quit()
