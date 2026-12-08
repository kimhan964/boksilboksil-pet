extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const F=preload("res://scripts/fennec_prototype.gd")
const Smooth=preload("res://scripts/smooth_species_art.gd")
const Generated=preload("res://scripts/generated_species_art.gd")
var failures=[]
var checks=0
func check(ok: bool,label: String) -> void:
	checks+=1
	if not ok and failures.size()<30: failures.append(label)
func same(a: Texture2D,b: Texture2D) -> bool:
	return a!=null and b!=null and a.get_image().get_data()==b.get_image().get_data()
func ghost(im: Image) -> int:
	var count=0
	for y in range(2,254):
		for x in range(2,254):
			var alpha=roundi(im.get_pixel(x,y).a*255)
			if alpha<=12 or alpha>=230: continue
			var interior=true
			for dy in range(-2,3):
				for dx in range(-2,3):
					if roundi(im.get_pixel(x+dx,y+dy).a*255)<=12: interior=false
			if interior: count+=1
	return count
func paw(image: Image,side: int) -> float:
	var lo=85 if side==0 else 128;var hi=128 if side==0 else 175
	var bottom=0
	for y in range(200,256):
		for x in range(lo,hi):
			if image.get_pixel(x,y).a>=.5: bottom=maxi(bottom,y)
	var total=0.0;var count=0
	for y in range(bottom-2,bottom+1):
		for x in range(lo,hi):
			if image.get_pixel(x,y).a>=.5: total+=x;count+=1
	return total/maxi(1,count)
