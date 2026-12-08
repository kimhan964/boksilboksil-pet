extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
var failures=[]
func _initialize() -> void:
	call_deferred("run")
func run() -> void:
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	var checked=0;var maximum=0.0
	for baby in [false,true]:
		var m=Motion.new();m.species=5;m.growth_stage=0 if baby else 2;m.growth_scale=.65 if baby else 1.0
		m.smooth_walk_enabled=true;m.autonomy=false;m.phase="react";m.reaction_duration=2.8
		var view=View.new();view.motion=m;root.add_child(view)
		for kind in ["surprised","happy","angry","sleepy"]:
			m.reaction=kind
			for facing in [-1,1]:
				m.facing=facing
				for progress in [.12,.3,.5,.8,.9]:
					m.reaction_time=2.8*progress;view.refresh()
					var lowest=-INF
					for point in view.sprite.texture.get_meta("fennec_sole_points"):
						lowest=maxf(lowest,(view.sprite.transform*point).y)
					var error=abs(lowest-View.FEET.y);maximum=maxf(maximum,error);checked+=1
					if error>.001:failures.append("baseline "+kind)
		view.free()
	print("FENNEC_REVISION2 ","PASS" if failures.is_empty() else "FAIL"," checks=",checked," max_sole_error=",maximum)
	quit(0 if failures.is_empty() else 1)
