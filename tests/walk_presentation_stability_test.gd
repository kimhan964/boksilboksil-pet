extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Art=preload("res://scripts/generated_species_art.gd")
const Presentation=preload("res://scripts/character_presentation.gd")
func _initialize() -> void:
	if not preload("res://tests/pack_fixture.gd").mount(): quit(1);return
	var cases=0
	for species in range(16):
		for stage in [0,2]:
			var motion=Motion.new()
			motion.species=species
			motion.growth_stage=stage
			motion.growth_scale=.93 if stage==0 else 1.0
			motion.phase="wander"
			var previous={}
			for frame in range(32):
				motion.walk_phase=float(frame)/32
				var pose=Presentation.pose(species,Art.sample(motion))
				if not previous.is_empty():
					assert(pose.scale==previous.scale,"Walking must not resize at each cel")
					assert(pose.anchor==previous.anchor,"Walking must not reset the root at each cel")
				previous=pose
				cases+=1
	print("WALK_PRESENTATION_STABLE ",cases," cel checks across 16 species and both ages")
	quit()
