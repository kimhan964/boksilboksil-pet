extends "res://tests/accessory_fit.gd"
# Visible opaque pixel centroid, in native 200px pet coordinates.
func head_width() -> float:
 var e=C.EYES[species]
 var cy=roundi((e.y+e.w)*512)
 var cx=roundi((e.x+e.z)*512)
 var left=cx
 var right=cx
 while left>0 and source.get_pixel(left,cy).a>.5: left-=1
 while right<1023 and source.get_pixel(right,cy).a>.5: right+=1
 # A tail connected on one side cannot enlarge the symmetric face diameter.
 return 2.0*min(cx-left,right-cx)*200/1024
func centroid(worn_image: Image,bare: Image,pin) -> Vector3:
 var box: Rect2i=Rect2i(pin.get_global_transform()*pin.asset_rect()).grow(2)
 box=box.intersection(Rect2i(Vector2i.ZERO,worn_image.get_size()))
 var sum=0.0
 var count=0
 var cup_left=0.0
 var cup_right=0.0
 var nl=0
 var nr=0
 var inverse=pin.get_global_transform().affine_inverse()
 var tex=pin.texture_for(pin.kind).get_image()
 for y in range(box.position.y,box.end.y):
  for x in range(box.position.x,box.end.x):
   var a=worn_image.get_pixel(x,y)
   var b=bare.get_pixel(x,y)
   if a.a<.9 or maxf(absf(a.r-b.r),maxf(absf(a.g-b.g),absf(a.b-b.b)))<.025: continue
   var local=inverse*Vector2(x+.5,y+.5)
   var uv=(local-pin.asset_rect().position)/pin.asset_rect().size
   var q=Vector2i(uv*Vector2(tex.get_size()))
   if not Rect2i(Vector2i.ZERO,tex.get_size()).has_point(q) or tex.get_pixelv(q).a<.9: continue
   sum+=x+.5
   count+=1
   if uv.y>.52:
    if uv.x<.5: cup_left+=x+.5;nl+=1
    else: cup_right+=x+.5;nr+=1
 return Vector3(sum/maxi(1,count),(cup_left/maxi(1,nl)+cup_right/maxi(1,nr))*.5,count)
func run():
 var app=preload("res://tests/visual_app.gd").new()
 root.add_child(app)
 app.combo_effects=false
 app.bridge.connected=true
 app.widget=preload("res://scripts/widget.gd").new()
 app.widget.app=app
 app.add_child(app.widget)
 app.scale_factor=1.2
 app.widget.place()
 var calibrate="--calibrate" in OS.get_cmdline_user_args()
 var fitted=C.ACCESSORY_FITS.duplicate(true)
 var report=[]
 var sheet=Image.create(720,15*240,false,Image.FORMAT_RGBA8)
 sheet.fill(Color("fff7ec"))
 for id in range(1,16):
  prepare(id)
  app.species=id
  app.widget.load_friend()
  var center=(C.EYES[id].x+C.EYES[id].z)*100+10
  var width=head_width()
  var maximum=0.0
  for kind in P.GENERATED:
   if not P.is_hat(kind): continue
   app.collection.equipped[str(id)]={"pin":kind}
   app.widget.apply_cosmetics()
   app.widget.typing_rig.reset()
   app.widget.advance(0,0)
   var pin=app.widget.pin
   var f=C.accessory_fit(id,kind)
   var t=Transform2D(0,Vector2.ONE*f.w,0,Vector2(center,f.y*200))
   if calibrate:
    var points=samples(pin)
    var mean=Vector2.ZERO
    for point in points: mean+=point
    mean/=points.size()
    t.origin.x-=mean.x*f.w
    var low=-INF
    var lowest=Vector2.ZERO
    for point in points:
     var q=t*point
     if q.y>low: low=q.y;lowest=q
    t.origin.y+=outline[clampi(roundi(lowest.x),0,219)]+1-lowest.y
   else:
    t=Transform2D(f.z,Vector2.ONE*f.w,0,Vector2(f.x*200+10,f.y*200))
   for attempt in range(4 if calibrate else 1):
    pin.transform=t
    pin.hide()
    await process_frame
    await RenderingServer.frame_post_draw
    var bare=app.widget.get_texture().get_image()
    pin.show()
    await process_frame
    await RenderingServer.frame_post_draw
    var worn=app.widget.get_texture().get_image()
    var measured=centroid(worn,bare,pin)
    var head=(app.widget.root.transform*Vector2(center,0)).x
    var error=(measured.x-head)/1.2
    var cup_error=(measured.y-head)/1.2 if kind=="headphones" else 0.0
    if calibrate and attempt<3:
     t.origin.x-=error
     continue
    maximum=maxf(maximum,absf(error))
    report.append({"species":C.IDS[id],"hat":kind,"error_px":error,"cup_error_px":cup_error,"head_width_px":width})
    if absf(error)>width*.03 or absf(cup_error)>width*.03 or absf(t.get_rotation())>.001:
     failure=true
     print("CENTER_FAIL ",C.IDS[id]," ",kind," error=",error," cups=",cup_error," limit=",width*.03)
    fitted[C.IDS[id]][kind]=[(t.origin.x-10)/200,t.origin.y/200,0,f.w]
    var column=["wizard","crown","headphones"].find(kind)
    if column>=0:
     var cell=worn.get_region(Rect2i(96,0,240,240))
     var dotted=roundi(head-96)
     for yy in range(0,240,6):
      for dy in range(3):
       if dotted>=0 and dotted<240: cell.set_pixel(dotted,yy+dy,Color("d57388"))
     sheet.blend_rect(cell,Rect2i(0,0,240,240),Vector2i(column*240,(id-1)*240))
   print("CENTER_CASE ",C.IDS[id]," ",kind)
  print("CENTER_MAX ",C.IDS[id]," ",maximum," px")
 if calibrate: FileAccess.open("res://builds/accessory-centered-fits.json",FileAccess.WRITE).store_string(JSON.stringify(fitted))
 FileAccess.open("res://builds/accessory-center-report.json",FileAccess.WRITE).store_string(JSON.stringify(report," "))
 sheet.save_jpg("res://builds/accessory-center.jpg",.97)
 print("ACCESSORY_CENTER_","FAIL" if failure else "PASS",": 15 species x 9 hats, centroid/cup symmetry <=3% head width")
 app.free()
 quit(1 if failure else 0)
