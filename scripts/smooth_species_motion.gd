extends RefCounted
## Each complete stride ends on its original contact pose before an action begins.
var active=false
var age=0.0
var cycle_seconds=0.0
var origin=Vector2.ZERO
var destination=Vector2.ZERO
const EASE_SHARE=.25
var steady_cycle_seconds=0.0
var beginning=true
var ease_in=false
var ease_out=false
var pending_delta=0.0
var brake_start_age=0.0
var brake_start_phase=0.0
var brake_duration=0.0
func reset() -> void:
	active=false
	age=0.0
	cycle_seconds=0.0
	steady_cycle_seconds=0.0
	ease_in=false
	ease_out=false
	brake_start_age=0.0
	brake_start_phase=0.0
	brake_duration=0.0
	beginning=true
	pending_delta=0.0

func contact_calibration_enabled(motion,metadata: Dictionary) -> bool:
	# Puppy calibration was measured only on the approved short-v2 cels.
	return preload("res://scripts/animal_catalog.gd").IDS[motion.species]!="puppy" or str(metadata.get("file","")) in ["adult-short-v2.png","baby-short-v2.png"]

func stride_length(motion,metadata: Dictionary) -> float:
	var scale=preload("res://scripts/animal_catalog.gd").visual_height(motion.species)*motion.growth_scale/float(metadata.reference_height)
	return float(metadata.get("contact_stride",metadata.stride) if contact_calibration_enabled(motion,metadata) else metadata.stride)*scale

func arrived(motion,metadata: Dictionary) -> bool:
	if active: return false
	return arrived_at(motion,metadata,motion.feet)

func arrived_at(motion,metadata: Dictionary,point: Vector2) -> bool:
	var offset=motion.target-point
	var stride=stride_length(motion,metadata)
	# A raster stride has fixed foot travel. Stop at its nearest contact rather
	# than compressing the whole animation into a tiny final displacement.
	if offset.length()<=stride*.5+.001: return true
	var next_contact=point+offset.normalized()*stride
	# At a screen edge prefer the last safe contact to an off-screen step.
	return offset.length()<stride and not next_contact.is_equal_approx(next_contact.clamp(motion.bounds.position,motion.bounds.end))

func launch_phase_at(elapsed: float) -> float:
	var time=elapsed/steady_cycle_seconds
	# Integrate a smoothstep velocity ramp. Extending the stride by half a
	# ramp avoids speeding up the remaining poses to recover the start delay.
	if ease_in and time<EASE_SHARE:
		var u=clampf(time/EASE_SHARE,0.0,1.0)
		return EASE_SHARE*(u*u*u-.5*u*u*u*u)
	var delay=EASE_SHARE*.5 if ease_in else 0.0
	return clampf(time-delay,0.0,1.0)

func phase_at(elapsed: float) -> float:
	if ease_out and elapsed>brake_start_age and brake_duration>0.0:
		var u=clampf((elapsed-brake_start_age)/brake_duration,0.0,1.0)
		return brake_start_phase+2.0*(1.0-brake_start_phase)*(u-u*u*u+.5*u*u*u*u)
	return launch_phase_at(elapsed)

func update_landing(motion,metadata: Dictionary) -> void:
	# A moving target may turn this contact into the last one, or move away
	# again. Once braking starts, finish that contact without a phase jump.
	if ease_out and age>=brake_start_age: return
	var delay=EASE_SHARE*.5 if ease_in else 0.0
	cycle_seconds=steady_cycle_seconds*(1.0+delay)
	ease_out=arrived_at(motion,metadata,destination)
	if not ease_out: return
	brake_start_age=maxf(age,steady_cycle_seconds*(1.0-EASE_SHARE*.5+delay))
	brake_start_phase=launch_phase_at(brake_start_age)
	# Late retargets start from the current phase at the existing 1/T rate.
	# A smoothstep velocity ramp covers half its duration at that rate.
	brake_duration=2.0*(1.0-brake_start_phase)*steady_cycle_seconds
	cycle_seconds=brake_start_age+brake_duration

func advance(motion,delta: float,metadata: Dictionary,multiplier: float) -> void:
	var available=maxf(delta,0.0)+pending_delta
	pending_delta=0.0
	if not active:
		var offset=motion.target-motion.feet
		if arrived(motion,metadata):
			motion.travel_speed=0
			motion.walk_phase=0
			beginning=true
			return
		origin=motion.feet
		destination=origin+offset.normalized()*stride_length(motion,metadata)
		motion.travel_direction=offset.normalized()
		if absf(offset.x)>.5: motion.facing=signf(offset.x)
		age=0
		# Behaviour changes must not retime a stride already in progress.
		var pace=clampf(multiplier,.01,preload("res://scripts/gait_profile.gd").MAX_WALK_MULTIPLIER)
		steady_cycle_seconds=maxf(.00001,float(metadata.cycle_seconds)/pace)
		ease_in=beginning
		ease_out=false
		beginning=false
		active=true
	update_landing(motion,metadata)
	var consumed=minf(available,cycle_seconds-age)
	age=minf(cycle_seconds,age+consumed)
	var phase=phase_at(age)
	var previous=motion.feet
	var progress=phase
	var curve: Array=metadata.get("travel_curve",[]) if contact_calibration_enabled(motion,metadata) else []
	if curve.size()>1:
		var position=phase*(curve.size()-1)
		var first=mini(int(position),curve.size()-2)
		progress=lerpf(float(curve[first]),float(curve[first+1]),position-first)
		if metadata.get("travel_sample_mode", "linear")=="cel_hold":
			progress=float(curve[first]) # Keep movement and the discrete drawn cel synchronized.
	# The same eased phase drives both the drawn feet and their calibrated
	# travel curve; easing desktop motion alone would introduce skating.
	motion.feet=origin.lerp(destination,progress)
	motion.walk_phase=minf(phase,.999999)
	motion.travel_speed=motion.feet.distance_to(previous)/maxf(delta,.00001)
	if age>=cycle_seconds:
		motion.feet=destination
		motion.walk_phase=0
		active=false
		# Leave the contact observable to the existing active -> false hook.
		# Consume the excess on the next tick instead of losing it each cycle.
		pending_delta=maxf(0.0,available-consumed)
		beginning=ease_out
		if arrived(motion,metadata):
			motion.travel_speed=0
			pending_delta=0.0
			beginning=true
