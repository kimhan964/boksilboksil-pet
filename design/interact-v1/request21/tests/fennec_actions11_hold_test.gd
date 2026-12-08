extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Art=preload("res://scripts/generated_species_art.gd")
const Hold=preload("res://scripts/hold_transition_art.gd")
const Struggle=preload("res://scripts/struggle_art.gd")
const Dizzy=preload("res://scripts/dizzy_art.gd")
const F=preload("res://scripts/fennec_prototype.gd")
var checks=0
var failures=[]
func check(ok,label):
 checks+=1
 if not ok:failures.append(label)
func same(a,b):return a.get_image().get_data()==b.get_image().get_data()
func _initialize():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 for age in ["adult","baby"]:
  var m=Motion.new();m.species=5;m.growth_stage=2 if age=="adult" else 0;m.growth_scale=1.0 if age=="adult" else .65;m.smooth_walk_enabled=true;m.rabbit_pilot=false;m.autonomy=false
  var bank=Art.frames(5,age,"carry");check(bank.size()==16,"S16");check(same(bank[0],F.idle()) and same(bank[15],F.idle()),"idle endpoints")
  var sb=Struggle.frames(5,age);check(sb.size()==60,"B60")
  for i in range(60):
   var s=Struggle.sample_at(m,float(i)/60*1.4);check(s.height==197 and s.get("fennec_authored",false),"struggle calibration");check(not same(s.texture,F.idle()),"struggle not idle")
  for i in range(4):check(not same(Dizzy.texture(5,age,i),F.idle()),"D4 not idle")
  for n in Hold.NAMES:
   check(Hold.frames(5,age,n).size()==17,"bridge17 "+n)
   var s=Hold.bridge(m,n,.5);check(s.height==197 and s.get("fennec_authored",false),"bridge calibration")
  check(same(Hold.frames(5,age,"pickup")[0],F.idle()),"pickup exact idle")
  check(same(Hold.frames(5,age,"pickup")[16],bank[6]),"pickup quiet TR exact")
  check(same(Hold.frames(5,age,"recover")[16],F.idle()),"recover idle")
  for i in range(4):
   check(same(Hold.frames(5,age,"release%d"%i)[0],sb[i*15]),"release start exact")
   check(same(Hold.frames(5,age,"release%d"%i)[16],Dizzy.texture(5,age,0)),"release end exact")
  m.pointer_grab=true;m.held=true;m.carried=true;m.carry_started_at=0
  for t in [0.0,.12,.24,1.0,2.1,2.4,3.0]:
   m.carry_elapsed=t;var s=Art.sample(m);check(s.action=="carry" and s.get("hold_visual",false),"held priority")
  m.carry_elapsed=3.6;m.capture_hold_release();m.carried=false;m.held=false;m.pointer_grab=false;m.phase="drop";m.hold_release.elapsed=.1
  check(Art.sample(m).get("hold_visual",false),"release priority")
  m.hold_release.clear();m.phase="dizzy";m.elapsed=4.6;m.landing_left=0
  check(Art.sample(m).bank=="hold-recover","dizzy recover")
  m.phase="home_use";check(same(Art.sample(m).texture,F.idle()),"unsupported fallback")
 for species in [4,6]:check(Struggle.frames(species,"adult").size()==60,"other species B")
 for f in failures:printerr("ACTIONS11_HOLD_FAIL ",f)
 print("ACTIONS11_HOLD_TEST ","PASS" if failures.is_empty() else "FAIL"," checks=",checks)
 quit(0 if failures.is_empty() else 1)
