extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Art=preload("res://scripts/generated_species_art.gd")
const F=preload("res://scripts/fennec_prototype.gd")
const Smooth=preload("res://scripts/smooth_species_art.gd")
var failures=[]
var checks=0
func check(ok,label):
 checks+=1
 if not ok:failures.append(label)
func same(a,b):return a.get_image().get_data()==b.get_image().get_data()
func _initialize():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 for age in ["adult","baby"]:
  var m=Motion.new();m.species=5;m.growth_stage=2 if age=="adult" else 0;m.growth_scale=1.0 if age=="adult" else .65;m.smooth_walk_enabled=true;m.autonomy=false;m.rabbit_pilot=false;m.elapsed=1.1;m.action_left=2.0
  check(same(Smooth.frames(5,age,"idle")[0],F.idle()),"same walk idle "+age)
  for action in ["eat","drink","sleep","pet"]:
   var bank=Art.frames(5,age,action);check(bank.size()==16,"16 cels "+action)
   check(same(bank[0],F.idle()) and same(bank[15],F.idle()),"exact endpoints "+action)
   var hashes={}
   for i in range(16):
    hashes[bank[i].get_image().get_data().hex_encode().md5_text()]=true
    var s=Art.sample_frame(5,age,action,i);check(s.action==action and s.get("fennec_authored",false),"authored frame "+action)
    check(s.height==197.0 and s.anchor==Vector2(128,232),"fixed camera "+action)
   check(hashes.size()>4,"RIFE retained "+action)
  for phase in ["eat","drink","doze","pet","cuddle"]:
   m.phase=phase;m.visit_id="home_water" if phase=="drink" else "meal"
   check(Art.sample(m).action=={"doze":"sleep","cuddle":"pet"}.get(phase,phase),"route "+phase)
  for kind in ["pet","yum","full","gift","nest"]:
   m.phase="react";m.reaction=kind;m.reaction_time=1;m.reaction_duration=2
   check(Art.sample(m).action=="pet","reaction "+kind)
  for phase in ["look","groom","stretch","rub","relax","home_use","silly"]:
   m.phase=phase;m.visit_id="home_sofa";check(same(Art.sample(m).texture,F.idle()),"unsupported remains idle "+phase)
  m.phase="eat";m.carried=true;check(Art.sample(m).action=="carry","carry priority");m.carried=false
  m.phase="drink";m.visit_id="water";check(Art.sample(m).action=="idle","unimplemented bowl sniff preserved")
  # Exercise final View override and shader anchors, not only the low-level sampler.
  var view=preload("res://scripts/desktop_pet_view.gd").new();view.motion=m;view.sprite=Sprite2D.new();view.sprite.centered=false;view.add_child(view.sprite);view.sprite.material=ShaderMaterial.new();view.sprite.material.shader=preload("res://scripts/animal_blend.gdshader")
  for visit in ["bowl","meal","snack","hand_feed","home_food"]:
   m.phase="eat";m.visit_id=visit;m.food_id=5;m.elapsed=2.0;m.held=false;m.joy_left=0
   view.show_generated_species();check(view.generated_sample.action=="eat","final view meal "+visit);check(bool(view.sprite.material.get_shader_parameter("has_meal")),"separate food "+visit)
   check(view.generated_sample.mouth==Art.sample(m).mouth,"manifest mouth not old fox offset "+visit)
  for kind in ["pet","yum","full","gift","nest"]:
   m.phase="react";m.reaction=kind;m.reaction_time=1;m.reaction_duration=2
   view.show_generated_species();check(view.generated_sample.action=="pet","final view reaction "+kind)
  m.phase="pet";m.held=true;m.pointer_grab=false;m.joy_left=1;m.elapsed=1
  view.show_generated_species();check(view.generated_sample.action=="pet","rub held uses new pet bank")
  view.free();m.held=false;m.joy_left=0
  m.phase="doze";m.stay_after_visit=true;m.action_left=30
  for tick in range(100):
   m.elapsed=1.0+float(tick)*.1;var asleep=Art.sample(m)
   check(asleep.index>=6 and asleep.index<=10,"long sleep excludes wake key")
  m.stay_after_visit=false
  var jump=preload("res://scripts/jump_gait.gd").calibrated_frames(5,age,F.frames("jump"),F.idle());check(jump.size()==17 and same(jump[0],F.idle()) and same(jump[16],F.idle()),"jump clock endpoints")
 for species in [4,6]:
  check(Art.frames(species,"adult","eat").size()==16,"other species bank "+str(species))
 for failure in failures:printerr("ACTIONS10_REGRESSION_FAIL ",failure)
 print("ACTIONS10_REGRESSION_TEST ","PASS" if failures.is_empty() else "FAIL"," checks=",checks)
 quit(0 if failures.is_empty() else 1)
