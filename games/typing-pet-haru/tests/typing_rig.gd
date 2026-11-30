extends SceneTree
const C=preload("res://scripts/catalog.gd")
var failed=false
func check(value: bool,message: String):
 if not value:
  failed=true
  push_error("TYPING_RIG_FAIL: "+message)
func _initialize(): run.call_deferred()
func run():
 var app=preload("res://tests/visual_app.gd").new()
 root.add_child(app)
 app.combo_effects=false
 app.bridge.connected=true
 app.bridge.key_delta=1
 app.widget=preload("res://scripts/widget.gd").new()
 app.widget.app=app
 app.add_child(app.widget)
 app.widget.place()
 var sheets=[Image.create(1600,2560,false,Image.FORMAT_RGBA8),Image.create(1600,2560,false,Image.FORMAT_RGBA8)]
 for sheet in sheets: sheet.fill(Color("fff7ec"))
 for species in range(16):
  app.species=species
  app.widget.load_friend()
  app.scale_factor=1.6
  app.widget.place()
  var rig=app.widget.typing_rig
  check(rig.available,C.IDS[species]+" rig assets")
  check(rig.get_child_count()==2,"exactly two hand nodes")
  check(app.widget.sprite.texture==rig.base_texture,"idle-only restored base")
  await verify_ears(app.widget,species)
  var keyboard_reference: Image
  for pose in range(5):
   rig.reset()
   app.report.tier=0
   rig.next_hand=0 if pose<3 else 1
   if pose>0:
    app.widget.advance(.001,1)
    app.widget.advance(.075 if pose%2==1 else .165,0)
    var hand=0 if pose<3 else 1
    if pose%2==1:
     check(rig.offsets[hand].y<0 and rig.offsets[hand].y>=-8.01,"face-limited lift <=8px")
     check(abs(rig.offsets[hand].x)>=3,"outward 3px+ reach")
    else: check(rig.scale_factors[hand].y<1.1,"impact squash")
   else: app.widget.advance(0,0)
   for i in range(2):
    var radius=rig.radii[i]*rig.scale_factors[i]
    var paw_box=Rect2(rig.paws[i].position-radius,radius*2)
    check(paw_box.end.y>=rig.keyboard_y*200-2.01,"paw stays within 2px of keyboard")
    var eye=rig.face_transform()*rig.eye_bounds[i]
    var cheek=rig.face_transform()*rig.cheek_bounds[i]
    check(not paw_box.intersects(eye),"hand never intersects eyes")
    check(paw_box.intersection(cheek).get_area()<=cheek.get_area()*.5,"at least half blush visible")
   await process_frame
   await RenderingServer.frame_post_draw
   var im=app.widget.get_texture().get_image()
   check(im.get_pixel(288,192).a>.9,"body rendered")
   var keyboard=im.get_region(Rect2i(184,301,208,4))
   if pose==0: keyboard_reference=keyboard
   else: check(keyboard.get_data()==keyboard_reference.get_data(),"keyboard stays fixed")
   # Native window edges must contain no sprite alpha; HUD is a separate window.
   for x in range(im.get_width()):
    check(im.get_pixel(x,0).a<.01,"top clipping "+C.IDS[species])
   for y in range(im.get_height()):
    check(im.get_pixel(0,y).a<.01 and im.get_pixel(im.get_width()-1,y).a<.01,"side clipping")
   var cell=Image.create(320,320,false,Image.FORMAT_RGBA8)
   cell.fill(Color("fff7ec") if pose<3 else Color("29272e"))
   cell.blend_rect(im,Rect2i(128,0,320,320),Vector2i.ZERO)
   sheets[species/8].blit_rect(cell,Rect2i(0,0,320,320),Vector2i(pose*320,(species%8)*320))
  app.combo_effects=true
  app.report.tier=4
  app.widget.combo_fx.reset(0)
  app.widget.advance(.001,1)
  app.widget.advance(.1,0)
  await process_frame
  await RenderingServer.frame_post_draw
  var rising_keyboard=app.widget.get_texture().get_image().get_region(Rect2i(184,301,208,4))
  check(rising_keyboard.get_data()==keyboard_reference.get_data(),"keyboard fixed during combo bounce")
  app.combo_effects=false
  app.widget.advance(.251,0)
  check(rig.offsets[0].length()<.01 and rig.offsets[1].length()<.01,"rest within .25s")
  check(rig.ears.length()<.001 and abs(rig.body_angle)<.001,"spring settled")
  app.widget.advance(.01,1)
  var before=rig.paws[0].position
  app.paused=true
  app.widget.advance(.1,1)
  check(rig.paws[0].position==before,"pause freezes motion")
  app.paused=false
  for tick in range(30): app.widget.advance(.016,1)
  check(rig.queue.size()<=4,"bounded rapid-input queue")
  app.widget.advance(.251,0)
  check(rig.offsets[0].length()<.01 and rig.offsets[1].length()<.01,"rapid input settles")
  app.widget.pin.kind="crown"
  app.report.tier=4
  rig.reset()
  app.widget.advance(.001,1)
  app.widget.advance(.075,0)
  var pin_anchor=C.accessory_anchor(species,"crown")*200+Vector2(10,0)
  check(app.widget.pin.position.distance_to(rig.body_point(pin_anchor))<.01,"hat follows body")
  for zoom in [.7,1.,1.5]:
   app.scale_factor=zoom
   app.widget.place()
   var hat_bounds=app.widget.pin.get_global_transform()*app.widget.pin.asset_rect()
   check(Rect2(Vector2.ZERO,Vector2(app.widget.size)).encloses(hat_bounds),"hat inside native window")
   var transformed=app.widget.root.transform*Rect2(0,0,220,200)
   check(Rect2(Vector2.ZERO,Vector2(app.widget.size)).encloses(transformed),"rig canvas inside window")
  app.widget.pin.kind=""
  app.scale_factor=1
  app.widget.place()
 for group in range(2):
  for row in range(8):
   var enlarged=Image.create(640,320,false,Image.FORMAT_RGBA8)
   enlarged.blit_rect(sheets[group],Rect2i(320,row*320,320,320),Vector2i.ZERO)
   enlarged.blit_rect(sheets[group],Rect2i(960,row*320,320,320),Vector2i(320,0))
   enlarged.resize(1280,640,Image.INTERPOLATE_NEAREST)
   enlarged.save_png("res://builds/rig-raised-2x-%02d.png"%(group*8+row))
   # Unscaled row crops for close inspection of the actual 1.6x render.
   sheets[group].get_region(Rect2i(0,row*320,1600,320)).save_png("res://builds/rig-detail-%02d.png"%(group*8+row))
 check(sheets[0].save_jpg("res://builds/typing-rig-a.jpg",.96)==OK,"sheet A")
 check(sheets[1].save_jpg("res://builds/typing-rig-b.jpg",.96)==OK,"sheet B")
 var rig=app.widget.typing_rig
 var start=Time.get_ticks_usec()
 for i in range(3000): rig.advance(.016,1,4,false)
 print("RIG_CPU_US_PER_STEP: ",(Time.get_ticks_usec()-start)/3000.0)
 app.widget.typing_rig.available=false
 app.widget.sprite.material.set_shader_parameter("puppet",false)
 app.widget.age=1
 app.widget.advance(.01,1)
 check(app.widget.sprite.texture in app.widget.frames,"fallback uses original cels")
 app.free()
 if not failed: print("TYPING_RIG_PASS: 16 species, 2 hands, face-safe lift <=8px, impact squash, idle <=0.25s, pause, burst queue, 3 zoom bounds, fallback, 80 rendered 320px cells at 1.6x")
 quit(1 if failed else 0)

