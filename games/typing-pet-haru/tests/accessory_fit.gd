extends SceneTree
const C=preload("res://scripts/catalog.gd")
const P=preload("res://scripts/pin.gd")
var failure=false
var fitting=false
var source: Image
var species=0
var outline=[]
var eyes=[]
var cheeks=[]
var fit_data={}
var ear_mask=PackedByteArray()
var solid_mask=PackedByteArray()
var sample_cache={}
var hands=[]
func _initialize(): run.call_deferred()
func head_surface(x: float) -> float:
 var crown=.32 if species==0 else C.HEAD_CROWNS[species].y
 var center=110.0 if species==5 else C.HEAD_CROWNS[species].x*200+10
 var dx=clampf((x-center)/59.0,-.99,.99)
 return crown*200+50*(1-sqrt(1-dx*dx))
func ear(point: Vector2,margin: float=0) -> bool:
 if species in [3,7,15]: return false
 if point.y<head_surface(point.x)-2: return true
 for e in C.RIG_EAR_LINES[species]:
  var a=Vector2(e[0],e[1])*200+Vector2(10,0)
  var b=Vector2(e[2],e[3])*200+Vector2(10,0)
  var tip=Vector2(e[4],e[5])*200+Vector2(10,0)
  var tangent=(b-a).normalized()
  var normal=tangent.orthogonal()
  if (tip-a).dot(normal)<0: normal=-normal
  var d=point-a
  if d.dot(normal)>-margin and d.dot(normal)<(tip-a).dot(normal)*1.3+margin and d.dot(tangent)>-margin and d.dot(tangent)<a.distance_to(b)+margin:
   return true
 return false
func opaque(p: Vector2) -> bool:
 var q=Vector2i((p-Vector2(10,0))*1024/200)
 return Rect2i(0,0,1024,1024).has_point(q) and source.get_pixelv(q).a>.5
func prepare(id: int):
 species=id
 source=Image.new()
 source.load_png_from_buffer(FileAccess.get_file_as_bytes(C.folder(id)+"/idle.png"))
 ear_mask.resize(220*200)
 solid_mask.resize(220*200)
 for yy in range(200):
  for xx in range(220):
   solid_mask[yy*220+xx]=int(opaque(Vector2(xx,yy)))
   ear_mask[yy*220+xx]=int(ear(Vector2(xx,yy),2) and opaque(Vector2(xx,yy)))
 outline.clear()
 for x in range(220):
  var top=150.0
  for y in range(10,145):
   if opaque(Vector2(x,y)) and not ear(Vector2(x,y)):
    top=y
    break
  outline.append(maxf(top,head_surface(x)))
 var meta=JSON.parse_string(FileAccess.get_file_as_string(C.folder(id)+"/rig/rig.json"))
 eyes.clear(); cheeks.clear(); hands.clear()
 for i in range(2):
  var center=Vector2(meta.centers[i][0],meta.centers[i][1])*200+Vector2(10,0)
  var radius=Vector2(meta.radii[i][0],meta.radii[i][1])*200/1024
  hands.append(Rect2(center-radius*1.5-Vector2(5,8),radius*3+Vector2(10,8)))
 for face in meta.face:
  for pair in [["eye",eyes],["cheek",cheeks]]:
   var r=face[pair[0]]
   pair[1].append(Rect2(Vector2(r[0],r[1])*200/1024+Vector2(10,0),Vector2(r[2],r[3])*200/1024).grow(2))
func samples(pin) -> Array:
 var cache_key=pin.kind+str(pin.rabbit_headphones)
 if sample_cache.has(cache_key): return sample_cache[cache_key]
 var im=pin.texture_for(pin.kind).get_image()
 var stride=6 if fitting else 1
 var rect=pin.asset_rect()
 var points=[]
 for y in range(0,im.get_height(),stride):
  for x in range(0,im.get_width(),stride):
   if im.get_pixel(x,y).a>.5:
    points.append(rect.position+Vector2(x+.5,y+.5)/Vector2(im.get_size())*rect.size)
 sample_cache[cache_key]=points
 return points