func _initialize() -> void:
	if not preload("res://tests/pack_fixture.gd").mount(): quit(1);return
	var idle=F.idle();var approved={};var unique={}
	for tex in Smooth.frames(5,"adult")+F.frames("jump")+[idle]:
		var bytes=tex.get_image().get_data();var hash=bytes.hex_encode().md5_text();approved[hash]=true
		unique[hash]=true
	check(same(Smooth.frames(5,"adult","idle")[0],idle),"hop3 idle preserved")
	for kind in preload("res://scripts/emotion_art.gd").KINDS:
		var tex=preload("res://scripts/emotion_art.gd").texture(5,"adult",kind)
		approved[tex.get_image().get_data().hex_encode().md5_text()]=true
	var hop_proof=JSON.parse_string(FileAccess.get_file_as_string("res://assets/fennec-v1/hop.json"))
	var jump_unique={}
	for texture in F.frames("jump"):
		check(ghost(texture.get_image())<=20,"hop3 jump remains clean")
		var digest=texture.get_image().get_data().hex_encode().md5_text()
		check(digest in hop_proof.key_hashes.values(),"jump uses new sheet only")
		jump_unique[digest]=true
	check(jump_unique.size()==4,"four jump poses")
	check(same(F.frames("jump")[0],idle) and same(F.frames("jump")[-1],idle),"exact idle endpoints")
	for age in [0,2]:
		var m=Motion.new();m.species=5;m.growth_stage=age;m.growth_scale=.65 if age==0 else 1.0;m.rabbit_pilot=false;m.smooth_walk_enabled=true;m.autonomy=false
		var view=View.new();view.motion=m;view.sprite=Sprite2D.new();view.sprite.centered=false;view.add_child(view.sprite);view.sprite.material=ShaderMaterial.new();view.sprite.material.shader=preload("res://scripts/animal_blend.gdshader")
		for phase in ["idle","wander","chase","return","visit","signature","playful","eat","drink","doze","relax","pet","cuddle","look","sniff","wave","groom","stretch","rub","prop_use","react","dizzy","drop","home_use","silly","inspect","ball_ready","askplay","greet"]:
			for facing in [-1,1]:
				m.phase=phase;m.facing=facing;m.visit_id="home_sofa";m.silly_kind="sneeze";m.reaction="happy";m.reaction_duration=2;m.reaction_time=.5;m.elapsed=.4;m.outfit_style=1;m.walk_phase=.4
				view.show_generated_species();check(approved.has(view.sprite.texture.get_image().get_data().hex_encode().md5_text()),"render allowlist "+phase)
				check(float(view.sprite.material.get_shader_parameter("frame_mix"))==0,"no blend "+phase)
		for phase in ["idle","drop"]:
			m.phase=phase;m.held=true;m.carried=true;m.carry_elapsed=8;view.show_generated_species();check(same(view.sprite.texture,idle),"held/drop idle")
		m.held=false;m.carried=false
		for kind in ["surprised","happy","angry","sleepy"]:
			var emotion=preload("res://scripts/emotion_art.gd").texture(5,"baby" if age==0 else "adult",kind)
			check(emotion!=null and not same(emotion,idle),"distinct expression "+kind)
			m.phase="react";m.reaction=kind;m.reaction_time=1;m.reaction_duration=2
			for facing in [-1,1]:
				m.facing=facing;view.show_generated_species()
				check(same(view.sprite.texture,emotion),"view expression "+kind)
				check(view.generated_sample.get("regenerated_expression",false),"expression scale preserved")
		for i in range(4):check(same(preload("res://scripts/dizzy_art.gd").texture(5,"adult",i),idle),"dizzy")
		for kind in ["rest","tea","read","nap","groom","music","play"]:
			for tex in preload("res://scripts/home_animation.gd").frames(m,kind):check(same(tex,idle),"home "+kind)
		for kind in ["pickup","idle_entry","carry_entry","recover","release0","release1","release2","release3"]:
			for tex in preload("res://scripts/hold_transition_art.gd").frames(5,"adult",kind):check(same(tex,idle),"hold "+kind)
		for kind in ["sneeze","stumble"]:
			for tex in preload("res://scripts/slapstick.gd").frames(m,kind):check(same(tex,idle),"slapstick")
		for tex in preload("res://scripts/struggle_art.gd").frames(5,"adult"):check(same(tex,idle),"struggle")
		for kind in ["idle","pet","eat","drink","sleep","carry","look","sniff","wave","groom","stretch","rub","toy","rest"]:
			for tex in Generated.frames(5,"adult",kind):check(same(tex,idle),"legacy "+kind)
		var outfit=preload("res://scripts/outfit_layer.gd").new()
		for style in [1,2,3]:check(outfit.outfit_texture(5,"adult",style,0)==null,"outfit disabled")
		outfit.free();view.free()
		var spec=Smooth.spec(m);var bank=Smooth.frames(5,"baby" if age==0 else "adult")
		check(spec.gait=="biped" and spec.get("authored_gait_timing",false),"biped routing")
		check(is_equal_approx(float(spec.cycle_seconds),float(spec.authored_cycle_seconds)/1.5),"measured stride cadence")
		check(same(Smooth.frames(5,"baby")[0],Smooth.frames(5,"adult")[0]),"baby shares adult art")
		check(same(Smooth.sample(m,"idle").texture,idle),"idle unchanged")
		var proof_path="res://design/fennec-v1/walk5/build/build-report.json"
		for arg in OS.get_cmdline_user_args():
			if arg.begins_with("--fennec-proof="):proof_path=arg.trim_prefix("--fennec-proof=")
		var proof=JSON.parse_string(FileAccess.get_file_as_string(proof_path))
		check(proof.frames.size()==60,"per-frame ghost/foot metrics")
		var expected_speed=float(proof.stride_fit.speed_baby if age==0 else proof.stride_fit.speed_adult)
		var runtime_scale=preload("res://scripts/animal_catalog.gd").visual_height(5)*m.growth_scale/197.0
		check(is_equal_approx(m.smooth_walk_cycle.stride_length(m,spec)/float(spec.cycle_seconds),expected_speed),"target mean speed")
		var bob_limit=maxf(absf(float(proof.bob.natural_pass_rise_px[0])-1.5),absf(float(proof.bob.natural_pass_rise_px[1])-1.5))*m.growth_scale+.001
		check(spec.travel_curve.size()==61 and spec.travel_sample_mode=="cel_hold","measured cel travel table")
		check(proof.hold_replacements.size()<=6,"screened holds recorded")
		if proof.has("travel_fit"):
			for cel in range(60):
				var step=(float(spec.travel_curve[cel+1])-float(spec.travel_curve[cel]))*m.smooth_walk_cycle.stride_length(m,spec)
				check(step>=-.00001,"candidate7 no reverse")
				check(step<=m.smooth_walk_cycle.stride_length(m,spec)/60.0*1.5+.00001,"candidate7 bounded cel step")
		var distinct={}
		for i in range(60):
			m.walk_phase=(float(i)+.1)/60
			var sample=Smooth.sample(m,"walk")
			check(same(sample.texture,bank[i]),"ordinary cel order "+str(i))
			var digest=bank[i].get_image().get_data().hex_encode().md5_text()
			check(digest==str(proof.frames[i].pixel_md5),"RIFE candidate pixels "+str(i))
			check(ghost(bank[i].get_image())==int(proof.frames[i].interior_translucent),"recorded ghost metric "+str(i))
			distinct[digest]=true
			check(is_zero_approx(sample.root_offset.x) and absf(sample.root_offset.y*runtime_scale)<=bob_limit,"whole-sprite vertical bob only; no horizontal correction")
			check(sample.root_offset.is_equal_approx(Smooth.frame_root_offset(5,"baby" if age==0 else "adult",i)),"recorded support registration")
			if proof.frames[i].held:
				check(same(bank[i],bank[int(proof.frames[i].hold_source)]),"exact neighbor hold "+str(i))
				check(proof.raw_leg_metrics[i].screen_suspect,"reviewed ghost detected before hold")
		check(distinct.size()>4,"interpolated whole poses")
		var stride=m.smooth_walk_cycle.stride_length(m,spec)
		check(stride>0,"positive fitted stride")
		m.phase="wander";m.bounds=Rect2(0,0,10000,10000)
		for facing in [-1,1]:
			m.smooth_walk_cycle.reset();m.walk_phase=0;m.feet=Vector2(500,500);m.target=m.feet+Vector2(stride*3*facing,0)
			var previous=m.feet.x
			for tick in range(1500):
				m.smooth_walk_cycle.advance(m,1.0/120.0,spec,1.0)
				if m.smooth_walk_cycle.active:
					var at=mini(59,int(m.walk_phase*60))
					var expected=m.smooth_walk_cycle.origin.lerp(m.smooth_walk_cycle.destination,float(spec.travel_curve[at]))
					check(m.feet.distance_to(expected)<.001,"exact cel table including measured reversals")
				previous=m.feet.x
				if m.smooth_walk_cycle.arrived(m,spec):break
			check(m.smooth_walk_cycle.arrived(m,spec) and is_zero_approx(m.travel_speed),"settled stop")
			check(is_zero_approx(m.walk_phase),"stop on contact cel0")
		# Steady-state cycle speed and contact plateaus, using actual motion.
		m.smooth_walk_cycle.reset();m.smooth_walk_cycle.beginning=false;m.walk_phase=0
		m.feet=Vector2(500,500);m.target=m.feet+Vector2(stride*10,0)
		var origin=m.feet;var period=float(spec.cycle_seconds)
		for tick in range(600):
			var old_phase=m.walk_phase;var old_position=m.feet
			m.smooth_walk_cycle.advance(m,period/600.0,spec,1.0)
			if int(old_phase*60)==int(m.walk_phase*60):check(m.feet.distance_to(old_position)<.001,"held cel keeps planted foot fixed")
		if m.smooth_walk_cycle.active and m.walk_phase>.99999:
			m.smooth_walk_cycle.advance(m,maxf(0.0,m.smooth_walk_cycle.cycle_seconds-m.smooth_walk_cycle.age)+1e-8,spec,1.0)
		check(abs(m.feet.distance_to(origin)/period-expected_speed)<.01,"observed cycle mean speed")
		# Retarget during every cel; no terminal stop in a lifted pose.
		for requested_cel in range(60):
			m.smooth_walk_cycle.reset();m.walk_phase=0;m.feet=Vector2(500,500);m.target=m.feet+Vector2(stride*4,0)
			for tick in range(600):
				m.smooth_walk_cycle.advance(m,1.0/240.0,spec,1.0)
				if int(m.walk_phase*60)>=requested_cel:break
			m.target=m.feet
			for tick in range(ceili(float(spec.cycle_seconds)*240.0*3.0)):
				m.smooth_walk_cycle.advance(m,1.0/240.0,spec,1.0)
				if m.smooth_walk_cycle.arrived(m,spec):break
			check(m.smooth_walk_cycle.arrived(m,spec) and is_zero_approx(m.walk_phase),"retarget contact stop "+str(requested_cel))
			check(Smooth.sample(m,"walk").root_offset.is_equal_approx(Smooth.frame_root_offset(5,"baby" if age==0 else "adult",0)),"terminal contact registration")

	for f in failures:printerr("FENNEC_FAIL ",f)
	print("FENNEC_ROUTING ","PASS" if failures.is_empty() else "FAIL"," checks=",checks," unique_inspected_cels=",unique.size()," failures=",failures.size())
	quit(0 if failures.is_empty() else 1)
