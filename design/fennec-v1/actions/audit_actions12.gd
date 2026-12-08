extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Album=preload("res://scripts/v1_action_album_data.gd")
const F=preload("res://scripts/fennec_prototype.gd")
var output=""
var hashes={}
func hashtex(t):
 var id=t.get_instance_id()
 if not hashes.has(id):hashes[id]=t.get_image().get_data().hex_encode().md5_text()
 return hashes[id]
func _initialize():call_deferred("run")
func run():
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--render-output="):output=arg.trim_prefix("--render-output=")
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 var cases=JSON.parse_string(FileAccess.get_file_as_string(output.path_join("cases.json")));var records=[];var idle_hash=hashtex(F.idle())
 assert(cases.size()==105)
 for age in ["adult","baby"]:
  var v=View.new();var initial=Motion.new();initial.species=5;v.motion=initial;root.add_child(v)
  for c in cases:
   var m=Motion.new();m.species=5;m.growth_stage=2 if age=="adult" else 0;m.growth_scale=1.0 if age=="adult" else .65;m.smooth_walk_enabled=true;m.rabbit_pilot=false;m.autonomy=false;m.bounds=Rect2(0,0,1000,500);m.feet=Vector2(180,222);m.target=m.feet;m.food_id=preload("res://scripts/animal_catalog.gd").DEFAULT_MEALS[5]
   v.motion=m;v.generated_last_action="";v.generated_transition=""
   var unique={};var idle=0;var banks={}
   for tick in range(61):
    var time=float(c.duration)*float(tick)/60*.999
    m.phase="idle";m.held=false;m.carried=false;m.pointer_grab=false;m.landing_left=0;m.joy_left=0;m.visit_id="";m.reaction="";m.outfit_style=0;m.hold_release={};m.stay_after_visit=false;m.silly_kind="";m.elapsed=time;m.reaction_time=time;m.reaction_duration=2;m.action_left=maxf(.01,float(c.duration)-time);m.walk_phase=fposmod(time/.8,1.0)
    if c.has("album"):Album.sample(m,str(c.album),time)
    else:
     m.phase=str(c.phase)
     for key in c:
      if key not in ["id","phase","duration","label","album"]:m.set(key,c[key])
     if str(c.id)=="hold/pickup":m.carry_elapsed=time
     if str(c.id)=="hold/struggle":m.carry_elapsed=3+time
     if m.phase=="silly" and m.silly_kind.is_empty():m.silly_kind="sneeze"
    v.position=m.feet-View.FEET;v.refresh(1.0/30)
    assert(v.sprite.texture!=null)
    var h=hashtex(v.sprite.texture);unique[h]=true
    if h==idle_hash:idle+=1
    banks[str(v.generated_sample.get("bank",v.generated_sample.get("action","")))]=true
   records.append({"id":c.id,"age":age,"samples":61,"idle_samples":idle,"idle_only":idle==61,"unique":unique.size(),"banks":banks.keys()})
  v.free()
 FileAccess.open(output.path_join("allactions-audit.json"),FileAccess.WRITE).store_string(JSON.stringify({"cases":105,"ages":2,"samples_per_case":61,"idle_hash":idle_hash,"records":records},"\t"))
 print("ACTIONS12_AUDIT PASS records=",records.size());quit()
