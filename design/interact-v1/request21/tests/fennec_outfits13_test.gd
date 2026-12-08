extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Art=preload("res://scripts/generated_species_art.gd")
const Layer=preload("res://scripts/outfit_layer.gd")
const Home=preload("res://scripts/home_animation.gd")
const Silly=preload("res://scripts/slapstick.gd")
var checks=0
func ck(ok,msg):
 checks+=1
 assert(ok,msg)
func _initialize():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 var layer=Layer.new()
 for age in ["adult","baby"]:
  for style in range(1,4):
   var hashes={}
   for color in range(6):
    var tex=layer.outfit_texture(5,age,style,color);ck(tex!=null,"garment exists")
    var im=tex.get_image();ck(im.get_size()==Vector2i(256,256),"canvas");ck(im.get_used_rect().has_area(),"nonempty")
    hashes[im.get_data().hex_encode().md5_text()]=true
    ck(im.get_data()==layer.outfit_texture(5,"adult",style,color).get_image().get_data(),"baby pixel shared")
   ck(hashes.size()==6,"six distinct colors")
  var m=Motion.new();m.species=5;m.growth_stage=2 if age=="adult" else 0;m.growth_scale=1.0 if age=="adult" else .65;m.phase="wave";m.elapsed=.9
  ck(Art.action_for(m)=="wave" and Art.sample(m).action=="wave","fox wave")
  m.held=true;m.pointer_grab=true;ck(Art.action_for(m)=="idle","held wave idle");m.carried=true;ck(Art.action_for(m)=="carry","carried precedence")
  m.held=false;m.carried=false;m.pointer_grab=false;m.phase="home_use";m.visit_id="home_tea";m.outfit_style=1;ck(not Home.active(m),"home disabled in outfit")
  m.phase="silly";m.silly_kind="sneeze";ck(not Silly.available(m),"slapstick disabled in outfit")
 for sp in [4,6]:
  var m=Motion.new();m.species=sp;m.phase="wave";ck(Art.action_for(m)=="idle","other species wave unchanged")
  for style in range(1,4):ck(layer.outfit_texture(sp,"adult",style,0)!=null,"other clothes preserved")
 layer.free()
 print("OUTFITS13_TEST PASS checks=",checks);quit()
