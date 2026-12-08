extends SceneTree
const C=preload("res://scripts/catalog.gd")
const P=preload("res://scripts/pin.gd")
var failed=false
var cases=0
var errors={}
func check(ok: bool,why: String):
 if not ok:
  failed=true
  errors[why]=errors.get(why,0)+1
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
 app.scale_factor=1.2
 app.widget.place()
 var sheet=Image.create(1440,1920,false,Image.FORMAT_RGBA8)
 sheet.fill(Color("fff7ec"))
 var accessories=[""]+P.GENERATED
 var lights=["","rose_keys","honey_keys","lavender_keys"]
 for species in range(16):
  app.species=species
  app.widget.load_friend()
  var rig=app.widget.typing_rig
  for accessory in accessories:
   for skin in app.collection.TINTS:
    app.collection.equipped[str(species)]={"pin":accessory,"skin":skin}
    app.widget.apply_cosmetics()
    for light in lights:
     app.collection.light_style=light
     for pose in range(4):
      rig.reset()
      rig.next_hand=1 if pose==3 else 0
      app.widget.advance(.001,1 if pose>0 else 0)
      app.widget.advance(.165 if pose==2 else .075,0)
      var pin=app.widget.pin
      var anchor=C.accessory_anchor(species,accessory)*200+Vector2(10,0)
      check(pin.position.distance_to(rig.body_point(anchor))<.01,"attachment position")
      var fit=C.accessory_fit(species,accessory)
      var expected=rig.face_transform()*Transform2D(fit.z,Vector2.ONE*fit.w,0,anchor)
      check(pin.transform.x.distance_to(expected.x)<.001 and pin.transform.y.distance_to(expected.y)<.001,"attachment tilt/squash/fit")
      if accessory!="":
       var bounds=pin.transform*pin.asset_rect()
       check(Rect2(Vector2.ZERO,Vector2(app.widget.size)).encloses(pin.get_global_transform()*pin.asset_rect()),"clip "+C.IDS[species]+" "+accessory)
       for i in range(2):
        check(not bounds.intersects(rig.face_transform()*rig.eye_bounds[i]),"eye cover "+C.IDS[species]+" "+accessory)
        check(not bounds.intersects(Rect2(rig.paws[i].position-rig.radii[i]*rig.scale_factors[i],rig.radii[i]*rig.scale_factors[i]*2)),"paw cover")
      for paw in rig.paws:
       for uniform in ["shift","balance"]:
        check(paw.material.get_shader_parameter(uniform)==app.widget.sprite.material.get_shader_parameter(uniform),"base/paw "+uniform)
      for tile in range(app.widget.lights.size()):
       var color=Color("fff7ec").lerp(Color("f7c6c7") if light=="" else app.collection.light_color(),app.widget.levels[tile])
       check(app.widget.lights[tile].bg_color.is_equal_approx(color),"key light selection")
      cases+=1
  await verify_palette(app)
  for col in range(3):
   app.collection.equipped[str(species)]={"pin":"wizard" if col==0 else ("ribbon" if col==1 else ""),"skin":"rose" if col==2 else ""}
   app.widget.apply_cosmetics()
   rig.reset()
   rig.next_hand=1 if col==1 else 0
   app.widget.advance(.001,1)
   app.widget.advance(.165 if col==1 else .075,0)
   await process_frame
   await RenderingServer.frame_post_draw
   var im=app.widget.get_texture().get_image()
   var cell=im.get_region(Rect2i(96,0,240,240))
   sheet.blend_rect(cell,Rect2i(0,0,240,240),Vector2i((species%2*3+col)*240,species/2*240))
 sheet.save_jpg("res://builds/typing-rig-deco.jpg",.96)
 # All caches are warm. Measure each rate independently at fixed 60Hz.
 var samples=[]
 for rate in [4,10,20]:
  app.widget.pin.kind=""
  app.species=0
  app.widget.load_friend()
  await process_frame
  app.report.tier=4
  var count_before=app.get_tree().get_node_count()
  var memory_before=OS.get_static_memory_usage()
  var minute_memory=[]
  for tick in range(36000):
   var key=int((tick+1)*rate/60.0)-int(tick*rate/60.0)
   if tick%7200==0:
    app.species=(tick/7200+rate)%16
    app.widget.load_friend()
    app.scale_factor=[.7,1.,1.5][tick/7200%3]
    app.widget.place()
   app.paused=tick%3600>=3540
   var frozen=app.widget.typing_rig.paws[0].position
   app.widget.advance(1./60,key)
   if app.paused: check(app.widget.typing_rig.paws[0].position==frozen,"paused pose frozen")
   var rig=app.widget.typing_rig
   check(rig.queue.size()<=4,"queue bounded")
   check(is_finite(rig.body_angle) and abs(rig.body_angle)<.1 and abs(rig.compression)<.08,"body bounded")
   check(rig.ears.length()<.6,"ears bounded")
   for offset in rig.offsets: check(offset.length()<20,"paws bounded")
   if tick%3600==3599:
    await process_frame
    minute_memory.append(OS.get_static_memory_usage())
  app.paused=false
  app.widget.advance(.3,0)
  check(app.widget.typing_rig.offsets[0].length()<.01 and app.widget.typing_rig.offsets[1].length()<.01,"long run return")
  check(app.get_tree().get_node_count()==count_before,"node count stable")
  check(minute_memory[-1]<=minute_memory[0]+65536,"memory bounded after warmup")
  samples.append({"rate":rate,"seconds":600,"nodes_before":count_before,"nodes_after":app.get_tree().get_node_count(),"memory_before":memory_before,"minute_memory":minute_memory})
 await render_fx(app)
 FileAccess.open("res://builds/typing-rig-endurance.json",FileAccess.WRITE).store_string(JSON.stringify(samples," "))
 for why in errors: push_error("EXTENDED_FAIL: "+why+" count="+str(errors[why]))
 print("TYPING_RIG_EXTENDED_", "FAIL" if failed else "PASS", ": ",cases," cosmetic states; 3 x 600s at 4/10/20 keys/s; geometry, palette, pause, species/zoom changes, bounded queue/nodes/memory")
 app.free()
 quit(1 if failed else 0)