func metrics(points: Array,t: Transform2D,hat: bool) -> Vector3:
 var overlap=0
 var on_head=0
 var low=-INF
 var lowest=Vector2.ZERO
 var forbidden=0
 for p in points:
  var q=t*p
  var key=clampi(roundi(q.y),0,199)*220+clampi(roundi(q.x),0,219)
  overlap+=ear_mask[key]
  on_head+=solid_mask[key]
  if q.y>low: low=q.y; lowest=q
  if not hat:
   for r in eyes+cheeks+hands:
    if r.has_point(q): forbidden+=1
 var gap=absf(lowest.y-outline[clampi(roundi(lowest.x),0,219)])
 if not hat: gap=forbidden
 return Vector3(float(overlap)/maxi(1,points.size()),gap,float(on_head)/maxi(1,points.size()))
func solve(pin) -> Array:
 var points=samples(pin)
 var hat=P.is_hat(pin.kind)
 var best=[]
 var score=INF
 var center=(C.EYES[species].x+C.EYES[species].z)*100+10
 if species==5: center=110
 for scale_ in ([.85,.925,1.] if hat else [.9,1.]):
  for degrees in ([-12.] if hat and species==0 else ([-15.,-8.,0.,8.,15.] if hat else [-8.,0.,8.])):
   for x in range(int(center-36) if hat and species==0 else (int(center-58) if hat else int(center+16)),int(center-15) if hat and species==0 else (int(center+59) if hat else int(center+39)),3):
    var surface=outline[clampi(x,0,219)]
    if surface>105: continue
    for dy in ([-4,0,4,6] if hat else [12,17,22]):
     var t=Transform2D(deg_to_rad(degrees),Vector2.ONE*scale_,0,Vector2(x,surface+dy-3 if hat else surface+dy))
     if hat:
      var low=-INF
      var lowest=Vector2.ZERO
      for p in points:
       var q=t*p
       if q.y>low: low=q.y; lowest=q
      t.origin.y+=outline[clampi(roundi(lowest.x),0,219)]+dy-lowest.y
     if hat and (t.origin.y>head_surface(center)+24 or t.origin.y<head_surface(center)-6): continue
     var m=metrics(points,t,hat)
     var target=center-16 if species in [0,4,5,8,12] else center
     var cost=absf(x-target)*.25+absf(degrees-( -12 if species in [0,4,5,8,12] else 0))*.1+(1-scale_)*5
     if hat:
      cost+=maxf(0,m.x-(.30 if species==0 else .04))*10000+maxf(0,m.y-5)*100+absf(m.y-2)
      cost+=maxf(0,m.z-.35)*100+maxf(0,.025-m.z)*1000
     else:
      cost+=m.x*1000+m.y*1000+maxf(0,.92-m.z)*1000+absf(x-center-26)*.2
     if cost<score:
      score=cost
      best=[(x-10)/200.,t.origin.y/200.,degrees,scale_]
 return best
# Same viewport/filter/MSAA reference: intact original texture above all pet layers.
# This avoids treating antialiased edges from different viewport settings as occlusion.
func hat_visibility(pin, worn_image: Image) -> float:
 var reference=P.new()
 reference.kind=pin.kind
 reference.worn=true
 reference.rabbit_headphones=pin.rabbit_headphones
 reference.transform=pin.transform
 reference.z_index=100
 pin.get_parent().add_child(reference)
 pin.hide()
 await process_frame
 await RenderingServer.frame_post_draw
 var full=pin.get_viewport().get_texture().get_image()
 var rect=pin.asset_rect()
 var texture_image=pin.texture_for(pin.kind).get_image()
 var inverse=pin.get_global_transform().affine_inverse()
 var bounds=Rect2i(pin.get_global_transform()*rect).grow(2).intersection(Rect2i(Vector2i.ZERO,full.get_size()))
 var total=0
 var visible=0
 for y in range(bounds.position.y,bounds.end.y):
  for x in range(bounds.position.x,bounds.end.x):
   var uv=(inverse*Vector2(x+.5,y+.5)-rect.position)/rect.size
   var q=Vector2i(uv*Vector2(texture_image.get_size()))
   if not Rect2i(Vector2i.ZERO,texture_image.get_size()).has_point(q) or texture_image.get_pixelv(q).a<.9: continue
   total+=1
   var a=full.get_pixel(x,y)
   var b=worn_image.get_pixel(x,y)
   if maxf(absf(a.r-b.r),maxf(absf(a.g-b.g),absf(a.b-b.b)))<.005: visible+=1
 reference.queue_free()
 pin.show()
 return float(visible)/maxi(1,total)
