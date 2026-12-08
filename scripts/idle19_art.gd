extends RefCounted
## Installed-source idle override. Legacy helpers remain static for other actions.
const Catalog=preload("res://scripts/animal_catalog.gd")
static var root="res://assets/idle19/"
static var banks={}
static var specs={}
static var fields={}
static var failures={}
static func key(species:int,stage:String)->String:
	return Catalog.IDS[species]+"/"+("adult" if species==5 else stage)
static func data(species:int,stage:String)->Dictionary:
	var k=key(species,stage)
	if not specs.has(k):
		var path=root+k+".json"
		var parsed=JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		specs[k]=parsed if parsed is Dictionary else {}
	return specs[k]
static func frames(species:int,stage:String)->Array:
	var k=key(species,stage)
	if banks.has(k):return banks[k]
	if failures.has(k):return []
	var meta=data(species,stage)
	if meta.is_empty():return []
	var path=root+k+".png"
	if not FileAccess.file_exists(path):failures[k]=true;return []
	var im=Image.new()
	if im.load_png_from_buffer(FileAccess.get_file_as_bytes(path))!=OK or im.get_size()!=Vector2i(2048,2048):
		failures[k]=true;return []
	# Match Smooth's selected-species cache policy; metadata remains small.
	for old in banks.keys():
		if not str(old).begins_with(Catalog.IDS[species]+"/"):banks.erase(old);fields.erase(old)
	var result=[]
	for i in range(60):
		result.append(ImageTexture.create_from_image(im.get_region(Rect2i(i%8*256,i/8*256,256,256))))
	banks[k]=result
	return result
static func field(species:int,stage:String)->Texture2D:
	var k=key(species,stage)
	if not fields.has(k):
		var path=root+k+".field"
		if not FileAccess.file_exists(path):return null
		var bytes=FileAccess.get_file_as_bytes(path)
		if bytes.size()!=256*256*12:return null
		fields[k]=ImageTexture.create_from_image(Image.create_from_data(256,256,false,Image.FORMAT_RGBF,bytes))
	return fields[k]
static func ordinary(m,result:Dictionary)->bool:
	return m.phase=="idle" and result.get("action","")=="idle" and not m.held and not m.carried and not m.pointer_grab and m.landing_left<=0 and m.joy_left<=0 and not result.get("home_animation",false)
static func apply(m,result:Dictionary)->Dictionary:
	var stage:String=result.get("stage","adult")
	var supported=not (m.species==0 and stage=="adult") and preload("res://scripts/wardrobe_motion_art.gd").style_for(m).is_empty()
	var state:Dictionary=m.get_meta("idle19_state",{})
	var active=supported and ordinary(m,result)
	var age_key=key(m.species,stage)
	if active:
		var cels=frames(m.species,stage)
		var map=field(m.species,stage) if not cels.is_empty() else null
		if cels.is_empty() or map==null:
			m.set_meta("idle19_state",{})
			return result
		if not state.get("active",false) or state.get("key","")!=age_key or m.elapsed<float(state.get("last",0.0)):
			state={"active":true,"key":age_key,"start":m.elapsed,"delay":float(posmod(hash(str(m.get_instance_id())),997))/997.0*.72}
		var meta=data(m.species,stage)
		var age=maxf(0.0,m.elapsed-float(state.start)-float(state.delay))
		var index=int(fposmod(age,float(meta.cycle_seconds))/float(meta.cycle_seconds)*60.0)%60
		var row:Dictionary=meta.frames[index]
		var coefficients=Vector3(float(row.torso_x_pixels),float(row.torso_y_pixels),float(row.secondary_multiplier))
		state.last=m.elapsed;state.coefficients=coefficients;state.field=map;state.reference=cels[0]
		m.set_meta("idle19_state",state)
		result.texture=cels[index];result.next_texture=cels[index];result.frame_mix=0.0
		result.index=index;result.idle19=true;result.idle19_cycle=meta.cycle_seconds
		result.idle19_coefficients=coefficients;result.idle19_field=map;result.idle19_reference=cels[0]
		return result
	# The outgoing action starts immediately. Carry only the <=2px residual warp
	# into its first 160ms, never a held idle frame or cross-faded silhouette.
	if state.get("active",false):
		state.active=false;state.exit_time=m.elapsed
	if state.has("exit_time") and state.get("key","")==age_key:
		var exit_age=maxf(0.0,m.elapsed-float(state.exit_time))
		var decay=1.0-smoothstep(0.0,.16,exit_age)
		if decay>0.0:
			result.idle19_transition=true
			result.idle19_coefficients=state.coefficients*decay
			result.idle19_field=state.field
		else:state={}
	m.set_meta("idle19_state",state)
	return result
static func bind_body(material:ShaderMaterial,sample:Dictionary)->void:
	material.set_shader_parameter("idle19_transition",sample.get("idle19_transition",false))
	if sample.get("idle19_transition",false):
		material.set_shader_parameter("idle19_field",sample.idle19_field)
		material.set_shader_parameter("idle19_coefficients",sample.idle19_coefficients)