func render_fx(app):
 var sheet=Image.create(1400,840,false,Image.FORMAT_RGBA8)
 sheet.fill(Color("fff7ec"))
 app.scale_factor=1
 app.widget.place()
 app.combo_effects=true
 for row in range(3):
  app.species=[0,11,15][row]
  app.collection.equipped[str(app.species)]={}
  app.widget.load_friend()
  for tier in range(5):
   var fx=app.widget.combo_fx
   fx.reset(tier)
   app.report.tier=tier
   app.report.combo=[0,30,90,180,300][tier]
   app.widget.typing_rig.reset()
   app.widget.advance(.001,1)
   app.widget.advance(.075,0)
   fx.activity=1
   fx.blush=.22 if tier>=2 else 0
   if tier>=1: fx.emit_particle("note",1.2,-1)
   if tier>=2: fx.emit_particle("sweat",.8,1)
   if tier>=3:
    fx.emit_particle("steam",1.2,-1)
    fx.emit_particle("steam",1.2,1)
   if tier==4:
    fx.particles.clear()
    fx.emit_particle("steam",1.2,-1)
    fx.emit_particle("tap",.8,1)
    fx.show_bubble("휴…",1)
   for particle in fx.particles: particle.age=.4
   for particle in fx.particles:
    if particle.kind=="steam":
     for age in [0.0,.3,.6,.9,1.19]:
      particle.age=age
      check(fx.particle_center(particle).y-10>0,"steam below gauge/header")
     particle.age=.4
   check(fx.cheeks[0].distance_to(app.widget.typing_rig.cheek_bounds[0].get_center())<.01,"measured blush anchor")
   fx.show()
   fx.queue_redraw()
   await process_frame
   await RenderingServer.frame_post_draw
   var im=Image.create(app.widget.footprint_for(1).x,app.widget.footprint_for(1).y,false,Image.FORMAT_RGBA8)
   for win in [root,app.widget,app.widget.footer,app.widget.gift_window]:
    var part=win.get_texture().get_image()
    im.blend_rect(part,Rect2i(Vector2i.ZERO,part.get_size()),win.position-app.widget.anchor_position)
   im.resize(280,280,Image.INTERPOLATE_LANCZOS)
   sheet.blend_rect(im,Rect2i(0,0,280,280),Vector2i(tier*280,row*280))
 sheet.save_jpg("res://builds/typing-rig-fx.jpg",.96)