func verify_ears(widget,species: int):
 var viewport=SubViewport.new()
 viewport.size=Vector2i(1024,1024)
 viewport.transparent_bg=true
 viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
 root.add_child(viewport)
 var sprite=Sprite2D.new()
 sprite.centered=false
 sprite.texture=widget.typing_rig.base_texture
 sprite.material=widget.sprite.material.duplicate()
 sprite.material.set_shader_parameter("rig_body",Vector2.ZERO)
 sprite.material.set_shader_parameter("rig_combo",Vector2.ZERO)
 sprite.material.set_shader_parameter("rig_ears",Vector2.ZERO)
 sprite.material.set_shader_parameter("tail_angle",0.0)
 viewport.add_child(sprite)
 await process_frame
 await RenderingServer.frame_post_draw
 var original=viewport.get_texture().get_image()
 var lines=C.RIG_EAR_LINES[species]
 if not species in [3,7,15]:
  for sample in range(4):
   var side=sample%2
   var angle=.17 if sample<2 else -.17
   sprite.material.set_shader_parameter("rig_ears",Vector2(angle if side==0 else 0, angle if side==1 else 0))
   await process_frame
   await RenderingServer.frame_post_draw
   var moved=viewport.get_texture().get_image()
   var x0=ceili(maxf(lines[0][0],lines[0][2])*1024)+3
   var x1=floori(minf(lines[1][0],lines[1][2])*1024)-3
   var changed=0
   for y in range(50,660):
    for x in range(x0,x1):
     if original.get_pixel(x,y)!=moved.get_pixel(x,y): changed+=1
   check(original.get_region(Rect2i(0,762,1024,262)).get_data()==moved.get_region(Rect2i(0,762,1024,262)).get_data(),"ear domain excludes full keyboard "+C.IDS[species])
   check(changed==0,"ear-only crown identical "+C.IDS[species]+" side="+str(side)+" changed="+str(changed))
   var e=lines[side]
   var tangent=(Vector2(e[2],e[3])-Vector2(e[0],e[1])).normalized()
   var width=Vector2(e[0],e[1]).distance_to(Vector2(e[2],e[3]))
   var t=(Vector2(e[4],e[5])-Vector2(e[0],e[1])).dot(tangent)/width
   var weight=smoothstep(0,.15,t)*(1-smoothstep(.85,1,t))
   check(.17*.13*200*weight>=3,"ear tip travel >=3px "+C.IDS[species]+" side="+str(side))
 viewport.queue_free()
