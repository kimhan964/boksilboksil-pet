extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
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
		m.feet=Vector2(400,700)
		m.rng.seed=42
		m.visit(Vector2(650,700),"home_use","home_sofa@sofa",true)
		var seen=false
		var age=0.0
		for frame in range(60*55):
			age+=1.0/60
			if m.phase not in ["visit","silly"]:
				m.visit(Vector2(400 if m.feet.x>500 else 650,700),"home_use","home_sofa@sofa",true)
			m.advance(1.0/60)
			if m.silly_kind=="stumble":
				if age<30: failures.append("early stumble %d"%species)
				var destination=m.target
				var position=m.feet
				for i in range(int(ceil(preload("res://scripts/slapstick.gd").DURATIONS.stumble*60))+2): m.advance(1.0/60)
				if m.phase not in ["visit","home_use"] or m.target!=destination or m.visit_id!="home_sofa" or m.visit_piece!="sofa" or not m.visit_reward:
					failures.append("route lost %d"%species)
				if m.feet.distance_to(position)>2: failures.append("recovery teleport %d"%species)
				seen=true
				break
		if not seen: failures.append("furniture walk never stumbled %d"%species)
	print("SLAPSTICK_ROUTES: ","PASS 16 species; 30s initial, preserved furniture routes" if failures.is_empty() else failures)
	quit(0 if failures.is_empty() else 1)
