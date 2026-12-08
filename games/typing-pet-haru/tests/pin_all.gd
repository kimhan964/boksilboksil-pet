extends "res://tests/accessory_fit.gd"
const BASE_OVERLAP_SPECIES=[2,4,5,6,8,10,11,12,14]
var forbidden_mask=PackedByteArray()
var inner_points=[[],[]]
var tip_points=[[],[]]
var ear_points=[[],[]]
var current_ears=Vector2.ZERO
var texture_images={}
var posed_ear_cache={}
var crown_x=110.0
var crown_y=50.0
var head_width=110.0
func setup(id):
 prepare(id)
 posed_ear_cache.clear()
 crown_x=(C.EYES[id].x+C.EYES[id].z)*100+10
 crown_y=C.HEAD_CROWNS[id].y*200
 var eye_y=(eyes[0].get_center().y+eyes[1].get_center().y)*.5
 var right_edge=crown_x
 for xx in range(roundi(crown_x),210):
  if not opaque(Vector2(xx,eye_y)): break
  right_edge=xx
 head_width=(right_edge-crown_x)*2
 forbidden_mask.resize(220*200)
 inner_points=[[],[]];tip_points=[[],[]];ear_points=[[],[]]
 var rabbit_pink=Rect2()
 if id==0:
  var first=true
  for yy in range(100,350):
   for xx in range(500,710):
    var color=source.get_pixel(xx,yy)
    if color.a>.9 and color.r-color.g>.08 and color.b-color.g>.015:
     var p=Vector2(xx,yy)*200/1024+Vector2(10,0)
     if first: rabbit_pink=Rect2(p,Vector2.ONE*.2);first=false
     else: rabbit_pink=rabbit_pink.expand(p)
  rabbit_pink=rabbit_pink.grow(3)
 for y in range(200):
  for x in range(220):
   var q=Vector2(x,y)
   var blocked=false
   for ear_id in range(2):
    var e=C.RIG_EAR_LINES[id][ear_id]
    var a=Vector2(e[0],e[1])*200+Vector2(10,0)
    var b=Vector2(e[2],e[3])*200+Vector2(10,0)
    var tip=Vector2(e[4],e[5])*200+Vector2(10,0)
    if a.distance_to(b)<1: continue
    var tangent=(b-a).normalized()
    var normal=tangent.orthogonal()
    if (tip-a).dot(normal)<0: normal=-normal
    var d=q-a
    var h=(tip-a).dot(normal)
    var along=d.dot(tangent)
    var above=d.dot(normal)
    if above>0 and above<h*1.4 and along>0 and along<a.distance_to(b) and opaque(q):
     var pixel=source.get_pixelv(Vector2i((q-Vector2(10,0))*1024/200))
     var pink=pixel.r>.7 and pixel.g>.35 and pixel.b>.4 and pixel.r-pixel.g>.08 and pixel.b-pixel.g>-.03
     # Basal outline may touch; preserve the colored inner ear and upper ear body.
     var inner=pink
     var eroded=opaque(q+Vector2(2,0)) and opaque(q-Vector2(2,0)) and opaque(q+Vector2(0,2)) and opaque(q-Vector2(0,2))
     if id in [4,6,11] and eroded and maxf(pixel.r,maxf(pixel.g,pixel.b))<(.35 if id==6 else .65): inner=true
     if id==5 and eroded and pixel.r>.93 and pixel.g>.87 and pixel.b>.8: inner=true
     if id==14 and eroded and pixel.r>.93 and pixel.r-pixel.b>.06: inner=true
     if inner: inner_points[ear_id].append(q)
     ear_points[ear_id].append(Vector3(q.x,q.y,above))
     if inner and id not in BASE_OVERLAP_SPECIES: blocked=true
   for r in eyes+cheeks+hands:
    if r.has_point(q): blocked=true
   # Keep forehead patterns below the top rim intact (mask, brows, wool curls).
   if id in [2,10] and q.x>crown_x-14 and q.x<crown_x+9 and q.y>crown_y+3 and q.y<crown_y+28 and opaque(q):
    var ink=source.get_pixelv(Vector2i((q-Vector2(10,0))*1024/200))
    if (id==2 and ink.r<.8 and ink.b<.65) or (id==10 and ink.r-ink.g>.1 and ink.g-ink.b>.1 and ink.b<.58): blocked=true
   if id==13 and absf(q.x-crown_x)<20 and q.y>crown_y+20 and q.y<crown_y+43 and opaque(q): blocked=true
   if id==0:
    blocked=false
    for region in eyes+cheeks+hands+[rabbit_pink,Rect2(77,89,19,12),Rect2(125,89,20,12)]:
     if region.has_point(q): blocked=true
   forbidden_mask[y*220+x]=int(blocked)
 if id in BASE_OVERLAP_SPECIES:
  # Measure the complete colored patch, including the part below the rig attachment line.
  inner_points=[[],[]]
  for ear_id in range(2):
   var e=C.RIG_EAR_LINES[id][ear_id]
   var a=Vector2(e[0],e[1])*200+Vector2(10,0)
   var b=Vector2(e[2],e[3])*200+Vector2(10,0)
   var tip=Vector2(e[4],e[5])*200+Vector2(10,0)
   var region=Rect2(a,Vector2.ZERO).expand(b).expand(tip).grow(10)
   for yy in range(maxi(0,floori(region.position.y)),mini(200,ceili(region.end.y))):
    for xx in range(maxi(0,floori(region.position.x)),mini(220,ceili(region.end.x))):
     var q=Vector2(xx,yy)
     if not opaque(q): continue
     var pixel=source.get_pixelv(Vector2i((q-Vector2(10,0))*1024/200))
     var inner=pixel.r>.7 and pixel.g>.35 and pixel.b>.4 and pixel.r-pixel.g>.08 and pixel.b-pixel.g>-.03
     var eroded=opaque(q+Vector2(2,0)) and opaque(q-Vector2(2,0)) and opaque(q+Vector2(0,2)) and opaque(q-Vector2(0,2))
     if id in [4,6,11] and eroded and maxf(pixel.r,maxf(pixel.g,pixel.b))<(.35 if id==6 else .65): inner=true
     if id==5 and eroded and pixel.r>.93 and pixel.g>.87 and pixel.b>.8: inner=true
     if id==14 and eroded and pixel.r>.93 and pixel.r-pixel.b>.06: inner=true
     if inner: inner_points[ear_id].append(q)
 for ear_id in range(2):
  var max_height=0.0
  for p in ear_points[ear_id]: max_height=maxf(max_height,p.z)
  for p in ear_points[ear_id]:
   if p.z>=max_height*.5: tip_points[ear_id].append(Vector2(p.x,p.y))
 if fitting:
  var original=forbidden_mask.duplicate()
  for k in range(44000):
   for delta in [-221,-220,-219,-1,1,219,220,221]:
    if original[clampi(k+delta,0,43999)]: forbidden_mask[k]=1
