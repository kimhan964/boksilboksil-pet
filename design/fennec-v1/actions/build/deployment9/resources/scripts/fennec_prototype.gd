extends RefCounted
# Temporary adult art for both ages. Identity/ownership remains fox (5).
static var banks={}
static func frames(action: String="idle",count: int=1) -> Array:
	if not banks.has(action):
		var file="adult-idle.png" if action=="idle" else "adult-jump.png"
		var image=Image.load_from_file("res://assets/fennec-v1/"+file)
		var result=[]
		for i in range(16 if action=="jump" else 1):
			result.append(ImageTexture.create_from_image(image.get_region(Rect2i(i*256,0,256,256))))
		banks[action]=result
	if action=="jump": return banks[action]
	var result=[]
	for i in range(count): result.append(banks.idle[0])
	return result
static func idle() -> Texture2D:
	return frames()[0]
static func sample_age(age: String="adult") -> Dictionary:
	return {"texture":idle(),"next_texture":idle(),"frame_mix":0.0,"action":"idle","stage":age,"index":0,"height":197.0,"anchor":Vector2(128,232),"mouth":Vector2(144,170),"hand":Vector2(145,205),"fixed_cels":true,"fennec":true,"fennec_authored":true}
static func sample(m) -> Dictionary:
	return sample_age("baby" if m.growth_stage==0 else "adult")
