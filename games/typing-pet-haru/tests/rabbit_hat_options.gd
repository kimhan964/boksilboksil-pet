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
 var kinds=P.GENERATED.filter(func(k):return P.is_hat(k) and k!="headphones")
 var sheet=Image.create(80+8*260,3*300,false,Image.FORMAT_RGBA8)
 sheet.fill(Color("fff7ec"))
 var report=[]
 for row in range(3):
  var name_=["A","B","C"][row]
  # Render a real font label in the margin.
  var label_=Label.new()
  label_.text=name_
  label_.add_theme_font_override("font",preload("res://scripts/cozy_ui.gd").heading_font())
  label_.add_theme_font_size_override("font_size",36)
  label_.add_theme_color_override("font_color",Color("5b4636"))
  var label_view=SubViewport.new()
  label_view.size=Vector2i(80,80)
  label_view.transparent_bg=true
  label_view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
  root.add_child(label_view)
  label_view.add_child(label_)
  label_.position=Vector2(20,15)
  await process_frame
  await RenderingServer.frame_post_draw
  sheet.blend_rect(label_view.get_texture().get_image(),Rect2i(0,0,80,80),Vector2i(0,row*300+100))
  label_view.queue_free()
  for col in range(kinds.size()):
   var kind=kinds[col]
   app.collection.equipped["0"]={"pin":kind}
   app.widget.apply_cosmetics()
   app.widget.typing_rig.reset()
   app.widget.advance(0,0)
   var pin=app.widget.pin
   var f=C.RABBIT_HAT_OPTIONS[name_][kind]
   var t=Transform2D(deg_to_rad(f[2]),Vector2.ONE*f[3],0,Vector2(f[0]*200+10,f[1]*200))
   pin.transform=t
   var check_=G.metrics(pin,t)
   var blocked=0
   for point in samples(pin):
    for region in eyes+cheeks+[Rect2(77,99,18,14),Rect2(125,99,18,14)]:
     if region.has_point(t*point): blocked+=1
   await process_frame
   await RenderingServer.frame_post_draw
   var worn=app.widget.get_texture().get_image()
   pin.hide()
   await process_frame
   await RenderingServer.frame_post_draw
   var bare=app.widget.get_texture().get_image()
   pin.show()
   var ear_visible=[]
   for area in [Rect2i(74,22,30,20),Rect2i(110,16,28,24)]:
    var total=0
    var seen=0
    for yy in range(area.position.y,area.end.y):
     for xx in range(area.position.x,area.end.x):
      if not opaque(Vector2(xx,yy)): continue
      var q=Vector2i(app.widget.root.transform*Vector2(xx,yy))
      var a=bare.get_pixelv(q)
      if a.a<.99: continue
      total+=1
      var b=worn.get_pixelv(q)
      if maxf(absf(a.r-b.r),maxf(absf(a.g-b.g),absf(a.b-b.b)))<.02: seen+=1
    ear_visible.append(float(seen)/maxi(1,total))
   check_["ear_tips_visible"]=ear_visible
   if ear_visible.min()<.2:
    failure=true
    print("EAR_TIP_FAIL ",name_," ",kind," ",ear_visible)
   var ratio=await hat_visibility(pin,worn)
   check_["visible"]=ratio
   check_["face_overlap"]=blocked
   check_["candidate"]=name_
   check_["hat"]=kind
   report.append(check_)
   if check_.support<.9 or check_.inset<.12 or check_.inset>.18 or check_.angle_error>6 or blocked>0 or ratio<.999:
    failure=true
    print("OPTION_FAIL ",check_)
   var cell=worn.get_region(Rect2i(104,0,260,260))
   sheet.blend_rect(cell,Rect2i(0,0,260,260),Vector2i(80+col*260,row*300+20))
 sheet.save_jpg("res://builds/rabbit-hat-options.jpg",.97)
 FileAccess.open("res://builds/rabbit-hat-options.json",FileAccess.WRITE).store_string(JSON.stringify(report," "))
 print("RABBIT_HAT_OPTIONS_","FAIL" if failure else "PASS",": 3 candidates x 8 hats; support>=90%, inset 12-18%, tangent +/-6deg, face clear, full visibility")
 app.free()
 quit(1 if failure else 0)
