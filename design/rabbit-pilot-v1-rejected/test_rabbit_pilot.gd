extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Rig=preload("res://tools/rabbit_pilot_rig.gd")
func _initialize() -> void:
	var results=[]
	var failures=[]
	for stage in [0,2]:
		var durations=[]
		for rate in [30,60,144]:
			var m=Motion.new()
			m.rabbit_pilot=true
			m.growth_stage=stage
			m.growth_scale=.93 if stage==0 else 1.0
			m.feet=Vector2(300,400)
			m.target=Vector2(420,400)
			m.phase="wander"
			m.autonomy=false
			m.resting=true
			var ticks=0
			while m.phase!="idle" and ticks<rate*10:
				m.advance(1.0/rate)
				ticks+=1
			var duration=ticks/float(rate)
			durations.append(duration)
			if m.feet.distance_to(m.target)>.5: failures.append("arrival error")
			results.append({"stage":stage,"rate":rate,"seconds":duration,"arrival_error":m.feet.distance_to(m.target)})
		if durations.max()-durations.min()>.10: failures.append("frame rate affects arrival timing")
	# Contact and seam derivatives measured on the actual authored path.
	for p in [.001,.20,.49]:
		var a=Rig.foot(p)
		var b=Rig.foot(p+.00001)
		if absf((b.x-a.x)/.00001+120)>1.0: failures.append("stance velocity")
	for p in [0.0,.5]:
		var left=(Rig.foot(p).x-Rig.foot(p-.0001).x)/.0001
		var right=(Rig.foot(p+.0001).x-Rig.foot(p).x)/.0001
		if absf(left-right)>2: failures.append("contact seam derivative")
	var file=FileAccess.open("res://design/rabbit-pilot-v1/timing-validation.json",FileAccess.WRITE)
	file.store_string(JSON.stringify({"cases":results,"failures":failures},"\t"))
	print("RABBIT_PILOT_TIMING cases=",results.size()," failures=",failures)
	quit(0 if failures.is_empty() else 1)
