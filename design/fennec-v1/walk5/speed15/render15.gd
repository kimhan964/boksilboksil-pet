extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Smooth=preload("res://scripts/smooth_species_art.gd")
var output=""
var vp:SubViewport
var proof={}
func _initialize():call_deferred("run")
func motion(species:int,baby:bool,direction:int=1):
 var m=Motion.new();m.species=species;m.growth_stage=0 if baby else 2;m.growth_scale=.93 if baby else 1.0;m.autonomy=false;m.smooth_walk_enabled=true;m.facing=direction;m.phase="wander"
 m.bounds=Rect2(-100000,0,200000,10000);m.feet=Vector2(160,190);m.target=m.feet+Vector2(direction*10000,0);m.smooth_walk_cycle.beginning=false;return m
func render(view,m):
 view.position=m.feet-View.FEET;view.refresh(1.0/60)
 await process_frame;await RenderingServer.frame_post_draw
 return vp.get_texture().get_image()
func run():
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 var folder=output.get_base_dir()
 proof=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("../../build/build-report.json")))
 root.position=Vector2i(-32000,-32000);Engine.max_fps=120
 vp=SubViewport.new();vp.size=Vector2i(400,240);vp.transparent_bg=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 var tracks={}
 for subpixel in [0.0,0.25,0.5,0.75]:
  for baby in [false,true]:
   for direction in [1,-1]:
    var name=("baby" if baby else "adult")+"_"+str(direction)+"_x"+str(subpixel);var m=motion(5,baby,direction);m.feet.x+=subpixel;var view=View.new();view.motion=m;vp.add_child(view);var meta=Smooth.spec(m);var frames=[]
    DirAccess.make_dir_recursive_absolute(folder.path_join(name))
    for i in range(60):
     m.advance_travel(float(meta.cycle_seconds)*(0.1 if i==0 else 1.0)/60,1.0)
     var im=await render(view,m);var cel=int(view.generated_sample.index);var row=proof.frames[cel];var point=Vector2(row.support_source[0],row.support_source[1]);var support=view.sprite.global_transform*point
     var lo=view.sprite.global_transform*Vector2(row.support_bounds[0],point.y);var hi=view.sprite.global_transform*Vector2(row.support_bounds[1],point.y)
     var file=name+"/"+str(i)+".png";im.save_png(folder.path_join(file))
     frames.append({"cel":cel,"file":file,"x":m.feet.x,"support":[support.x,support.y],"roi":[minf(lo.x,hi.x)-1,maxf(lo.x,hi.x)+1],"segment":row.support_segment})
    tracks[name]=frames;view.free()
 vp.size=Vector2i(300,300)
 var actors=[];var views=[]
 for species in [5,4]:
  var m=motion(species,false);m.feet=Vector2(80,130 if species==5 else 270);m.target=m.feet+Vector2(10000,0);var v=View.new();v.motion=m;vp.add_child(v);actors.append(m);views.append(v)
 var strip=[]
 for i in range(12):
  for j in range(2):
   if i>0:
    for tick in range(60):actors[j].advance_travel(.25/60,1.0)
   views[j].position=actors[j].feet-View.FEET;views[j].refresh(.25)
  await process_frame;await RenderingServer.frame_post_draw
  var file="compare_"+str(i)+".png";vp.get_texture().get_image().save_png(folder.path_join(file))
  strip.append({"time":i*.25,"file":file,"fox_x":actors[0].feet.x,"raccoon_x":actors[1].feet.x})
 FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify({"tracks":tracks,"strip":strip},"  "));print("RENDER15 PASS 960 stance cels + 12 comparative frames");quit()
