extends RefCounted
static var cache={}
static func frames(species: int) -> Array[Texture2D]:
 if cache.has(species): return cache[species]
 var result: Array[Texture2D]=[]
 for action in range(3):
  var path="res://assets/combo-actions-v1/pet-%d-action-%d.png"%[species,action]
  if not FileAccess.file_exists(path): return []
  var image=Image.new()
  if image.load_png_from_buffer(FileAccess.get_file_as_bytes(path))!=OK: return []
  image.generate_mipmaps()
  result.append(ImageTexture.create_from_image(image))
 cache.clear()
 cache[species]=result
 return result
