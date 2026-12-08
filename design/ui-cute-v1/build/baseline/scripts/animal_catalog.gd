extends RefCounted
const IDS=["rabbit","otter","squirrel","hedgehog","raccoon","fox","bear","owl","cat","puppy","hamster","panda","red_panda","lamb","koala","penguin"]
const NAMES=["모루 · 토끼","보리 · 수달","도토 · 다람쥐","밤이 · 고슴도치","누리 · 너구리","솔 · 사막여우","두리 · 곰","달 · 부엉이","치즈 · 고양이","쿠키 · 강아지","콩이 · 햄스터","포포 · 판다","단풍 · 레서판다","몽실 · 아기 양","코코 · 코알라","빙글 · 펭귄"]
const DISPLAY_HEIGHT=88.0
# Existing prop spacing/size ratios extracted once from the historical textures.
# No runtime loading of obsolete character resources is necessary.
const PROP_ASPECT=[0.6640625,1.15625,1.0078125,1.359375,1.40625,0.90625,0.8515625,0.9296875,0.955223880597015,1.078125,0.923913043478261,0.961722488038278,0.979166666666667,0.886699507389163,1.00473933649289,0.939252336448598]
const HEIGHTS=[1.0,.64,.69,.48,.76,.93,1.04,.64,.82,.73,.46,1.0,.76,.67,.72,.66]
const CYCLE_SECONDS=[2.0,2.4,1.9,2.5,2.4,2.1,2.7,2.5,2.0,1.8,1.7,2.7,2.0,2.2,2.6,2.3]
const DEFAULT_MEALS=[0,4,8,12,16,20,24,28,4,24,10,17,20,9,18,5]
static func path(species: int) -> String:
	return "res://assets/animals/%s.res"%IDS[species]


# Calibrate once from this runtime's adult idle bank. Babies share the factor.
# Reading the local bank also preserves differing source/installed rabbit art.
static var size_normalizations={}
static func size_normalization(species: int) -> float:
	if not size_normalizations.has(species):
		var root="res://assets/rabbit-frame-pilot-v9/" if species==0 else "res://assets/walk-v14/"+IDS[species]+"/"
		var path=root+"manifest.json"
		if not FileAccess.file_exists(path): return 1.0 # Pack not mounted yet.
		var spec=JSON.parse_string(FileAccess.get_file_as_string(path)).stages.adult
		var file=str(spec.sequences.idle.file) if species==0 else str(spec.idle_file)
		if species==9 and str(spec.file) in ["adult-short-v2.png","baby-short-v2.png"]: file=str(spec.file)
		var image=preload("res://scripts/asset_images.gd").load_image(root+file)
		if image==null: return 1.0
		var low=Vector2i(256,256)
		var high=Vector2i(-1,-1)
		for y in range(256):
			for x in range(256):
				if image.get_pixel(x,y).a>=.5:
					low=low.min(Vector2i(x,y));high=high.max(Vector2i(x,y))
		var used=Vector2(high-low+Vector2i.ONE)
		var factor=DISPLAY_HEIGHT*HEIGHTS[species]/float(spec.reference_height)
		size_normalizations[species]=minf(1.0,minf(84.0/maxf(1.0,used.y*factor),80.0/maxf(1.0,used.x*factor)))
	return float(size_normalizations[species])
static func visual_height(species: int) -> float:
	return DISPLAY_HEIGHT*HEIGHTS[species]*size_normalization(species)
static func size_ratio(species: int,growth: float=1.0) -> float:
	return DISPLAY_HEIGHT/110.0*size_normalization(species)*growth
static func interaction_offset(species: int,growth: float=1.0) -> float:
	return 42.0*size_ratio(species,growth)
