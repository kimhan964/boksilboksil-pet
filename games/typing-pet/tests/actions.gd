extends SceneTree
func _initialize(): run.call_deferred()
func run():
	var app=preload("res://tests/visual_app.gd").new()
	root.add_child(app)
	app.bridge.connected=true
	app.widget=preload("res://scripts/widget.gd").new()
	app.widget.app=app
	app.add_child(app.widget)
	for species in range(16):
		app.species=species
		for tier in range(1,5):
			app.widget.load_friend()
			assert(app.widget.action_frames.is_empty() and app.widget.action_sprite.texture==null)
			app.report.tier=tier
			app.report.combo=[0,30,90,180,300][tier]
			app.report.remaining=1
			app.bridge.key_delta=1
			for tick in range(24): app.widget.advance(1.0/60,1)
			assert(not app.widget.action_sprite.visible and app.widget.pin.modulate.a==1)
			assert(app.widget.sprite.material.get_shader_parameter("eye_expression")==Vector2.ZERO)
			for tick in range(120): app.widget.advance(.1,1)
			assert(app.widget.action_time==0,"No repeat on continued typing")
	for zoom in [.7,1.0,1.5]:
		app.scale_factor=zoom
		app.widget.place()
		var animal_center=app.widget.position.x+126*zoom
		var number_center=app.widget.header.position.x+(app.widget.combo_number.position.x+app.widget.combo_number.size.x/2)*app.widget.header_root.scale.x
		assert(absf(animal_center-number_center)<2,"Shared visual center")
	app.report.tier=0
	app.report.combo=0
	app.widget.advance(.5,0)
	assert(app.widget.sprite.visible)
	app.bridge.key_delta=0
	app.widget.advance(1,1)
	assert(app.widget.levels.all(func(v): return v==0))
	app.bridge.key_delta=1
	app.widget.advance(.016,1)
	assert(app.widget.levels.has(1.0))
	app.queue_free()
	await process_frame
	await process_frame
	print("ACTIONS_PASS:16 species, tier1-4 hop only, no pose textures, original eyes, input lights")
	quit()
