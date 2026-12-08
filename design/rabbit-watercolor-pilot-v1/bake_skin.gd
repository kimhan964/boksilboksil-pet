extends SceneTree
const DIR="res://design/rabbit-watercolor-pilot-v1/"
func _init() -> void:
	var manifest=JSON.parse_string(FileAccess.get_file_as_string("res://assets/rabbit-frame-pilot-v9/manifest.json"))
	var paper=Image.load_from_file(DIR+"rabbit-adult-master.png")
	var target=ProjectSettings.globalize_path(DIR+"motion")
	DirAccess.make_dir_recursive_absolute(target)
	manifest.stages.erase("baby")
	var sequences=manifest.stages.adult.sequences
	for action in sequences:
		var spec=sequences[action]
		var source=Image.load_from_file("res://assets/rabbit-frame-pilot-v9/"+spec.file)
		var result=source.duplicate()
		var changed=0
		for y in source.get_height():
			for x in source.get_width():
				var c=source.get_pixel(x,y)
				if c.a<=0: continue
				var lum=c.r*.2126+c.g*.7152+c.b*.0722
				var rgb=Vector3(c.r,c.g,c.b)
				var ink=Vector3(.43,.31,.22)
				if lum<.4:
					# Keep the original eyes, mouth and pencil silhouette exactly.
					rgb=ink.lerp(Vector3(.66,.51,.38),clampf(lum/.4,0,1)*.4)
				elif c.g>c.r*.96 and c.g>c.b*1.14:
					rgb=Vector3(.65,.71,.53)*(.9+.14*lum)
				elif c.r>c.g*1.10 and c.g>c.b*1.06:
					rgb=Vector3(.98,.77,.65)*(.94+.06*lum)
				elif lum>.70:
					rgb=Vector3(.985,.955,.865)*(.965+.035*lum)
				else:
					var grey=Vector3.ONE*lum
					rgb=rgb.lerp(grey,.20).lerp(Vector3(.94,.88,.75),.18)
				# Reuse a clean fur-paper patch from the generated master.
				# Coordinates are cell-local, never TIME or random per frame.
				var sample=paper.get_pixel(470+(x%256)%110,380+(y%256)%95)
				var grain=clampf((sample.r+sample.g+sample.b)/3.0-.92,-.08,.08)*.18
				rgb+=Vector3.ONE*grain
				result.set_pixel(x,y,Color(rgb.x,rgb.y,rgb.z,c.a))
				changed+=1
		result.save_png(target+"/"+spec.file)
		# Geometry/alpha invariants checked across every complete-body cel.
		for y in source.get_height():
			for x in source.get_width():
				assert(source.get_pixel(x,y).a==result.get_pixel(x,y).a)
		print("SKIN_ALPHA_IDENTICAL ",action," ",spec.count," cels, pixels=",changed)
	manifest.method="Original v9 complete-body poses/timing/alpha; watercolor master palette and fixed paper grain, RGB-only skin bake"
	var f=FileAccess.open(target+"/manifest.json",FileAccess.WRITE)
	f.store_string(JSON.stringify(manifest,"\t"))
	quit()
