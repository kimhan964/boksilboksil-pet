extends RefCounted
## Shared contact clock. No lift or translation during anticipation/recovery.
const Catalog=preload("res://scripts/animal_catalog.gd")
const CYCLE=0.9
const TAKEOFF=0.12
const FLIGHT=0.42
const LAND=0.54
const RECOVERY=0.66
static var banks={}
static var settle_reports={}
static func local_time(elapsed: float) -> float:
	return fposmod(maxf(0.0,elapsed),CYCLE)
static func lift(elapsed: float,species: int,growth: float) -> float:
	var t=local_time(elapsed)
	if t<=TAKEOFF or t>=LAND: return 0.0
	var u=(t-TAKEOFF)/FLIGHT
	var height=14.0*Catalog.visual_height(species)*growth/Catalog.visual_height(5)
	return 4.0*height*u*(1.0-u)
static func travel(elapsed: float,cycles: int) -> float:
	var total=0.0
	for cycle in range(cycles): total+=clampf((elapsed-cycle*CYCLE-TAKEOFF)/FLIGHT,0.0,1.0)
	return total/float(cycles)
static func cel(elapsed: float) -> int:
	var t=local_time(elapsed)
	if t<.03: return 0
	if t<TAKEOFF: return mini(3,1+int((t-.03)/.09*3))
	if t<LAND: return mini(10,4+int((t-TAKEOFF)/FLIGHT*7))
	if t<RECOVERY: return mini(12,11+int((t-LAND)/.12*2))
	return mini(16,13+int((t-RECOVERY)/.12*4))
static func coverage(image: Image) -> float:
	var data=image.get_data()
	var total=0.0
	for i in range(3,data.size(),4): total+=data[i]
	return maxf(1.0,total/255.0)
static func bottom(image: Image) -> int:
	for y in range(image.get_height()-1,-1,-1):
		for x in range(image.get_width()):
			if image.get_pixel(x,y).a>=.5: return y
	return image.get_height()-1
static func calibrated_frames(species: int,stage: String,raw: Array,idle: Texture2D) -> Array:
	# Actions9 fox keys already share the walk camera/root; preserve the shared clock.
	if species==5:
		var authored=raw.duplicate()
		authored.append(idle)
		return authored
	var key="%d/%s/%d"%[species,stage,idle.get_instance_id()]
	if not banks.has(key):
		# Keep only the selected pet's banks, like the existing art cache.
		for old in banks.keys():
			if not str(old).begins_with(str(species)+"/"): banks.erase(old)
		var neutral=idle.get_image()
		neutral.convert(Image.FORMAT_RGBA8)
		var first=raw[0].get_image()
		first.convert(Image.FORMAT_RGBA8)
		# One calibration from cel0; never fit area/height independently per cel.
		var ratio=sqrt(coverage(neutral)/coverage(first))
		var ground=bottom(neutral)
		var result=[]
		for i in range(15):
			if i==0:
				result.append(idle)
				continue
			var source=raw[i].get_image()
			source.convert(Image.FORMAT_RGBA8)
			source.resize(roundi(source.get_width()*ratio),roundi(source.get_height()*ratio),Image.INTERPOLATE_BILINEAR)
			var canvas=Image.create(256,256,false,Image.FORMAT_RGBA8)
			canvas.fill(Color.TRANSPARENT)
			canvas.blit_rect(source,Rect2i(Vector2i.ZERO,source.get_size()),Vector2i(roundi(128-128*ratio),ground-bottom(source)))
			var texture=ImageTexture.create_from_image(canvas)
			# Reuse the original bank tone; do not overwrite idle endpoint calibration.
			var tone=preload("res://scripts/animal_tone.gd")
			tone.calibrations[texture.get_instance_id()]=tone.calibrations.get(raw[i].get_instance_id(),{})
			result.append(texture)
		var settle=settle_frames(species,stage,neutral,result[14].get_image())
		result.resize(13)
		for i in range(4):
			# Preserve the exact runtime idle texture and its palette at the endpoint.
			if i==3 or settle[i].get_data()==neutral.get_data(): result.append(idle)
			else:
				var texture=ImageTexture.create_from_image(settle[i])
				var tone=preload("res://scripts/animal_tone.gd")
				tone.calibrations[texture.get_instance_id()]=tone.calibrations.get(raw[14].get_instance_id(),{})
				result.append(texture)
		banks[key]=result
	return banks[key]

static func settle_frames(species: int,stage: String,idle: Image,recovery: Image) -> Array:
	var root="res://assets/species-v3/"+Catalog.IDS[species]+"/"
	var bytes=idle.get_data();bytes.append_array(recovery.get_data())
	var signature=bytes.hex_encode().md5_text()
	var manifest=JSON.parse_string(FileAccess.get_file_as_string(root+"jump-settle.json"))
	var report_key=str(species)+"/"+stage
	if manifest is Dictionary:
		for variant in manifest.stages[stage].variants:
			if variant.signature!=signature: continue
			var sheet=Image.new()
			if preload("res://scripts/asset_images.gd").decode_into(sheet,root+str(variant.file))!=OK: break
			var frames=[]
			for i in range(4): frames.append(sheet.get_region(Rect2i(i*256,0,256,256)))
			settle_reports[report_key]=variant.duplicate(true)
			settle_reports[report_key]["loaded"]=true
			return frames
	# Unknown banks fail safely to opaque idle; packaged banks must pass the test below.
	settle_reports[report_key]={"loaded":false,"mode":"missing_bank","signature":signature}
	push_error("Missing matching jump settle bank: "+report_key)
	return [idle,idle,idle,idle]
