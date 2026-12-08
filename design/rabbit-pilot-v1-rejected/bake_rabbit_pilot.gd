extends SceneTree
const Rig=preload("res://tools/rabbit_pilot_rig.gd")
func _initialize() -> void: call_deferred("run")
func run() -> void:
	root.size=Vector2i.ONE
	root.position=Vector2i(-30000,-30000)
	var viewport=SubViewport.new()
	viewport.size=Vector2i(256,256)
	viewport.transparent_bg=true
	viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)
	var manifest={"canvas":[256,256],"root":[128,232],"stride":Rig.STRIDE,"stages":{}}
	for stage in ["adult","baby"]:
		var rig=Rig.new()
		viewport.add_child(rig)
		rig.build(stage)
		var data={"sequences":{},"reference_height":0}
		for action in ["idle","walk","start","settle"]:
			var count=192 if action=="settle" else (16 if action=="start" else 48)
			var sheet=Image.create(2048,256*ceili(count/8.0),false,Image.FORMAT_RGBA8)
			var poses=[]
			for i in range(count):
				var phase=float(i)/48 if action=="walk" else 0.0
				var strength=1.0 if action=="walk" else 0.0
				if action=="start": strength=smoothstep(0,1,i/15.0)
				if action=="settle":
					phase=floori(i/12.0)/16.0
					strength=1-smoothstep(0,1,(i%12)/11.0)
				rig.pose(phase,strength,action=="settle")
				if action=="idle": rig.parts.head.position.y-=sin(i/48.0*TAU)*.45
				await process_frame
				await RenderingServer.frame_post_draw
				var image=viewport.get_texture().get_image()
				if action=="idle" and i==0:
					data.reference_height=image.get_used_rect().size.y
					image.save_png("res://design/rabbit-pilot-v1/"+stage+"-assembled.png")
				sheet.blit_rect(image,Rect2i(0,0,256,256),Vector2i(i%8*256,i/8*256))
				poses.append(rig.metadata.duplicate(true))
			var filename=stage+"-"+action+".png"
			sheet.save_png("res://assets/rabbit-pilot-v1/"+filename)
			data.sequences[action]={"file":filename,"count":count,"columns":8,"poses":poses}
			print("PILOT_BAKED ",stage," ",action," ",count)
		manifest.stages[stage]=data
		rig.queue_free()
		await process_frame
	var file=FileAccess.open("res://assets/rabbit-pilot-v1/manifest.json",FileAccess.WRITE)
	file.store_string(JSON.stringify(manifest,"\t"))
	quit()
