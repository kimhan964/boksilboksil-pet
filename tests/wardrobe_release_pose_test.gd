extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Wardrobe=preload("res://scripts/wardrobe_motion_art.gd")
func _initialize() -> void:
	var checks=0
	for species in range(16):
		var m=Motion.new()
		m.species=species
		for style in Wardrobe.STYLES:
			for quarter in range(4):
				var bank="hold-release%d"%quarter
				var cels=Wardrobe.frames(style,bank,species)
				assert(cels.size()==17)
				for phase in ["drop","dizzy","idle"]:
					m.phase=phase
					for index in range(17):
						var resolved=Wardrobe.resolve(m,{"bank":bank,"index":index,"hold_visual":true})
						assert(resolved.index in [0,16])
						if phase=="drop": assert(resolved.index==0)
						if phase=="dizzy": assert(resolved.index==16)
						assert(cels[resolved.index]!=null)
						checks+=1
	print("WARDROBE_RELEASE_POSES PASS ",checks," samples: clean authored pose while falling, clean landing on contact")
	quit()