func ear_position(point,ear_id,angle):
 var e=C.RIG_EAR_LINES[species][ear_id]
 var a=Vector2(e[0],e[1])*200+Vector2(10,0)
 var b=Vector2(e[2],e[3])*200+Vector2(10,0)
 var tip=Vector2(e[4],e[5])*200+Vector2(10,0)
 if a.distance_to(b)<1: return point
 var tangent=(b-a).normalized()
 var normal=tangent.orthogonal()
 var pivot=(a+b)*.5
 if (tip-pivot).dot(normal)<0: normal=-normal
 var height=(tip-pivot).dot(normal)
 var result=point
 for step in range(5):
  var along=(result-a).dot(tangent)/a.distance_to(b)
  var h=(result-pivot).dot(normal)/height
  var weight=smoothstep(0.,.7,h)*smoothstep(0.,.15,along)*(1-smoothstep(.85,1.,along))*(1-smoothstep(1.1,1.3,h))
  result=point+tangent*angle*26*weight
 return result
func covered_area(points,pin,t,ear_id,angle,layer_name):
 var inverse=t.affine_inverse()
 var rect=pin.asset_rect()
 if not texture_images.has(pin.kind): texture_images[pin.kind]=pin.texture_for(pin.kind).get_image()
 var image=texture_images[pin.kind]
 var key=layer_name+str(ear_id)+str(angle)
 if not posed_ear_cache.has(key):
  var moved=[]
  for q in points: moved.append(ear_position(q,ear_id,angle))
  posed_ear_cache[key]=moved
 var covered=0
 for q in posed_ear_cache[key]:
  var p=inverse*q
  if not rect.has_point(p): continue
  var texel=Vector2i((p-rect.position)/rect.size*Vector2(image.get_size()))
  if image.get_pixelv(texel).a>.5: covered+=1
 return float(covered)/maxi(1,points.size())
