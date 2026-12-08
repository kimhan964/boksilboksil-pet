extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Smooth=preload("res://scripts/smooth_species_art.gd")
const Rabbit=preload("res://scripts/rabbit_pilot_art.gd")
var failures=[]
func _initialize() -> void:
	for species in range(16):
		var m=Motion.new()
		m.species=species
		m.growth_stage=2
		m.growth_scale=1
		m.rabbit_pilot=species==0
		m.smooth_walk_enabled=species>0
		m.bounds=Rect2(0,0,1600,900)
		m.feet=Vector2(600,700)
		m.rng.seed=42
		var stride=m.smooth_walk_cycle.stride_length(m,Smooth.spec(m)) if species>0 else m.pilot_hop.stride_length(m,Rabbit.data().stages.adult)
		var seen=false
		for frame in range(60*55):
			if m.phase not in ["visit","silly"]:
				m.visit(m.feet+Vector2(stride*.8*(1 if m.feet.x<600+stride*.5 else -1),0),"home_use","home_sofa@sofa",true)
			m.advance(1.0/60)
			if m.silly_kind=="stumble":
				if frame<1799: failures.append("early stumble %d"%species)
				if m.slapstick.cooldown<60 or m.slapstick.cooldown>90: failures.append("wrong repeat cooldown %d"%species)
				if m.smooth_walk_cycle.active or m.pilot_hop.active: failures.append("airborne stumble %d"%species)
				var destination=m.target
				for i in range(int(ceil(preload("res://scripts/slapstick.gd").DURATIONS.stumble*60))+2): m.advance(1.0/60)
				if m.phase not in ["visit","home_use"] or m.target!=destination or m.visit_piece!="sofa": failures.append("lost short route %d"%species)
				seen=true
				break
		if not seen: failures.append("short approach never stumbled %d"%species)
	print("SLAPSTICK_SHORT_ROUTES: ","PASS 16 species, one-stride furniture approaches" if failures.is_empty() else failures)
	quit(0 if failures.is_empty() else 1)
