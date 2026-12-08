extends "res://tests/accessory_fit.gd"
const G=preload("res://tests/rabbit_hat_geometry.gd")
var pink_bounds=Rect2()
var brows=[Rect2(77,89,19,12),Rect2(125,89,20,12)]
func setup_geometry():
 prepare(0)
 var first=true
 for y in range(100,350):
  for x in range(500,710):
   var c=source.get_pixel(x,y)
   if c.a>.9 and c.r-c.g>.08 and c.b-c.g>.015:
    var p=Vector2(x,y)*200/1024+Vector2(10,0)
    if first: pink_bounds=Rect2(p,Vector2.ONE*.2);first=false
    else: pink_bounds= pink_bounds.expand(p)
 # Ear flutter reaches ~3 native pixels; pins must stay outside this swept body.
 pink_bounds=pink_bounds.grow(3)
func pin_metrics(pin,t: Transform2D) -> Dictionary:
 var points=samples(pin)
 var inside=0
 var blocked=0
 var contacts=0
 var lower_inside=0
 var c=G.head_circle()
 for p in points:
  var q=t*p
  if opaque(q):
   inside+=1
   if p.y>=0: lower_inside+=1
   var outward=(q-Vector2(c.x,c.y)).normalized()
   if not opaque(q+outward*1.5): contacts+=1
  for region in eyes+cheeks+hands+brows+[pink_bounds]:
   if region.has_point(q): blocked+=1
 var angle=rad_to_deg(atan2(t.origin.x-c.x,c.y-t.origin.y))
 var top=c.y-c.z
 return {"inside":float(inside)/maxi(1,points.size()),"outside":1-float(inside)/maxi(1,points.size()),"contact_pixels":contacts,"lower_contact":float(lower_inside)/maxi(1,inside),"center_outside":not opaque(t.origin),"blocked":blocked,"angle":angle,"upper_quarter":t.origin.y>=top and t.origin.y<=top+c.z*.5,"rotation":rad_to_deg(t.get_rotation())}
func fit_pin(pin) -> Array:
 var best=[]
 var cost=INF
 for x in range(150,161):
  for y in range(66,79):
   for degrees in [25,30,35,40]:
    var t=Transform2D(deg_to_rad(degrees),Vector2.ONE,0,Vector2(x,y))
    var m=pin_metrics(pin,t)
    if m.inside<.22 or m.inside>.33 or m.contact_pixels==0 or m.lower_contact<.9 or not m.center_outside or m.blocked>0 or m.angle<40 or m.angle>50: continue
    var score=absf(m.inside-.275)*10+absf(y-73)*.2+absf(x-155)*.2+absf(degrees-35)*.02
    if score<cost:
     cost=score
     best=[(x-10)/200.,y/200.,degrees,1]
 return best
func run():
 setup_geometry()
 var kinds=P.GENERATED.filter(func(k):return not P.is_hat(k))
 if "--fit" in OS.get_cmdline_user_args():
  fitting=true
  var fits={}
  for kind in kinds:
   var pin=P.new()
   pin.kind=kind
   var f=fit_pin(pin)
   print("PIN_FIT ",kind," ",f)
   if f.is_empty(): failure=true
   fits[kind]=f
   pin.free()
  FileAccess.open("res://builds/rabbit-pin-fits.json",FileAccess.WRITE).store_string(JSON.stringify(fits))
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
 app.species=0
 app.scale_factor=1.3
 app.widget.load_friend()
 app.widget.place()
 var sheet=Image.create(80+5*260,900,false,Image.FORMAT_RGBA8)
 sheet.fill(Color("fff7ec"))
 var report=[]
 for row in range(3):
  var lv=SubViewport.new()
  lv.size=Vector2i(80,80)
  lv.transparent_bg=true
  lv.render_target_update_mode=SubViewport.UPDATE_ALWAYS
  root.add_child(lv)
  var label_=Label.new()
  label_.text=["기본","왼손","오른손"][row]
  label_.position=Vector2(4,20)
  label_.add_theme_font_override("font",preload("res://scripts/cozy_ui.gd").heading_font())
  label_.add_theme_font_size_override("font_size",23)
  label_.add_theme_color_override("font_color",Color("5b4636"))
  lv.add_child(label_)
  await process_frame
  await RenderingServer.frame_post_draw
  sheet.blend_rect(lv.get_texture().get_image(),Rect2i(0,0,80,80),Vector2i(0,row*300+100))
  lv.queue_free()
  for col in range(kinds.size()):
   var kind=kinds[col]
   app.collection.equipped["0"]={"pin":kind}
   app.widget.apply_cosmetics()
   var rig=app.widget.typing_rig
   rig.reset()
   rig.next_hand=0 if row==1 else 1
   if row>0:
    app.widget.advance(.001,1)
    app.widget.advance(.075,0)
   else: app.widget.advance(0,0)
   var pin=app.widget.pin
   var t=rig.face_transform().affine_inverse()*pin.transform
   var m=pin_metrics(pin,t)
   m["kind"]=kind
   m["pose"]=row
   m["clipped"]=not Rect2(Vector2.ZERO,Vector2(app.widget.size)).encloses(pin.get_global_transform()*pin.asset_rect())
   if m.clipped: failure=true
   if m.inside<.2 or m.inside>.35 or m.contact_pixels==0 or m.lower_contact<.9 or not m.center_outside or m.blocked>0 or m.rotation<24.9 or m.rotation>40.1 or m.angle<39.9 or m.angle>50.1 or pin.z_index!=3: failure=true
   await process_frame
   await RenderingServer.frame_post_draw
   var worn=app.widget.get_texture().get_image()
   pin.hide()
   await process_frame
   await RenderingServer.frame_post_draw
   var bare=app.widget.get_texture().get_image()
   pin.show()
   var ear_overlap=0
   for y in range(bare.get_height()):
    for x in range(bare.get_width()):
     var local=app.widget.root.transform.affine_inverse()*Vector2(x,y)
     if local.y>70 or local.x<105 or local.x>150: continue
     var a=bare.get_pixel(x,y)
     if a.a<.9 or a.r-a.g<=.08 or a.b-a.g<=.015: continue
     var b=worn.get_pixel(x,y)
     if maxf(absf(a.r-b.r),maxf(absf(a.g-b.g),absf(a.b-b.b)))>.025: ear_overlap+=1
   m["rendered_pink_overlap"]=ear_overlap
   if ear_overlap>0: failure=true
   report.append(m)
   print("PIN_CASE ",m)
   sheet.blend_rect(worn,Rect2i(104,0,260,260),Vector2i(80+col*260,row*300+20))
 sheet.save_jpg("res://builds/rabbit-pin-right.jpg",.97)
 FileAccess.open("res://builds/rabbit-pin-right.json",FileAccess.WRITE).store_string(JSON.stringify(report," "))
 print("RABBIT_PIN_RIGHT_","FAIL" if failure else "PASS",": 5 pins x 3 poses; perched outside, inside 20-35%, lower-edge contact, 25-40deg, swept pink ear/brows/eyes/hands clear")
 app.free()
 quit(1 if failure else 0)