func lab(c: Color) -> Vector3:
 var v=c.srgb_to_linear()
 var xyz=Vector3((.4124564*v.r+.3575761*v.g+.1804375*v.b)/.95047,.2126729*v.r+.7151522*v.g+.072175*v.b,(.0193339*v.r+.119192*v.g+.9503041*v.b)/1.08883)
 for i in range(3): xyz[i]=pow(xyz[i],1./3) if xyz[i]>.008856 else 7.787*xyz[i]+16./116
 return Vector3(116*xyz.y-16,500*(xyz.x-xyz.y),200*(xyz.y-xyz.z))
func verify_palette(app):
 var rig=app.widget.typing_rig
 var viewport=SubViewport.new()
 viewport.size=Vector2i(1344,1024)
 viewport.transparent_bg=true
 viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
 root.add_child(viewport)
 var source=Image.new()
 source.load_png_from_buffer(FileAccess.get_file_as_bytes(C.folder(app.species)+"/idle.png"))
 var colors=[]
 for i in range(2):
  var center=Vector2i(((rig.centers[i]-Vector2(10,0))/rig.UNIT).round())
  for offset in [Vector2i.ZERO,Vector2i(10,0),Vector2i(-10,0),Vector2i(0,-10),Vector2i(0,10)]:
   colors.append(source.get_pixelv(center+offset))
 colors.append_array([Color("302018"),Color("171212"),Color("f5aabb"),Color("684631"),Color("ffffff"),Color("a59989")])
 var body_image=Image.create(1024,1024,false,Image.FORMAT_RGBA8)
 var paw_image=Image.create(160,160,false,Image.FORMAT_RGBA8)
 for i in range(16):
  body_image.fill_rect(Rect2i(i*64,0,64,1024),colors[i])
  paw_image.fill_rect(Rect2i(i*10,0,10,160),colors[i])
 var body=Sprite2D.new()
 body.centered=false
 body.texture=ImageTexture.create_from_image(body_image)
 body.material=app.widget.sprite.material.duplicate()
 body.material.set_shader_parameter("puppet",false)
 viewport.add_child(body)
 var hands=[]
 for i in range(2):
  var hand=Sprite2D.new()
  hand.centered=false
  hand.position=Vector2(1024+i*160,0)
  hand.texture=ImageTexture.create_from_image(paw_image)
  hand.material=rig.paws[i].material.duplicate()
  viewport.add_child(hand)
  hands.append(hand)
 var max_delta=0.0
 for skin in app.collection.TINTS:
  var tint=app.collection.TINTS[skin]
  body.material.set_shader_parameter("shift",tint)
  for hand in hands: hand.material.set_shader_parameter("shift",tint)
  await process_frame
  await RenderingServer.frame_post_draw
  var rendered=viewport.get_texture().get_image()
  for i in range(16):
   var upper=rendered.get_pixel(i*64+32,512)
   var lower=rendered.get_pixel(i*64+32,int(rig.keyboard_y*1024)-3)
   var board=rendered.get_pixel(i*64+32,860)
   check(lab(board).distance_to(lab(colors[i]))<1,"keyboard color unchanged")
   check(lab(upper).distance_to(lab(lower))<=3,"lower body uniform palette")
   if i in [10,11,12,13]:
    check(lab(upper).distance_to(lab(colors[i]))<1,"outline/eye/blush preserved")
   for h in range(2):
    for y in [20,80,140]:
     var hand=rendered.get_pixel(1024+h*160+i*10+5,y)
     var delta=lab(upper).distance_to(lab(hand))
     max_delta=maxf(max_delta,delta)
     check(delta<=3,"same source body/paw deltaE<=3 "+C.IDS[app.species]+" "+skin)
 print("PALETTE_DELTA_E ",C.IDS[app.species]," max=",max_delta)
 viewport.queue_free()
 await process_frame
