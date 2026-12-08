extends RefCounted
const Signature=preload("res://scripts/signature_furniture.gd")
const SHARED_ITEMS={
	"sofa":{"name":"토끼 귀 미니 소파","size":Vector2(142,112)},
	"table":{"name":"고양이 발 미니 식탁","size":Vector2(126,86)},
	"shelf":{"name":"다람쥐 도토리 책장","size":Vector2(108,126)},
	"lamp":{"name":"졸린 곰 리넨 램프","size":Vector2(84,126)},
	"reading_chair":{"name":"여우 꼬리 독서 의자","size":Vector2(124,122)},
	"daybed":{"name":"발바닥 리넨 데이베드","size":Vector2(168,88)},
	"vanity":{"name":"고양이 거울 화장대","size":Vector2(118,125)},
	"record_player":{"name":"곰 음악 장식장","size":Vector2(114,94)},
	"play_rug":{"name":"포근한 발바닥 놀이 러그","size":Vector2(146,76)},
	"window_seat":{"name":"잎새 창가 벤치","size":Vector2(160,105)},
	"tv":{"name":"고양이 원목 TV장","size":Vector2(158,138)},
	"turntable":{"name":"곰 LP 리스닝 테이블","size":Vector2(132,112)},
	"wall_clock":{"name":"곰 귀 원목 벽시계","size":Vector2(76,86),"wall":true},
	"wall_shelf":{"name":"토끼 책꽂이 벽 선반","size":Vector2(132,76),"wall":true},
	"plant_stand":{"name":"잎새 세라믹 화분대","size":Vector2(94,136)},
	"dresser":{"name":"발바닥 원목 서랍장","size":Vector2(124,108)},
	"fireplace":{"name":"포근한 전기 벽난로","size":Vector2(144,122)},
	"aquarium":{"name":"작은 물고기 수조장","size":Vector2(136,128)},
	"alarm_clock":{"name":"동물 귀 작은 자명종","size":Vector2(64,80)},
	"toy_ball":{"name":"실뜨개 공 놀이감","size":Vector2(48,46)},
	"toy_mouse":{"name":"리넨 생쥐 놀이감","size":Vector2(60,40)}
}
const USE_LABELS={"sofa":"소파에서 쉬기","table":"앉아서 티타임","shelf":"책 읽기","lamp":"조명 곁에서 낮잠","reading_chair":"의자에서 독서","daybed":"누워 낮잠 자기","vanity":"거울 보고 단장","record_player":"음악 듣기","play_rug":"러그에서 놀이","window_seat":"벤치에서 쉬기"}
static var textures={}
const COLOR_NAMES=["원래 색","크림","세이지","더스티 로즈","안개 블루","월넛"]
const COLORS=[Color.WHITE,Color("e7d5b8"),Color("a5b397"),Color("c7a4a0"),Color("a7b8c1"),Color("ae927b")]
const FINISH_NAMES=["원본 질감","원목결","리넨결","매끈한 무광"]
const DESIGNS=["토끼","고양이","곰"]
const VARIANTS={
	"sofa":["토끼 귀 미니 소파","너구리 꼬리 소파","곰 귀 포근 소파"],
	"reading_chair":["여우 꼬리 독서 의자","부엉이 날개 독서 의자"],
	"daybed":["발바닥 리넨 데이베드","고양이 낮잠 데이베드"],
	"alarm_clock":["토끼 귀 자명종","고양이 귀 자명종","곰 귀 자명종"]
}
static var ITEMS=build_items()
static func build_items() -> Dictionary:
	var items=SHARED_ITEMS.duplicate(true)
	for species in range(16):
		for kind in Signature.KINDS:
			var data=SHARED_ITEMS[kind].duplicate(true)
			data.name=Signature.Animals.NAMES[species].split(" · ")[1]+" "+Signature.KINDS[kind]
			data.owner=species
			data.kind=kind
			items[Signature.key(species,kind)]=data
	return items
static func owner(id: String) -> int: return int(ITEMS.get(id,{}).get("owner",-1))
static func base_kind(id: String) -> String: return str(ITEMS.get(id,{}).get("kind",id))
const VARIANT_FILES={"sofa":["","sofa-raccoon","sofa-bear"],"reading_chair":["","chair-owl"],"daybed":["","daybed-cat"]}
static func design_names(id: String) -> Array:
	return VARIANTS.get(id,[ITEMS[id].name])
static func display_name(id: String,design: int=0) -> String:
	var names=design_names(id)
	return names[clampi(design,0,names.size()-1)]