func head_rim(x):
 var dx=clampf((x-crown_x)/(head_width*.5),-.99,.99)
 return crown_y+head_width*.5*(1-sqrt(1-dx*dx))
func measure(pin,t):
 var count=0
 var inside=0
 var blocked=0
 var contact=0
 for p in samples(pin):
  var q=t*p
  count+=1
  var key=clampi(roundi(q.y),0,199)*220+clampi(roundi(q.x),0,219)
  blocked+=forbidden_mask[key]
  if fitting and blocked>0: return {"inside":0.,"blocked":blocked,"contact":0}
  if opaque(q) and (species not in BASE_OVERLAP_SPECIES or q.y>=head_rim(q.x)):
   inside+=1
   if not opaque(q+Vector2(0,-2)) or (species in BASE_OVERLAP_SPECIES and q.y-head_rim(q.x)<2): contact+=1
 var coverage=float(inside)/maxi(1,count)
 if fitting and (coverage<.205 or coverage>.345 or contact==0): return {"inside":coverage,"blocked":blocked,"contact":contact,"inner_overlap":0.,"tip_overlap":0.}
 var inner_overlap=0.0
 var tip_overlap=0.0
 if species in BASE_OVERLAP_SPECIES:
  for ear_id in range(2):
   for angle in ([0.,.18,-.063] if fitting else [current_ears[ear_id]]):
    inner_overlap=maxf(inner_overlap,covered_area(inner_points[ear_id],pin,t,ear_id,angle,"inner"))
    tip_overlap=maxf(tip_overlap,covered_area(tip_points[ear_id],pin,t,ear_id,angle,"tip"))
 return {"inner_overlap":inner_overlap,"tip_overlap":tip_overlap,"inside":float(inside)/maxi(1,count),"blocked":blocked,"contact":contact,"right_fraction":(t.origin.x-crown_x)/head_width,"rotation":rad_to_deg(t.get_rotation()),"head_width":head_width}
func solve_pin(pin):
 var best=[]
 var cost=INF
 var nearest={}
 var nearest_cost=INF
 for x in range(ceili(crown_x+head_width*.14),roundi(crown_x+head_width*.49)):
  var surface=crown_y+head_width*.5*(1-sqrt(1-pow(minf(.99,(x-crown_x)/(head_width*.5)),2)))
  for y in range(maxi(roundi(crown_y-5),roundi(surface-12)),roundi(surface+6)):
   for degree in [15,20,25,30]:
    for scale_ in [1.,.95,.9]:
     var t=Transform2D(deg_to_rad(degree),Vector2.ONE*scale_,0,Vector2(x,y))
     var m=measure(pin,t)
     if m.inside<.205 or m.inside>.345 or m.blocked>0 or m.contact==0: continue
     var penalty=m.inner_overlap+10*m.tip_overlap
     if penalty<nearest_cost: nearest_cost=penalty;nearest={"x":x,"y":y,"angle":degree,"scale":scale_,"metrics":m}
     if m.inner_overlap>.19 or m.tip_overlap>0: continue
     var score=absf(m.inside-.275)*20+absf(x-crown_x-head_width*.23)*.15+absf(degree-25)*.02+(1-scale_)*8
     if score<cost: cost=score;best=[(x-10)/200.,y/200.,degree,scale_]
 if best.is_empty(): print("NO_FIT ",C.IDS[species]," ",pin.kind," ",nearest)
 return best
