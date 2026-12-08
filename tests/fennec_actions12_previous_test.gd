extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Art=preload("res://scripts/generated_species_art.gd")
const Silly=preload("res://scripts/slapstick.gd")
const F=preload("res://scripts/fennec_prototype.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const ACTIONS=["look","sniff","wave","stretch","groom","rub","toy","rest"]
var checks=0
var failures=[]
func check(ok,label):
 checks+=1
 if not ok:failures.append(label)
func same(a,b):return a.get_image().get_data()==b.get_image().get_data()
func _initialize():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 for age in ["adult","baby"]:
  var m=Motion.new();m.species=5;m.growth_stage=2 if age=="adult" else 0;m.growth_scale=1.0 if age=="adult" else .65;m.smooth_walk_enabled=true;m.rabbit_pilot=false;m.autonomy=false;m.outfit_style=0;m.elapsed=1.0;m.action_left=2
  for action in ACTIONS:
   var bank=Art.frames(5,age,action);check(bank.size()==16,"16 "+action);check(same(bank[0],bank[15]) if action=="rest" else (same(bank[0],F.idle()) and same(bank[15],F.idle())),"endpoints "+action)
   var hashes={}
   for i in range(16):
    hashes[bank[i].get_image().get_data().hex_encode().md5_text()]=true
    var s=Art.sample_frame(5,age,action,i);check(s.height==197 and s.anchor==Vector2(128,232) and s.get("fennec_authored",false),"calibration "+action)
   check(hashes.size()>4,"dynamic "+action)
   check(Art.data(5).stages[age].sequences[action].duration==Art.data(4).stages[age].sequences[action].duration,"tempo "+action)
  var view=View.new();view.motion=m;view.sprite=Sprite2D.new();view.sprite.centered=false;view.add_child(view.sprite);view.sprite.material=ShaderMaterial.new();view.sprite.material.shader=preload("res://scripts/animal_blend.gdshader")
  for phase in ["look","sniff","stretch","groom","rub","inspect","ball_ready","greet","askplay","relax"]:
   m.phase=phase;m.visit_id="";var expected={"inspect":"look","ball_ready":"look","greet":"wave","askplay":"wave","relax":"rest"}.get(phase,phase);view.generated_last_action="";view.show_generated_species();check(view.generated_sample.action==expected,"final shared route "+phase)
  for id in ["plant","acorn","other"]:
   m.phase="prop_use";m.visit_id=id;view.show_generated_species();check(view.generated_sample.action==("rest" if id=="other" else "toy"),"prop "+id)
  for kind in ["inspect","anticipate","greet","askplay"]:
   m.phase="react";m.reaction=kind;m.reaction_time=1;m.reaction_duration=2;view.show_generated_species();check(view.generated_sample.action==("look" if kind in ["inspect","anticipate"] else "wave"),"reaction "+kind)
  m.reaction="";m.phase="drink";m.visit_id="water";view.show_generated_species();check(view.generated_sample.action=="sniff","bowl sniff")
  m.phase="relax";m.visit_id="";m.stay_after_visit=true;m.action_left=30
  for i in range(100):m.elapsed=1+float(i)*.1;check(Art.sample(m).index in range(6,11),"rest no wake in loop")
  m.stay_after_visit=false;m.action_left=.3;check(Art.sample(m).index==12,"rest rising key")
  for kind in ["stumble","sneeze"]:
   m.phase="silly";m.silly_kind=kind;m.elapsed=1;m.action_left=2
   var bank=Silly.frames(m,kind);check(bank.size()==60,"slap60");check(same(bank[0],F.idle()) and same(bank[59],F.idle()),"slap endpoints")
   for i in range(60):
    m.elapsed=float(i)/60*Silly.DURATIONS[kind];view.show_generated_species();check(view.generated_sample.action=="silly" and view.generated_sample.height==197,"final slap route")
   check(Vector2(Silly.metadata(m).root[0],Silly.metadata(m).root[1])==Vector2(128,232),"slap root")
  m.silly_kind="stumble";m.elapsed=float(Silly.DURATIONS.stumble)*.505;check(Silly.sample(m).index==30,"prone key at installed clock midpoint")
  m.phase="home_use";m.visit_id="home_sofa";check(Art.sample(m).get("home_animation",false),"implemented home route")
  view.free()
 for species in [4,6]:
  for action in ACTIONS:check(Art.frames(species,"adult",action).size()==16,"other species bank")
 for f in failures:printerr("ACTIONS12_PREVIOUS_FAIL ",f)
 print("ACTIONS12_PREVIOUS_TEST ","PASS" if failures.is_empty() else "FAIL"," checks=",checks)
 quit(0 if failures.is_empty() else 1)
