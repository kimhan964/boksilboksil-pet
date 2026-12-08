extends SceneTree
# Read-only v1 regression: source PNG contacts, rendering offsets and motion clocks.
# contact_windows are [first_frame,last_frame,left_x,right_x]; frame 60 wraps to 0.
# Puppy 31-47 awaits separate image regeneration: only its reliable support
# intervals 0-30 and 48-60 are asserted here; recheck the bridge after regeneration.
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Smooth=preload("res://scripts/smooth_species_art.gd")
const Rabbit=preload("res://scripts/rabbit_pilot_art.gd")
const Generated=preload("res://scripts/generated_species_art.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Catalog=preload("res://scripts/animal_catalog.gd")
var failures: Array[String]=[]
var checks=0
var bank_count=0
var contact_count=0

func check(ok: bool,message: String) -> void:
	checks+=1
	if not ok and failures.size()<40: failures.append(message)

func make_motion(species: int,baby: bool):
	var m=Motion.new()
	m.species=species
	m.growth_stage=0 if baby else 2
	m.growth_scale=.93 if baby else 1.0
	m.rabbit_pilot=species==0
	m.smooth_walk_enabled=species>0
	m.autonomy=false
	m.phase="wander"
	m.feet=Vector2(1000,1000)
	m.bounds=Rect2(0,0,10000,10000)
	return m

func curve_value(metadata: Dictionary,phase: float) -> float:
	var curve: Array=metadata.get("travel_curve",[])
	if curve.is_empty(): return phase
	var at=clampf(phase,0,1)*(curve.size()-1)
	var first=mini(int(at),curve.size()-2)
	if metadata.get("travel_sample_mode","")=="cel_hold":return float(curve[first]) if phase<1.0 else 1.0
	return lerpf(float(curve[first]),float(curve[first+1]),at-first)

func paw_center(image: Image,index: int,window: Array) -> float:
	var origin=Vector2i(index%8*256,index/8*256)
	var left=int(window[2])
	var right=int(window[3])
	var bottom=-1
	for y in range(255,199,-1):
		for x in range(left,right):
			if image.get_pixel(origin.x+x,origin.y+y).a>=.5:
				bottom=y
				break
		if bottom>=0: break
	if bottom<203: return NAN
	var best_start=-1
	var best_length=0
	var run_start=-1
	for x in range(left,right+1):
		var filled=x<right and image.get_pixel(origin.x+x,origin.y+bottom-3).a>=.5
		if filled and run_start<0: run_start=x
		if not filled and run_start>=0:
			if x-run_start>best_length:
				best_length=x-run_start
				best_start=run_start
			run_start=-1
	return best_start+(best_length-1)*.5 if best_length>0 else NAN

func check_contacts(m,metadata: Dictionary,age: String) -> void:
	var windows: Array=metadata.get("contact_windows",[])
	if windows.is_empty(): return
	var label=Catalog.IDS[m.species]+"/"+age
	var image=preload("res://scripts/asset_images.gd").load_image(Smooth.asset_root(m.species)+str(metadata.file))
	check(image!=null,label+" PNG loads")
	if image==null: return
	var scale=Catalog.visual_height(m.species)*m.growth_scale/float(metadata.reference_height)
	var stride=float(metadata.get("contact_stride",metadata.stride))
	var before_max=0.0
	var after_max=0.0
	for window in windows:
		var before: Array[float]=[]
		var after: Array[float]=[]
		for frame in range(int(window[0]),int(window[1])+1):
			var paw=paw_center(image,frame%60,window)
			check(is_finite(paw),label+" finite contact "+str(frame))
			var phase=frame/60.0
			before.append((paw+float(metadata.stride)*phase)*scale)
			after.append((paw+stride*curve_value(metadata,phase))*scale)
		var old=float(before.max())-float(before.min())
		var corrected=float(after.max())-float(after.min())
		before_max=maxf(before_max,old)
		after_max=maxf(after_max,corrected)
		check(corrected<1.0,label+" contact residual <1px "+str(window)+" got "+str(corrected))
		contact_count+=1
	print("CONTACT ",label," before=%.4f after=%.4f px"%[before_max,after_max])

func check_bank(species: int,baby: bool) -> void:
	var age="baby" if baby else "adult"
	var label=Catalog.IDS[species]+"/"+age
	var m=make_motion(species,baby)
	var metadata: Dictionary=Rabbit.data().stages[age] if species==0 else Smooth.data(species).stages[age]
	if species==5:
		check(metadata.gait=="biped" and float(metadata.cycle_seconds)>0,label+" biped candidate cadence")
		check(metadata.get("authored_gait_timing",false),label+" measured table timing")
		check(Smooth.asset_root(species)=="res://design/fennec-v1/walk5/build/",label+" local candidate route")
		check(metadata.travel_curve.size()==61 and metadata.travel_sample_mode==("linear" if str(Smooth.data(species).get("method","")).begins_with("smooth18:") else "cel_hold"),label+" measured travel table")
	var offsets: Array=metadata.get("root_offsets",[])
	check(offsets.is_empty() or offsets.size()==60,label+" offset count")
	for entry in offsets:
		check(entry is Array and entry.size()==2,label+" vec2 offset")
		if entry is Array and entry.size()==2:
			check(is_finite(float(entry[0])) and is_finite(float(entry[1])),label+" finite offset")
	var curve: Array=metadata.get("travel_curve",[])
	if not curve.is_empty():
		check(curve.size()==61 and is_zero_approx(float(curve[0])) and is_equal_approx(float(curve[-1]),1.0),label+" curve endpoints")
		for i in range(curve.size()):
			check(is_finite(float(curve[i])) and float(curve[i])>=0 and float(curve[i])<=1,label+" finite bounded curve")
			if i>0 and metadata.get("travel_sample_mode","")!="cel_hold": check(float(curve[i])>=float(curve[i-1]),label+" monotonic curve")
	var seen={}
	for frame in range(60):
		m.walk_phase=(frame+.1)/60.0
		var sample=Generated.sample(m)
		var expected=frame
		check(sample.texture!=null and sample.index==expected,label+" cel "+str(frame))
		seen[sample.index]=true
		var offset: Vector2=sample.get("root_offset",Vector2.ZERO)
		check(offset.is_finite(),label+" finite sampled offset")
		if species>0 and not offsets.is_empty():
			check(offset.is_equal_approx(Vector2(float(offsets[expected][0]),float(offsets[expected][1]))),label+" manifest applied")
		var scale=Catalog.visual_height(species)*m.growth_scale/float(sample.height)
		var forward=View.sample_root_translation(sample,Vector2(scale,scale))
		var reverse=View.sample_root_translation(sample,Vector2(-scale,scale))
		check(is_equal_approx(forward.x,-reverse.x) and is_equal_approx(forward.y,reverse.y),label+" facing mirrors dx")
	check(seen.size()==60,label+" all cels")
	m.walk_phase=0
	var contact=Generated.sample(m)
	m.phase="idle"
	var idle=Generated.sample(m)
	if species==9 and Smooth.matching_walk_idle(species,metadata):
		check(contact.texture.get_image().get_data()==idle.texture.get_image().get_data(),label+" exact matching idle pixels")
		check(contact.root_offset==idle.root_offset,label+" matching idle root")
		print("PUPPY_IDLE ",age," pixel_difference=0")
	if species>0:
		check_contacts(m,metadata,age)
		for direction in [-1,1]:
			check_motion(species,baby,direction)
	else:
		m.target=m.feet+Vector2(100,0)
		var previous=m.feet.x
		for tick in range(240):
			m.pilot_hop.advance(m,1.0/60.0,metadata)
			check(m.feet.is_finite() and is_finite(m.walk_phase),label+" rabbit finite")
			check(m.feet.x>=previous-.0001,label+" rabbit monotonic")
			previous=m.feet.x
	bank_count+=1

func check_motion(species: int,baby: bool,direction: int) -> void:
	var m=make_motion(species,baby)
	var metadata=Smooth.spec(m)
	var cycle=m.smooth_walk_cycle
	var stride=cycle.stride_length(m,metadata)
	var base=float(metadata.cycle_seconds)
	var start=m.feet
	m.target=start+Vector2(direction*stride*3,0)
	var dt=1.0/60.0
	var elapsed=0.0
	var contacts=0
	var label=Catalog.IDS[species]+("/baby" if baby else "/adult")+"/"+str(direction)
	for tick in range(1800):
		var previous=m.feet
		cycle.advance(m,dt,metadata,1.0)
		elapsed+=dt
		check(m.feet.is_finite() and is_finite(m.travel_speed) and is_finite(m.walk_phase),label+" finite motion")
		if metadata.get("travel_sample_mode","")!="cel_hold":check((m.feet.x-previous.x)*direction>=-.0001,label+" monotonic position")
		check(m.facing==direction,label+" facing")
		if tick==0:
			check(cycle.ease_in and m.walk_phase<dt/base,label+" ease-in")
		if cycle.active:
			var expected=cycle.origin.lerp(cycle.destination,curve_value(metadata,m.walk_phase))
			check(m.feet.distance_to(expected)<.001,label+" phase and travel coupled")
			check(m.walk_phase>=0 and m.walk_phase<1,label+" phase bounds")
		else:
			contacts+=1
			check(is_zero_approx(m.walk_phase),label+" contact phase")
		if cycle.arrived(m,metadata): break
	check(contacts==3,label+" three observable contacts")
	check(m.feet.distance_to(m.target)<.002,label+" final contact")
	check(is_zero_approx(m.travel_speed),label+" stopped speed")
	check(absf(elapsed-base*3.25)<=dt+.001,label+" no lost boundary time")
	cycle.reset()
	m.feet=start
	m.target=start+Vector2(direction*stride*4,0)
	cycle.advance(m,base*1.125+.08,metadata,1.0)
	check(not cycle.active and absf(cycle.pending_delta-.08)<.0001,label+" queued excess")
	cycle.advance(m,.02,metadata,1.0)
	check(cycle.active and absf(cycle.age-.10)<.0001,label+" consumed excess")
	check(not cycle.ease_in,label+" continuing stride has no new launch")
	cycle.reset()
	check(cycle.beginning and is_zero_approx(cycle.pending_delta),label+" reset remainder")
	m.feet=start
	m.target=start+Vector2(direction*stride,0)
	cycle.advance(m,0.0,metadata,1.0)
	check(cycle.ease_in and cycle.ease_out,label+" one-stride start and stop")
	var previous_phase=-1.0
	for i in range(101):
		var phase=cycle.phase_at(cycle.cycle_seconds*i/100.0)
		check(is_finite(phase) and phase>=previous_phase,label+" monotonic eased phase")
		previous_phase=phase
	check(is_equal_approx(previous_phase,1.0),label+" easing endpoint")

func check_retarget() -> void:
	var m=make_motion(5,false)
	var metadata=Smooth.spec(m)
	var cycle=m.smooth_walk_cycle
	var stride=cycle.stride_length(m,metadata)
	m.target=m.feet+Vector2(stride*4,0)
	cycle.advance(m,float(metadata.cycle_seconds)*1.065,metadata,1.0)
	var old_phase=m.walk_phase
	m.target=cycle.destination
	cycle.advance(m,0.0,metadata,1.0)
	check(absf(m.walk_phase-old_phase)<.00001,"retarget brake has no phase jump")
	var previous=m.feet.x
	for i in range(180):
		cycle.advance(m,1.0/120.0,metadata,1.0)
		check(m.feet.is_finite(),"retarget remains finite")
		if cycle.active:check(m.feet.distance_to(cycle.origin.lerp(cycle.destination,curve_value(metadata,m.walk_phase)))<.001,"retarget follows measured table")
		previous=m.feet.x
		if cycle.arrived(m,metadata): break
	check(is_zero_approx(m.travel_speed) and m.feet.distance_to(m.target)<.001,"retarget final stop")

func check_puppy_bank_gates() -> void:
	for file in ["adult.png","baby.png","adult-short-v3.png","baby-short-v3.png","adult-short-v2.png","baby-short-v2.png"]:
		var calibrated=file in ["adult-short-v2.png","baby-short-v2.png"]
		var m=make_motion(9,file.begins_with("baby"))
		var metadata=Smooth.spec(m).duplicate(true)
		metadata.file=file
		metadata.stride=48.0
		metadata.contact_stride=72.0
		metadata.travel_curve=[0.0,.1,1.0]
		var cycle=m.smooth_walk_cycle
		check(Smooth.matching_walk_idle(9,metadata)==calibrated,"puppy idle bank gate "+file)
		check(cycle.contact_calibration_enabled(m,metadata)==calibrated,"puppy contact bank gate "+file)
		var scale=Catalog.visual_height(9)*m.growth_scale/float(metadata.reference_height)
		var stride=cycle.stride_length(m,metadata)
		check(is_equal_approx(stride,(72.0 if calibrated else 48.0)*scale),"puppy stride bank gate "+file)
		m.target=m.feet+Vector2(stride*4,0)
		cycle.advance(m,float(metadata.cycle_seconds)*.625,metadata,1.0)
		var progress=(m.feet.x-cycle.origin.x)/stride
		check(absf(progress-(.1 if calibrated else .5))<.0001,"puppy curve bank gate "+file)
	var other=make_motion(3,false)
	check(other.smooth_walk_cycle.contact_calibration_enabled(other,{"file":"adult.png"}),"other species retains calibration")
	print("PUPPY_BANK_GATES checked legacy/v3 exclusion and adult/baby short-v2 inclusion")

func _initialize() -> void:
	if not preload("res://tests/pack_fixture.gd").mount(): quit(1);return
	check_puppy_bank_gates()
	print("WALK_GAIT_V1 user_data=",OS.get_user_data_dir()," (test never opens saves)")
	for species in range(16):
		for baby in [false,true]: check_bank(species,baby)
	check_retarget()
	for action in ["expression","dizzy"]:
		var replaced={"smooth_walk":true,"action":action,"root_offset":Vector2(1,2)}
		check(View.sample_root_translation(replaced,Vector2.ONE)==Vector2.ZERO,"unrelated replacement keeps its own anchor")
	check(View.sample_root_translation({"pilot":true,"root_offset":Vector2(1,2)},Vector2(-2,2))==Vector2(-2,4),"rabbit pilot offset path preserved")
	for failure in failures: printerr("WALK_GAIT_V1_FAIL ",failure)
	print("WALK_GAIT_V1 ","PASS" if failures.is_empty() else "FAIL"," banks=",bank_count," contacts=",contact_count," checks=",checks," failures=",failures.size())
	quit(0 if failures.is_empty() else 1)