func run():
 var app=preload("res://tests/visual_app.gd").new()
 root.add_child(app)
 app.combo_effects=false
 app.bridge.connected=true; app.bridge.key_delta=1
 app.widget=preload("res://scripts/widget.gd").new()
 app.widget.app=app
 app.add_child(app.widget)
 app.scale_factor=1.2
 app.widget.place()
 fitting="--fit" in OS.get_cmdline_user_args()
 var before="--before" in OS.get_cmdline_user_args()
 var sheet=Image.create(14*240,32*240,false,Image.FORMAT_RGBA8)
 sheet.fill(Color("fff7ec"))
 var previous=JSON.parse_string(FileAccess.get_file_as_string("res://builds/accessory-fit-data.json")) if FileAccess.file_exists("res://builds/accessory-fit-data.json") else {}
 var rabbit_sheet=Image.create(2880,640,false,Image.FORMAT_RGBA8)
 rabbit_sheet.fill(Color("fff7ec"))
 var hat_ids=P.GENERATED.filter(func(k): return P.is_hat(k))
 var results=[]
 for id in range(16):
  prepare(id)
  app.species=id
  app.widget.load_friend()
  fit_data[C.IDS[id]]={}
  for col in range(P.GENERATED.size()):
   var kind=P.GENERATED[col]
   var pin=app.widget.pin
   app.collection.equipped[str(id)]={"pin":kind}
   app.widget.apply_cosmetics()
   if fitting: fit_data[C.IDS[id]][kind]=solve(pin) if (id==0 and P.is_hat(kind)) and "--rabbit" in OS.get_cmdline_user_args() or (not "--rabbit" in OS.get_cmdline_user_args() and (not "--fox" in OS.get_cmdline_user_args() or id==5)) else previous[C.IDS[id]][kind]
   print("FITTING ",C.IDS[id]," ",kind)
   for pose in range(2):
    app.widget.typing_rig.reset()
    app.widget.advance(.001,1 if pose else 0)
    app.widget.advance(.075 if pose else 0,0)
    if fitting:
     var f=fit_data[C.IDS[id]][kind]
     pin.position=app.widget.typing_rig.body_point(Vector2(f[0],f[1])*200+Vector2(10,0))
     pin.rotation=app.widget.typing_rig.body_angle+deg_to_rad(f[2])
     pin.scale=app.widget.typing_rig.face_transform().get_scale()*f[3]
    if not before:
     var t=app.widget.typing_rig.face_transform().affine_inverse()*pin.transform
     var m=metrics(samples(pin),t,P.is_hat(kind))
     if not P.is_hat(kind) and id in [2,4,5,6,8,10,11,12,14]:
      # Head contact excludes the ear above the crown arc; basal ear coverage is separately tested in pin_all.
      var cx=(C.EYES[id].x+C.EYES[id].z)*100+10
      var ey=(eyes[0].get_center().y+eyes[1].get_center().y)*.5
      var edge=cx
      for xx in range(roundi(cx),210):
       if not opaque(Vector2(xx,ey)): break
       edge=xx
      var radius=edge-cx
      var covered=0
      var points=samples(pin)
      for p in points:
       var q=t*p
       var dx=clampf((q.x-cx)/radius,-.99,.99)
       var rim=C.HEAD_CROWNS[id].y*200+radius*(1-sqrt(1-dx*dx))
       if opaque(q) and q.y>=rim: covered+=1
      m.z=float(covered)/maxi(1,points.size())
     if id==0 and P.is_hat(kind) and kind!="headphones":
      var check_=preload("res://tests/rabbit_hat_geometry.gd").metrics(pin,t)
      var blocked=0
      for point in samples(pin):
       for region in eyes+cheeks+[Rect2(77,99,18,14),Rect2(125,99,18,14)]:
        if region.has_point(t*point): blocked+=1
      print("RABBIT_CURVE ",kind," ",check_," face_overlap=",blocked)
      if check_.support<.9 or check_.inset<.12 or check_.inset>.18 or check_.angle_error>6 or blocked>0 or pin.z_index!=3 or pin.material!=null:
       failure=true
       print("RABBIT_CURVE_FAIL ",kind)

     if P.is_hat(kind) and id!=0 and m.y>6.1 or not P.is_hat(kind) and (m.y>0 or (m.z<.2 or m.z>.35)):
      failure=true
      print("FIT_FAIL ",C.IDS[id]," ",kind," ",m)
     if not Rect2(Vector2.ZERO,Vector2(app.widget.size)).encloses(pin.get_global_transform()*pin.asset_rect()):
      failure=true
      print("FIT_CLIP ",C.IDS[id]," ",kind)
     results.append({"species":C.IDS[id],"kind":kind,"pose":pose,"ear_ratio":m.x,"contact":m.y,"on_head":m.z})
    await process_frame
    await RenderingServer.frame_post_draw
    var worn_image=app.widget.get_texture().get_image()
    if id==0 and P.is_hat(kind) and not before:
     var visible_ratio=await hat_visibility(pin,worn_image)
     print("RABBIT_VISIBLE ",kind," pose=",pose," ratio=",visible_ratio)
     results[-1]["visible_hat_ratio"]=visible_ratio
     if visible_ratio<(0.999 if kind!="headphones" else .8):
      failure=true
      print("HAT_VISIBILITY_FAIL ",kind," ",visible_ratio)
    if P.is_hat(kind) and not before:
     pin.hide()
     await process_frame
     await RenderingServer.frame_post_draw
     var bare=app.widget.get_texture().get_image()
     pin.show()
     var overlap=0
     var total=0
     for yy in range(12,140,2):
      for xx in range(25,195,2):
       if ear_mask[yy*220+xx]==0 or (id==0 and yy>=(62 if kind=="headphones" else 40)): continue
       var p=app.widget.root.transform*app.widget.typing_rig.body_point(Vector2(xx,yy))
       var q=Vector2i(p)
       if not Rect2i(Vector2i.ZERO,bare.get_size()).has_point(q): continue
       var a=bare.get_pixelv(q)
       if a.a<.99: continue
       total+=1
       var b=worn_image.get_pixelv(q)
       if maxf(abs(a.r-b.r),maxf(abs(a.g-b.g),abs(a.b-b.b)))>.02: overlap+=1
     var ratio=float(overlap)/maxi(1,total)
     # Rabbit front hats may cover the ear root; the dedicated three-pose
     # rabbit_hat_right test verifies visible right tips instead of a rear-hat mask.
     if ratio>.05 and not (id==0 and kind!="headphones"):
      failure=true
      print("EAR_RENDER_FAIL ",C.IDS[id]," ",kind," ",ratio)
     results[-1]["visible_ear_overlap"]=ratio
    if id==0 and P.is_hat(kind):
     app.scale_factor=1.6
     app.widget.place()
     await process_frame
     await RenderingServer.frame_post_draw
     var large=app.widget.get_texture().get_image().get_region(Rect2i(128,0,320,320))
     rabbit_sheet.blend_rect(large,Rect2i(0,0,320,320),Vector2i(hat_ids.find(kind)*320,pose*320))
     app.scale_factor=1.2
     app.widget.place()
    var cell=worn_image.get_region(Rect2i(96,0,240,240))
    sheet.blend_rect(cell,Rect2i(0,0,240,240),Vector2i(col*240,(id*2+pose)*240))
 var name="accessory-before" if before else "accessory-fit"
 sheet.save_jpg("res://builds/"+name+".jpg",.96)
 rabbit_sheet.save_jpg("res://builds/accessory-rabbit.jpg",.97)
 for id in range(16):
  sheet.get_region(Rect2i(0,id*480,3360,480)).save_jpg("res://builds/"+name+"-%02d.jpg"%id,.96)
  var close=Image.create(720,480,false,Image.FORMAT_RGBA8)
  for column in range(3):
   close.blit_rect(sheet,Rect2i([2,4,13][column]*240,id*480,240,480),Vector2i(column*240,0))
  close.save_png("res://builds/"+name+"-close-%02d.png"%id)
 if fitting: FileAccess.open("res://builds/accessory-fit-data.json",FileAccess.WRITE).store_string(JSON.stringify(fit_data))
 FileAccess.open("res://builds/"+name+"-report.json",FileAccess.WRITE).store_string(JSON.stringify(results," "))
 print("ACCESSORY_FIT_", "FAIL" if failure else "PASS",": 16 species x 14 accessories x 2 poses")
 app.free()
 quit(1 if failure else 0)
