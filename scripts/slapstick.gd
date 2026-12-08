extends RefCounted
const Catalog=preload("res://scripts/animal_catalog.gd")
const ROOT="res://assets/slapstick-varco-v1/"
const DURATIONS={"stumble":4.8,"sneeze":2.4}
# Preserve the authored fall, linger fully prone, then recover more gently.
const STUMBLE_FALL_SECONDS=1.4
const STUMBLE_PRONE_SECONDS=1.6
const STUMBLE_RECOVERY_SECONDS=1.8
static var banks={}
static var specs={}
const INITIAL_COOLDOWN=30.0
const REPEAT_COOLDOWN=Vector2(60.0,90.0)
var cooldown=INITIAL_COOLDOWN
var walking_time=0.0
var last_kind=""
var sneeze_cooldown=INITIAL_COOLDOWN+15.0

static func release_other_species(species: int) -> void:
	for key in banks.keys():
		if not str(key).begins_with(Catalog.IDS[species]+"/"): banks.erase(key)

static func stage(m) -> String:
	return "baby" if m.growth_stage==0 else "adult"
static func metadata(m) -> Dictionary:
	var key=Catalog.IDS[m.species]+"/"+stage(m)
	if not specs.has(key):
		var file=ROOT+key+".json"
		specs[key]=JSON.parse_string(FileAccess.get_file_as_string(file)) if preload("res://scripts/asset_images.gd").exists(file) else {}
	return specs[key]
static func available(m) -> bool:
	# Additional garments need authored prone-pose fits; don't misplace a rigid cape.
	return m.outfit_style==0 and not metadata(m).is_empty()
static func frames(m,kind: String) -> Array:
	var key=Catalog.IDS[m.species]+"/"+stage(m)+"-"+kind
	if not banks.has(key):
		var image=Image.new()
		if (image.load_png_from_buffer(FileAccess.get_file_as_bytes(ROOT+key+".png")) if m.species==5 else preload("res://scripts/asset_images.gd").decode_into(image,ROOT+key+".png"))!=OK: return []
		var result=[]
		var cell=int(metadata(m).get("cell_size",256))
		for i in range(60): result.append(ImageTexture.create_from_image(image.get_region(Rect2i(i%8*cell,i/8*cell,cell,cell))))
		preload("res://scripts/animal_tone.gd").register(result,m.species,stage(m))
		banks[key]=result
	return banks[key]
static func frame_index(kind: String,elapsed: float) -> int:
	if kind!="stumble": return clampi(int(elapsed/DURATIONS[kind]*60),0,59)
	var time=maxf(elapsed,0.0)
	if time<STUMBLE_FALL_SECONDS:
		return clampi(int(time/STUMBLE_FALL_SECONDS*30.0),0,30)
	if time<STUMBLE_FALL_SECONDS+STUMBLE_PRONE_SECONDS: return 30
	var recovery=(time-STUMBLE_FALL_SECONDS-STUMBLE_PRONE_SECONDS)/STUMBLE_RECOVERY_SECONDS
	return clampi(30+int(recovery*30.0),30,59)

static func sample(m) -> Dictionary:
	var age=stage(m)
	var spec=metadata(m)
	var bank=frames(m,m.silly_kind)
	var index=frame_index(m.silly_kind,m.elapsed)
	var anchor=spec.get("root",[128,232])
	return {"texture":bank[index],"index":index,"action":"silly","stage":age,"height":spec.reference_height,"anchor":Vector2(anchor[0],anchor[1]),"fixed_cels":true,"slapstick":true,"dressed":false,"mouth":Vector2(164,150),"hand":Vector2(162,190)}
func start(m,kind: String,walking_visit: bool=false) -> bool:
	if not DURATIONS.has(kind) or not available(m): return false
	if m.held or m.carried or m.resting or m.ball_visible or m.personality_active or not m.social_kind.is_empty(): return false
	if m.phase not in ["idle","wander"] and not (walking_visit and kind=="stumble" and m.phase=="visit"): return false
	m.silly_followup=m.phase
	m.silly_kind=kind
	m.phase="silly"
	m.elapsed=0.0
	m.travel_speed=0.0
	m.travel_direction=Vector2.ZERO
	m.context_reactions.clear()
	m.say("앗… 아무 일도 없었어" if kind=="stumble" else "에취! 머쓱…")
	if kind=="stumble": cooldown=m.rng.randf_range(REPEAT_COOLDOWN.x,REPEAT_COOLDOWN.y)
	else: sneeze_cooldown=m.rng.randf_range(REPEAT_COOLDOWN.x,REPEAT_COOLDOWN.y)
	walking_time=0
	last_kind=kind
	return true
func advance(m,delta: float) -> bool:
	cooldown=maxf(0,cooldown-delta)
	sneeze_cooldown=maxf(0,sneeze_cooldown-delta)
	if m.phase=="silly":
		if m.elapsed>=DURATIONS[m.silly_kind]:
			m.phase=m.silly_followup
			m.silly_kind=""
			m.elapsed=0
			m.rest_left=2.0
		return true
	if not m.autonomy or m.held or m.resting or m.carried: return false
	if m.phase in ["wander","visit"]: walking_time+=delta
	else: walking_time=0
	if not available(m) or m.satiety<30 or m.hydration<30 or m.energy<30: return false
	if try_stumble(m): return true
	# A sneeze must not consume a pending stumble's 30-second / 60–90-second timer.
	if sneeze_cooldown<=0 and m.phase=="idle" and m.elapsed>3 and last_kind!="sneeze": return start(m,"sneeze")
	return false

func try_stumble(m,completed_stride: bool=false) -> bool:
	if cooldown>0 or not m.autonomy or not available(m): return false
	if m.held or m.carried or m.resting or m.phase not in ["wander","visit"]: return false
	if m.satiety<30 or m.hydration<30 or m.energy<30: return false
	# At the last planted step, furniture use has not begun yet. A short route
	# must get the same opportunity as a long walk; remaining distance is zero.
	if completed_stride:
		if walking_time<.35: return false
	elif walking_time<=1.2 or m.feet.distance_to(m.target)<=24: return false
	if m.rabbit_pilot and m.pilot_hop.active: return false
	if m.smooth_walk_enabled and m.smooth_walk_cycle.active: return false
	if absf(sin(m.walk_phase*TAU))>.18: return false
	return start(m,"stumble",m.phase=="visit")