static func normalize_style(value) -> Dictionary:
	var data: Dictionary=value if value is Dictionary else {}
	return {"color":clampi(int(data.get("color",0)),0,5),"finish":clampi(int(data.get("finish",0)),0,3),"design":clampi(int(data.get("design",0)),0,2)}
static func apply_style(target: ShaderMaterial,value: Dictionary,id: String="") -> void:
	var s=normalize_style(value)
	target.set_shader_parameter("color_choice",s.color)
	target.set_shader_parameter("finish_choice",s.finish)
	target.set_shader_parameter("accent_color",COLORS[s.color])
	target.set_shader_parameter("protect_nature",id in ["plant_stand","aquarium","window_seat"])
static func is_wall(id: String) -> bool: return ITEMS.get(id,{}).get("wall",false)
static func material() -> ShaderMaterial:
	var result=ShaderMaterial.new()
	result.shader=preload("res://scripts/furniture_palette.gdshader")
	return result
static func use_label(id: String) -> String:
	id=base_kind(id)
	if id in ["toy_ball","toy_mouse"]: return "톡톡 건드리며 놀기"
	if id=="alarm_clock": return "자명종 살펴보기"
	return {"tv":"TV 보며 쉬기","turntable":"LP 감상하기","wall_clock":"시계 바라보기","wall_shelf":"선반 곁에서 독서","plant_stand":"잎새 구경하기","dresser":"거울 없이 털 단장","fireplace":"따뜻하게 쉬기","aquarium":"물고기 구경하기"}.get(id,USE_LABELS.get(id,"곁에서 쉬기"))
static func texture(id: String,design: int=0) -> Texture2D:
	if not ITEMS.has(id) and id!="water-cup": return null
	design=clampi(design,0,design_names(id).size()-1) if ITEMS.has(id) else 0
	var key=id+str(design)
	if not textures.has(key):
		var path="res://assets/furniture-v1/"+id+".png"
		if preload("res://scripts/asset_images.gd").exists("res://assets/furniture-v2/"+id+".png"): path="res://assets/furniture-v2/"+id+".png"
		if preload("res://scripts/asset_images.gd").exists("res://assets/furniture-v3/"+id+".png"): path="res://assets/furniture-v3/"+id+".png"
		if preload("res://scripts/asset_images.gd").exists("res://assets/furniture-v4/"+id+".png"): path="res://assets/furniture-v4/"+id+".png"
		if id in ["toy_ball","toy_mouse"]: path="res://assets/furniture-v6/"+id+".png"
		if id=="alarm_clock": path="res://assets/furniture-v5/alarm-%s.png"%["rabbit","cat","bear"][clampi(design,0,2)]
		if VARIANT_FILES.has(id) and design>0: path="res://assets/furniture-v7/"+VARIANT_FILES[id][design]+".png"
		if owner(id)>=0: path="res://assets/furniture-signature-v1/%s/%s.png"%[Signature.Animals.IDS[owner(id)],base_kind(id)]
		if not preload("res://scripts/asset_images.gd").exists(path): return null
		var image=Image.new()
		if preload("res://scripts/asset_images.gd").decode_into(image,path)!=OK: return null
		var used=image.get_used_rect()
		# This generated cup includes almost invisible alpha specks far from
		# the ceramic. Use its reviewed atlas region; preserve the PNG original.
		if id=="water-cup": used=Rect2i(447,261,685,487)
		if not used.has_area(): return null
		image=image.get_region(used)
		if owner(id)>=0 and maxi(image.get_width(),image.get_height())>512:
			var scale=512.0/maxi(image.get_width(),image.get_height())
			image.resize(maxi(1,roundi(image.get_width()*scale)),maxi(1,roundi(image.get_height()*scale)),Image.INTERPOLATE_LANCZOS)
		textures[key]=ImageTexture.create_from_image(image)
	return textures[key]

static func release_other_signatures(species: int) -> void:
	for key in textures.keys():
		if str(key).begins_with("signature_") and not str(key).begins_with("signature_"+Signature.Animals.IDS[species]+"_"):
			textures.erase(key)

static var ground_contacts={}
static func ground_contact(texture: Texture2D) -> float:
	var key=texture.get_instance_id()
	if ground_contacts.has(key): return ground_contacts[key]
	var image=texture.get_image()
	var bottom=image.get_height()-1
	for y in range(image.get_height()-1,-1,-1):
		var solid=0
		for x in range(image.get_width()):
			if image.get_pixel(x,y).a>.67: solid+=1
		if solid>=maxi(3,int(image.get_width()*.003)):
			bottom=y+1
			break
	ground_contacts[key]=float(bottom)/image.get_height()
	return ground_contacts[key]
