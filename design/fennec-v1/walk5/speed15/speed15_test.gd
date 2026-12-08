extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Smooth=preload("res://scripts/smooth_species_art.gd")
func _initialize():call_deferred("run")
func run():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 var checks=0
 for baby in [false,true]:
  for direction in [-1,1]:
   var m=Motion.new();m.species=5;m.growth_stage=0 if baby else 2;m.growth_scale=.93 if baby else 1.0;m.smooth_walk_enabled=true;m.autonomy=false;m.phase="wander";m.feet=Vector2(1000,1000);m.target=m.feet+Vector2(direction*10000,0);m.bounds=Rect2(-100000,0,200000,20000);m.smooth_walk_cycle.beginning=false
   var meta=Smooth.spec(m);assert(absf(float(meta.cycle_seconds)-1.4666666666667)<.0001);checks+=1
   var target=8.329653170888736 if baby else 9.066785257389185
   for i in range(4800):m.advance_travel(float(meta.cycle_seconds)*10/4800,1.0)
   var speed=absf(m.feet.x-1000)/(float(meta.cycle_seconds)*10);assert(absf(speed-target)<.01);checks+=1
   for i in range(60):assert(meta.travel_curve[i+1]>=meta.travel_curve[i]-.000001);checks+=1
 print("SPEED15_TEST PASS checks=",checks);quit()
