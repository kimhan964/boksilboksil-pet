extends SceneTree
const W=preload("res://scripts/widget.gd")
const C=preload("res://scripts/catalog.gd")
static func verify_widget(w) -> void:
 assert(W.LIGHT_RAISE==2*preload("res://scripts/cozy_ui.gd").GRID)
 assert(W.LIGHT_Y==185 and W.LIGHT_TRAY_Y==180)
 var expected=216-w.hidden_light_space()+w.animal_root_y()+w.RIG_TOP_PAD
 assert(absf(w.size.y-expected*w.root.scale.y)<1.1)
 assert(w.footer.position.y==w.position.y+w.size.y-roundi(16*w.root.scale.y))
 assert(w.mouse_passthrough_polygon.is_empty(),"Expanded native input/draw area must remain unclipped")
 for i in range(w.light_nodes.size()):
  assert(absf(w.light_nodes[i].position.y-(185+2*w.levels[i]))<.01)
  assert(w.light_nodes[i].size==Vector2(14,12))
func _initialize(): run.call_deferred()
func run():
 var app=preload("res://tests/visual_app.gd").new()
 root.add_child(app)
 app.bridge.connected=true
 app.bridge.key_delta=1
 app.widget=W.new()
 app.widget.app=app
 app.add_child(app.widget)
 var w=app.widget
 var cases=0
 for species in range(16):
  app.species=species
  w.load_friend()
  var idle=Image.new()
  idle.load_png_from_buffer(FileAccess.get_file_as_bytes(C.folder(species)+"/idle.png"))
  var bottom=idle.get_used_rect().end.y*200.0/1024
  assert(W.LIGHT_Y-bottom>=4,"Keyboard/keycap separation "+C.IDS[species])
  for zoom_ in [1.0,2.0,3.0]:
   for font in [.9,1.0,1.3]:
    app.scale_factor=zoom_
    app.text_scale=font
    w.apply_text_size()
    var on_height=0
    for enabled in [true,false]:
     app.show_lights=enabled
     w.advance(.01,1)
     w.place()
     verify_widget(w)
     for tile in w.light_nodes: assert(tile.visible==enabled)
     if enabled: on_height=w.footprint_for(zoom_).y
     else: assert(absf(on_height-w.footprint_for(zoom_).y-16*zoom_)<=1)
     var saved=w.anchor_position
     w.moving=true
     w.finish_drag()
     assert(app.saved_position==saved and app.custom_position)
     w.place()
     assert(w.anchor_position==saved,"Saved drag anchor changed")
     var bounds=Rect2i(w.anchor_position,w.footprint_for(zoom_))
     for win in [w.header,w.footer,w.gift_window]:
      assert(bounds.grow(1).encloses(Rect2i(win.position,win.size)),"Header/footer bounds species=%d zoom=%s font=%s lights=%s window=%s bounds=%s rect=%s"%[species,zoom_,font,enabled,win.name,bounds,Rect2i(win.position,win.size)])
     await process_frame
     await RenderingServer.frame_post_draw
     var rendered=w.get_texture().get_image()
     var used=rendered.get_used_rect()
     assert(used.position.x>0 and used.position.y>0 and used.end.x<rendered.get_width() and used.end.y<rendered.get_height(),"Rendered rig/light/FX clipped at window edge")
     for label_ in [w.apm_label,w.detail]:
      assert(label_.get_theme_font_size("font_size")>=12)
     cases+=1
 # Full native-window composition, preserving scale and all header/footer pixels.
 var sheet=Image.create(960,1320,false,Image.FORMAT_RGBA8)
 sheet.fill(Color("fff7ec"))
 for row in range(3):
  app.species=[0,11,15][row]
  w.load_friend()
  app.scale_factor=1.3
  app.text_scale=1
  app.report.combo=180
  app.report.tier=3
  w.apply_text_size()
  for col in range(2):
   app.show_lights=col==0
   w.advance(.01,1)
   w.place()
   await process_frame
   await RenderingServer.frame_post_draw
   var full=Image.create(w.footprint_for(1.3).x,w.footprint_for(1.3).y,false,Image.FORMAT_RGBA8)
   for win in [w.header,w,w.footer,w.gift_window]:
    var part=win.get_texture().get_image()
    full.blend_rect(part,Rect2i(Vector2i.ZERO,part.get_size()),win.position-w.anchor_position)
   assert(full.get_width()<=480 and full.get_height()<=440)
   sheet.blend_rect(full,Rect2i(Vector2i.ZERO,full.get_size()),Vector2i(col*480+(480-full.get_width())/2,row*440+12))
 sheet.save_jpg("res://builds/light-gap.jpg",.97)
 print("LIGHT_GAP_PASS: ",cases," cases; 16 species x zoom 1/2/3 x font .9/1/1.3 x on/off; gap >=4px, press/shadow, footprint, drag anchor, native input bounds")
 app.free()
 quit()
