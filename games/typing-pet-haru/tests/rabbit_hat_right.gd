extends "res://tests/accessory_fit.gd"
const G=preload("res://tests/rabbit_hat_geometry.gd")
func run():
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
 prepare(0)
 var kinds=P.GENERATED.filter(func(k):return P.is_hat(k) and k!="headphones")+P.GENERATED.filter(func(k):return not P.is_hat(k))
 var sheet=Image.create(80+kinds.size()*260,900,false,Image.FORMAT_RGBA8)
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
   var check_={"hat":kind,"pose":row}
   var blocked=0
   for point in samples(pin):
    for region in eyes+cheeks+hands:
     if region.has_point(t*point): blocked+=1
   if P.is_hat(kind):
    check_.merge(G.metrics(pin,t))
    if check_.support<.9 or check_.inset<.12 or check_.inset>.18 or check_.angle_error>6: failure=true
    if t.get_rotation()<=0 or t.determinant()<=0 or pin.material!=null or pin.z_index!=3: failure=true
   else:
    var contact=metrics(samples(pin),t,false)
    check_["on_head"]=contact.z
    if contact.z<.2 or contact.z>.35: failure=true
   if t.origin.x<110 or blocked>0: failure=true
   check_["face_hand_overlap"]=blocked
   if not Rect2(Vector2.ZERO,Vector2(app.widget.size)).encloses(pin.get_global_transform()*pin.asset_rect()): failure=true
   await process_frame
   await RenderingServer.frame_post_draw
   var worn=app.widget.get_texture().get_image()
   pin.hide()
   await process_frame
   await RenderingServer.frame_post_draw
   var bare=app.widget.get_texture().get_image()
   pin.show()
   var total=0
   var seen=0
   for yy in range(16,40):
    for xx in range(110,138):
     if not opaque(Vector2(xx,yy)): continue
     var q=Vector2i(app.widget.root.transform*rig.body_point(Vector2(xx,yy)))
     var a=bare.get_pixelv(q)
     if a.a<.99: continue
     total+=1
     var b=worn.get_pixelv(q)
     if maxf(absf(a.r-b.r),maxf(absf(a.g-b.g),absf(a.b-b.b)))<.02: seen+=1
   check_["right_tip_visible"]=float(seen)/maxi(1,total)
   if check_.right_tip_visible<.2: failure=true
   check_["visible"]=await hat_visibility(pin,worn)
   if check_.visible<.999: failure=true
   report.append(check_)
   print("RIGHT_CASE ",check_)
   sheet.blend_rect(worn,Rect2i(104,0,260,260),Vector2i(80+col*260,row*300+20))
 sheet.save_jpg("res://builds/rabbit-hat-right.jpg",.97)
 FileAccess.open("res://builds/rabbit-hat-right.json",FileAccess.WRITE).store_string(JSON.stringify(report," "))
 print("RABBIT_HAT_RIGHT_","FAIL" if failure else "PASS",": 8 hats + 5 pins x 3 poses; right placement, no mirroring, tangent/brim/inset, face/hands clear, ear tip visible")
 app.free()
 quit(1 if failure else 0)
