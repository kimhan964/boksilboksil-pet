extends "res://tests/pose_motion.gd"
const Catalog=preload("res://scripts/catalog.gd")
func eye_reference(app) -> void:
	var actor=app.widget.action_sprite if app.widget.action_sprite.visible else app.widget.sprite
	var mat=actor.material as ShaderMaterial
	var saved={}
	for key in ["pose_motion","body_motion","balance","shift"]: saved[key]=mat.get_shader_parameter(key)
	mat.set_shader_parameter("pose_motion",Vector4(1,1,0,0))
	mat.set_shader_parameter("body_motion",Vector2.ZERO)
	mat.set_shader_parameter("balance",Vector4(0,1,0,0))
	mat.set_shader_parameter("shift",Vector3.ZERO)
	app.widget.pin.hide()
	var reference=SubViewport.new()
	reference.size=CELL
	reference.transparent_bg=true
	reference.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	app.add_child(reference)
	var original=Sprite2D.new()
	original.centered=false
	original.texture=actor.texture
	original.texture_filter=actor.texture_filter
	original.position=actor.global_position
	original.scale=actor.global_scale
	reference.add_child(original)
	await process_frame
	await RenderingServer.frame_post_draw
	var actual=app.widget.get_texture().get_image()
	var expected=reference.get_texture().get_image()
	var compared=0
	var mismatches=0
	# All opaque dark facial pixels, including both eyes, against the original cel.
	# Disable palette grading only for this oracle; the contact sheet keeps real tones.
	for y in range(45,155):
		for x in range(50,202):
			var b=expected.get_pixel(x,y)
			if b.a<.95 or b.get_luminance()>.3: continue
			compared+=1
			var a=actual.get_pixel(x,y)
			if maxf(maxf(absf(a.r-b.r),absf(a.g-b.g)),maxf(absf(a.b-b.b),absf(a.a-b.a)))>.0041: mismatches+=1
	check(compared>20 and mismatches==0,"species%d original eye/facial ink pixels: %d mismatches/%d"%[app.species,mismatches,compared])
	for key in saved: mat.set_shader_parameter(key,saved[key])
	app.widget.pin.show()
	reference.queue_free()
	await process_frame
func pin_pixels(app) -> void:
	await process_frame
	await RenderingServer.frame_post_draw
	var worn=app.widget.get_texture().get_image()
	app.widget.pin.hide()
	await process_frame
	await RenderingServer.frame_post_draw
	var bare=app.widget.get_texture().get_image()
	app.widget.pin.show()
	var changed=0
	for y in range(248):
		for x in range(252):
			var a=worn.get_pixel(x,y)
			var b=bare.get_pixel(x,y)
			if maxf(absf(a.r-b.r),maxf(absf(a.g-b.g),absf(a.b-b.b)))>.05: changed+=1
	check(changed>5,"species%d equipped ribbon visible pixels:%d"%[app.species,changed])
func run() -> void:
	if DisplayServer.get_name()=="headless":
		push_error("Species sheet requires native rendering")
		quit(1)
		return
	var app=VisualApp.new()
	root.add_child(app)
	app.scale_factor=1.0
	app.text_scale=1.0
	app.widget=Widget.new()
	app.widget.app=app
	app.add_child(app.widget)
	var sheet=Image.create(1512,2240,false,Image.FORMAT_RGBA8)
	sheet.fill(Color("f6f0e6"))
	var labels=SubViewport.new()
	labels.size=sheet.get_size()
	labels.transparent_bg=true
	labels.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	app.add_child(labels)
	for species in range(16):
		app.species=species
		keyboard_references.clear()
		keyboard_bottom_min=1000
		keyboard_bottom_max=-1
		for state in range(3):
			reset_motion(app,[0,1,4][state])
			app.widget.pin.kind="ribbon"
			app.widget.combo_fx.hide()
			advance_to(app,[0.0,.12,.12][state],60)
			check(not app.widget.action_sprite.visible and app.widget.action_sprite.texture==null and app.widget.action_frames.is_empty(),"species%d no pose loaded/visible"%species)
			check(app.widget.pin.modulate.a==1,"species%d accessory always visible"%species)
			var anchor=Catalog.accessory_anchor(species,"ribbon")*200
			var expected=app.widget.motion_root.to_global(Vector2(-100,-200)+anchor)
			check(app.widget.pin.global_position.distance_to(expected)<=1.5,"species%d pin follows body anchor"%species)
			await pin_pixels(app)
			await check_keyboard_pixels(app)
			await eye_reference(app)
			await process_frame
			await RenderingServer.frame_post_draw
			var frame=app.widget.get_texture().get_image()
			var slot=(species%2)*3+state
			var offset=Vector2i(slot*252,(species/2)*280)
			sheet.blend_rect(frame,Rect2i(Vector2i.ZERO,CELL),offset)
			var label=Label.new()
			label.position=Vector2(offset+Vector2i(0,248))
			label.size=Vector2(252,32)
			label.text="%02d %s / %s"%[species,Catalog.IDS[species],["neutral","tier1 hop .12s","tier4 hop .12s"][state]]
			label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
			label.add_theme_font_size_override("font_size",14)
			label.add_theme_color_override("font_color",Color("594d42"))
			labels.add_child(label)
		# Also check keyboard rows through repeated milestone hops, not only the three sheet frames.
		reset_motion(app,3)
		app.widget.combo_fx.hide()
		for time_ in [.05,.11,.20,.79,.90,1.05,1.22]:
			advance_to(app,time_,60,true)
			await check_keyboard_pixels(app)
		print("SPECIES_CHECK: %02d %s keyboard, eyes, opacity, bounds, pin"%[species,Catalog.IDS[species]])
	await process_frame
	await RenderingServer.frame_post_draw
	sheet.blend_rect(labels.get_texture().get_image(),Rect2i(Vector2i.ZERO,sheet.get_size()),Vector2i.ZERO)
	check(sheet.save_png("res://builds/review/pose-motion-species.png")==OK,"species sheet saved")
	app.queue_free()
	await process_frame
	await process_frame
	if failures==0: print("SPECIES_PASS:16 species,48 frames,%d assertions,%d native keyboard frames; original facial ink oracle"%[checks,keyboard_frames])
	quit(1 if failures else 0)
