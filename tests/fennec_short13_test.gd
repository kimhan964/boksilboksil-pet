extends SceneTree
const F=preload("res://scripts/fennec_prototype.gd")
const Art=preload("res://scripts/generated_species_art.gd")
const E=preload("res://scripts/emotion_art.gd")
var checks=0
func ck(ok,label):
 checks+=1
 assert(ok,label)
func _initialize():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 for age in ["adult","baby"]:
  for action in ["eat","drink","pet","carry","look","sniff","wave","stretch","groom","rub","toy"]:
   var frames=Art.frames(5,age,action);ck(frames.size()==16,"S16 "+action)
   ck(frames[0].get_image().get_data()==F.idle().get_image().get_data(),"new idle first "+action)
   ck(frames[15].get_image().get_data()==F.idle().get_image().get_data(),"new idle last "+action)
   for i in range(16):
    var s=Art.sample_frame(5,age,action,i);ck(s.height==197 and s.anchor==Vector2(128,232),"calibration")
    ck(s.texture.get_image().get_used_rect().has_area(),"nonempty")
  var expressions={}
  for kind in E.KINDS:
   var tex=E.texture(5,age,kind);ck(tex!=null,"E4");expressions[tex.get_image().get_data().hex_encode().md5_text()]=true
  ck(expressions.size()==4,"four distinct expressions")
 ck(F.frames("jump",16).size()==16,"jump16")
 print("SHORT13_TEST PASS checks=",checks);quit()
