extends SceneTree
const Rig=preload("res://tools/rabbit_rig.gd")
const SPECS={
	"idle":[48,4.0],"walk":[24,1.0],"pet":[32,2.4],"eat":[32,2.4],
	"drink":[32,2.4],"sleep":[36,3.6],"carry":[24,1.6],"land":[12,.35],
	"jump":[24,.8],"look":[24,2.4],"sniff":[24,1.8],"wave":[24,1.6],
	"stretch":[32,2.8],"groom":[32,2.4],"rub":[32,2.4],"toy":[32,2.4],"rest":[36,3.6],
	"sleep_in":[16,.45],"sleep_out":[16,.45],"rest_in":[16,.45],"rest_out":[16,.45]
}
func _initialize() -> void: call_deferred("run")
func run() -> void:
	root.size=Vector2i.ONE
	root.position=Vector2i(-30000,-30000)
	var viewport=SubViewport.new()
	viewport.size=Vector2i(256,256)
	viewport.transparent_bg=true
	viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)
	var manifest={"version":2,"canvas":[256,256],"root":[128,232],"stages":{}}
	var preview_only="--preview-only" in OS.get_cmdline_user_args()
	for stage in ["baby","adult"]:
		var rig=Rig.new()
		viewport.add_child(rig)
		rig.build(stage=="baby")
		var data={"reference_height":0,"sequences":{}}
		for action in SPECS:
			if preview_only and action!="idle": continue
			var count=int(SPECS[action][0]) if not preview_only else 1
			var atlas=Image.create(256*8,256*ceili(count/8.0),false,Image.FORMAT_RGBA8)
			var anchors=[]
			for frame in range(count):
				rig.pose(action,float(frame)/count)
				if action.ends_with("_in") or action.ends_with("_out"):
					var amount=float(frame)/(count-1)
					rig.transition(action.get_slice("_",0),1-amount if action.ends_with("_out") else amount)
				await process_frame
				await RenderingServer.frame_post_draw
				var image=viewport.get_texture().get_image()
				if action=="idle" and frame==0:
					data.reference_height=image.get_used_rect().size.y
					image.save_png("res://design/rabbit-v2/"+stage+"-assembled.png")
				atlas.blit_rect(image,Rect2i(0,0,256,256),Vector2i(frame%8*256,frame/8*256))
				anchors.append(rig.anchors())
			var filename=stage+"-"+action+".png"
			if not preview_only: atlas.save_png("res://assets/rabbit-v2/"+filename)
			data.sequences[action]={"file":filename,"count":count,"duration":SPECS[action][1],"anchors":anchors}
			print("BAKED ",stage," ",action," ",count)
		manifest.stages[stage]=data
		rig.queue_free()
		await process_frame
	if not preview_only:
		var file=FileAccess.open("res://assets/rabbit-v2/manifest.json",FileAccess.WRITE)
		file.store_string(JSON.stringify(manifest,"\t"))
	quit()
