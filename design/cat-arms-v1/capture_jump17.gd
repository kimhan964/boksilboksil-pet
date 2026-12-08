extends SceneTree
func _initialize():call_deferred("run")
func run():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 var out=""
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--out="):out=arg.trim_prefix("--out=")
 var rows={};var jump=preload("res://scripts/jump_gait.gd")
 for stage in ["adult","baby"]:
  var idle=preload("res://scripts/smooth_species_art.gd").frames(8,stage,"idle")[0].get_image();idle.convert(Image.FORMAT_RGBA8)
  var raw=preload("res://scripts/generated_species_art.gd").frames(8,stage,"jump");var first=raw[0].get_image();first.convert(Image.FORMAT_RGBA8)
  var ratio=sqrt(jump.coverage(idle)/jump.coverage(first));var source=raw[14].get_image();source.convert(Image.FORMAT_RGBA8);source.resize(roundi(source.get_width()*ratio),roundi(source.get_height()*ratio),Image.INTERPOLATE_BILINEAR)
  var recovery=Image.create(256,256,false,Image.FORMAT_RGBA8);recovery.fill(Color.TRANSPARENT);recovery.blit_rect(source,Rect2i(Vector2i.ZERO,source.get_size()),Vector2i(roundi(128-128*ratio),jump.bottom(idle)-jump.bottom(source)))
  var bytes=idle.get_data();bytes.append_array(recovery.get_data());rows[stage]={"signature":bytes.hex_encode().md5_text()};idle.save_png(out.get_base_dir().path_join(stage+"-settle-idle.png"));recovery.save_png(out.get_base_dir().path_join(stage+"-settle-recovery.png"))
 FileAccess.open(out,FileAccess.WRITE).store_string(JSON.stringify(rows,"  "));print("CAPTURE17 PASS");quit()
