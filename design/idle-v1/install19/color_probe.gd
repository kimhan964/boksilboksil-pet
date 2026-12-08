extends SceneTree
func _initialize():call_deferred("run")
func run():
	root.position=Vector2i(-32000,-32000)
	var vp=SubViewport.new();vp.size=Vector2i(16,16);vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	var im=Image.create(16,16,false,Image.FORMAT_RGBA8);im.fill(Color8(128,64,32,255))
	var sp=Sprite2D.new();sp.centered=false;sp.texture=ImageTexture.create_from_image(im)
	var sh=Shader.new();sh.code="shader_type canvas_item; void fragment(){COLOR=texture(TEXTURE,UV)*COLOR;}"
	var mat=ShaderMaterial.new();mat.shader=sh;sp.material=mat;vp.add_child(sp)
	await process_frame;await RenderingServer.frame_post_draw
	print("COLOR_PROBE ",vp.get_texture().get_image().get_pixel(8,8));quit()