func run():
 var kinds=["ribbon","clover","daisy","star","friedegg"]
 if "--fit" in OS.get_cmdline_user_args():
  fitting=true
  var output=JSON.parse_string(FileAccess.get_file_as_string("res://builds/pin-all-fits.json")) if "--retry" in OS.get_cmdline_user_args() or "--squirrel" in OS.get_cmdline_user_args() else {}
  for id in ([2] if "--squirrel" in OS.get_cmdline_user_args() else BASE_OVERLAP_SPECIES):
   setup(id)
   if not output.has(C.IDS[id]): output[C.IDS[id]]={}
   for kind in kinds:
    if "--retry" in OS.get_cmdline_user_args() and output[C.IDS[id]].has(kind) and not output[C.IDS[id]][kind].is_empty(): continue
    var pin=P.new()
    pin.kind=kind
    var f=solve_pin(pin)
    output[C.IDS[id]][kind]=f
    print("FIT ",C.IDS[id]," ",kind," ",f)
    if f.is_empty(): failure=true
    pin.free()
  FileAccess.open("res://builds/pin-all-fits.json",FileAccess.WRITE).store_string(JSON.stringify(output))
  quit(1 if failure else 0)
  return
 var app=preload("res://tests/visual_app.gd").new()
 root.add_child(app)
 app.combo_effects=false
 app.show_lights=false
 app.bridge.connected=true
 app.widget=preload("res://scripts/widget.gd").new()
 app.widget.app=app
 app.add_child(app.widget)
 app.scale_factor=1.1
 var sheet=Image.create(4*220,16*220,false,Image.FORMAT_RGBA8)
 sheet.fill(Color("fff7ec"))
 var report=[]
 for id in range(16):
  setup(id)
  app.species=id
  app.widget.load_friend()
  app.widget.place()
  for kind in kinds:
   app.collection.equipped[str(id)]={"pin":kind}
   app.widget.apply_cosmetics()
   for pose in range(3):
    var rig=app.widget.typing_rig
    rig.reset()
    rig.next_hand=0 if pose==1 else 1
    if pose>0: app.widget.advance(.001,1);app.widget.advance(.075,0)
    else: app.widget.advance(0,0)
    var pin=app.widget.pin
    var t=rig.face_transform().affine_inverse()*pin.transform
    current_ears=rig.ears
    var m=measure(pin,t)
    m["species"]=C.IDS[id];m["kind"]=kind;m["pose"]=pose
    m["clip"]=not Rect2(Vector2.ZERO,Vector2(app.widget.size)).encloses(pin.get_global_transform()*pin.asset_rect())
    if m.inside<.2 or m.inside>.35 or m.blocked>0 or m.contact==0 or m.clip or pin.z_index!=3 or m.right_fraction<.14 or m.rotation<14.9 or m.inner_overlap>.2 or m.tip_overlap>0 or (id in BASE_OVERLAP_SPECIES and t.get_scale().x<.899):
     failure=true;print("PIN_FAIL ",m)
    report.append(m)
    await process_frame
    await RenderingServer.frame_post_draw
    if kind in ["ribbon","star"] and pose<2:
     var col=(0 if kind=="ribbon" else 2)+pose
     sheet.blend_rect(app.widget.get_texture().get_image(),Rect2i(88,0,220,220),Vector2i(col*220,id*220))
 sheet.save_jpg("res://builds/pin-all.jpg",.97)
 for page in range(4):
  sheet.get_region(Rect2i(0,page*880,880,880)).save_jpg("res://builds/pin-all-page-%d.jpg"%page,.97)
 FileAccess.open("res://builds/pin-all-report.json",FileAccess.WRITE).store_string(JSON.stringify(report))
 print("PIN_ALL_","FAIL" if failure else "PASS",": 16 species x 5 pins x 3 poses; right >=14% head width, rotation >=15deg, overlap 20-35%, contour contact, inner ear coverage <=20%, upper ear half/face clear, no clipping")
 app.free()
 quit(1 if failure else 0)
