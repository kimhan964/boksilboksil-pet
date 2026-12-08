extends RefCounted
const Animals=preload("res://scripts/animal_catalog.gd")
# Purchase/gift catalog mapping (dist/gift-catalog.js), not the old behavior experiment.
const TYPES=["ISFJ","ESFP","ESTJ","ISTJ","ENTP","ENTJ","ENFJ","INTJ","ISTP","ESFJ","ENFP","INTP","ISFP","INFP","INFJ","ESTP"]
const THEMES=["포근한 코티지","살구빛 홈카페","단정한 오크 하우스","정갈한 북룸","작은 아이디어 스튜디오","차분한 월넛 라운지","따뜻한 모임의 집","고요한 미드나잇 서재","컴팩트 공방","다정한 티룸","햇살 패치워크","작은 탐구 서재","살구빛 아틀리에","꿈꾸는 리넨방","잎새 명상실","산뜻한 모듈 하우스"]
const KINDS={"sofa":"소파","table":"식탁","daybed":"침대","reading_chair":"독서 의자","lamp":"조명","shelf":"수납장"}
static func key(species: int,kind: String) -> String: return "signature_"+Animals.IDS[species]+"_"+kind
static func ids(species: int) -> Array:
	var result=[]
	for kind in KINDS: result.append(key(species,kind))
	return result
