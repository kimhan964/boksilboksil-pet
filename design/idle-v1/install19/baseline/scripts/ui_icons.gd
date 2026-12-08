extends RefCounted
static var cache={}
static func texture(id: String) -> Texture2D:
 if not cache.has(id):
  var folder="ui-cute-web-v1" if id.ends_with("-v1") else "ui-cozy-runtime-v1"
  var file="res://assets/"+folder+"/"+id+".png"
  if not FileAccess.file_exists(file):return null
  var img=Image.new()
  if img.load_png_from_buffer(FileAccess.get_file_as_bytes(file))!=OK:return null
  cache[id]=ImageTexture.create_from_image(img)
 return cache[id]
static func small(id: String,size: int) -> Texture2D:
 var key=id+str(size)
 if not cache.has(key):
  var t=texture(id)
  if t==null:return null
  var im=t.get_image();im.resize(size,size,Image.INTERPOLATE_LANCZOS);cache[key]=ImageTexture.create_from_image(im)
 return cache[key]
static func decorate(button: Button,id: String,size: int=28) -> void:
 button.icon=small(id,size);button.expand_icon=false;button.add_theme_constant_override("icon_max_width",size);button.add_theme_constant_override("h_separation",7)
