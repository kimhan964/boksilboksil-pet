extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Home=preload("res://scripts/home_animation.gd")
const Art=preload("res://scripts/generated_species_art.gd")
var checks=0
func ck(ok,msg):
 checks+=1
 assert(ok,msg)
func _initialize():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 for age in ["adult","baby"]:
  var m=Motion.new();m.species=5;m.growth_stage=2 if age=="adult" else 0;m.growth_scale=1.0 if age=="adult" else .65;m.outfit_style=0;m.phase="home_use";m.action_left=10;m.elapsed=2
  for id in Home.KINDS:
   m.visit_id=id;ck(Home.active(m),id)
   var s=Art.sample(m);ck(s.get("home_animation",false) and s.bank==Home.KINDS[id],"shared route "+id)
  for kind in Home.TRACKS:
   var frames=Home.frames(m,kind);ck(frames.size()==6,"six")
   var hashes={}
   for i in range(6):
    var im=frames[i].get_image();var r=im.get_used_rect();ck(r.has_area() and r.position.x>0 and r.end.x<256 and r.position.y>0 and r.end.y<256,"bounds")
    hashes[im.get_data().hex_encode().md5_text()]=true
    var metadata=Home.data(5).stages[age];ck(metadata.reference_height==197 and Vector2(metadata.sequences[kind][i].anchor[0],metadata.sequences[kind][i].anchor[1])==Vector2(128,232),"root")
   ck(hashes.size()==6,"six unique")
  m.visit_id="unknown";ck(not Home.active(m),"unknown fallback")
  m.visit_id="home_tea";m.elapsed=.1;ck(Home.sample(m).bank=="rest","entry");m.elapsed=2;m.action_left=.1;ck(Home.sample(m).bank=="rest","exit")
  m.outfit_style=1;ck(not Home.active(m),"outfit preserved")
 print("ACTIONS12_HOME PASS checks=",checks);quit()
