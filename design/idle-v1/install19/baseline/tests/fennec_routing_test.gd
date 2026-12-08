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
		if not unique.has(hash): check(ghost(tex.get_image())<=20,"ghost threshold");unique[hash]=true
	check(same(Smooth.frames(5,"adult")[0],idle),"legs cel0 exact master idle")
	var hop_proof=JSON.parse_string(FileAccess.get_file_as_string("res://assets/fennec-v1/hop.json"))
	var jump_unique={}
	for texture in F.frames("jump"):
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
		for kind in ["surprised","happy","angry","sleepy"]:check(same(preload("res://scripts/emotion_art.gd").texture(5,"adult",kind),idle),"emotion")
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
		check(is_equal_approx(float(spec.cycle_seconds),.8),"authored1.2 / shared1.5 =0.8s")
		check(not spec.has("walk_entry_frame") and not spec.has("runtime_cycle_seconds"),"no stride overrides")
		check(str(spec.gait)=="hop_trot" and bool(spec.authored_gait_timing),"explicit hop gait")
		check(not bool(spec.weak_squash_stretch) and str(spec.pose_source)=="varco_hop","puppet and runtime squash disabled")
		var stride=m.smooth_walk_cycle.stride_length(m,spec)
		var distinct={}
		for i in range(60):
			m.walk_phase=(float(i)+.1)/60
			check(same(Smooth.sample(m,"walk").texture,bank[i]),"ordinary cel order")
			distinct[bank[i].get_image().get_data().hex_encode().md5_text()]=true
			var proof=JSON.parse_string(FileAccess.get_file_as_string("res://assets/fennec-v1/hop.json"))
			check(bank[i].get_image().get_data().hex_encode().md5_text()==str(proof.frame_hashes[i]),"verified Varco whole pose "+str(i))
			check(proof.provenance[i].kind=="key","hard cut only")
			check(float(proof.eye_midpoint_x_spread)<=1.0,"eye midpoint x aligned")
			var local=i%30
			var expected="land" if local<7 or local>=26 else ("stretch" if local<10 else "air")
			check(str(proof.provenance[i].key)==expected,"4/3 fallback/3/16/4 timing")
			var age_key="baby" if age==0 else "adult"
			var y=float(proof.scores[i].eye_mid[1])+float(spec.root_offsets[i][1])
			var next=(i+1)%60
			var next_y=float(proof.scores[next].eye_mid[1])+float(spec.root_offsets[next][1])
			check(abs(next_y-y)*81.84/197.0*m.growth_scale<=4.001,"eye continuity <=4px")
			check(abs(float(proof.measurements[age_key].air_eye_above_stretch_px)-3)<.001,"air eye apex3px")
			check(int(proof.scores[i].ghost)==0 and int(proof.scores[i].eye_components)==2,"strict clean cel")
			check(abs(float(proof.scores[i].eye_distance)-41.0)<1.25,"constant head scale")
			if proof.provenance[i].kind=="key":check(proof.frame_hashes[i]==proof.key_hashes[proof.provenance[i].key],"unaltered approved key")

			var grounded=i%30<=3 or i%30==7 or i%30==29
			check(is_zero_approx(float(spec.root_offsets[i][1])) if grounded else float(spec.root_offsets[i][1])<0,"contact/air root")
			if grounded:
				check(is_zero_approx(float(spec.root_offsets[i][0])),"no foot-driven head x shift")
				check(is_equal_approx(float(spec.travel_curve[i]),float(spec.travel_curve[i+1])),"zero contact travel")

		check(same(bank[0],idle),"first contact exact idle")

		check(distinct.size()==3,"exactly three walk poses")
		m.smooth_walk_cycle.reset();m.walk_phase=0
		m.phase="wander";m.feet=Vector2(500,500);m.bounds=Rect2(0,0,10000,10000);m.target=Vector2(900,500);var last_index=-1;var last_position=m.feet;var last_phase=0.0
		for tick in range(360):
			m.smooth_walk_cycle.advance(m,1.0/120.0,spec,1.0);var index=mini(59,int(m.walk_phase*60))
			if index==last_index and m.walk_phase>last_phase:
				check(m.feet.distance_to(last_position)<stride/float(spec.cycle_seconds)/120.0*3.0,"phase-coupled airborne travel bound")
				if index%30<=7 or index%30>=26:check(m.feet.distance_to(last_position)<.0001,"contact foot world lock")
			last_index=index;last_position=m.feet;last_phase=m.walk_phase
		m.smooth_walk_cycle.reset();m.walk_phase=0;m.target=m.feet+Vector2(stride,0)
		var previous_x=m.feet.x
		for tick in range(240):
			m.smooth_walk_cycle.advance(m,1.0/120.0,spec,1.0)
			check(m.feet.x>=previous_x-.0001,"start/stop monotonic")
			previous_x=m.feet.x
			if m.smooth_walk_cycle.arrived(m,spec): break
		check(m.smooth_walk_cycle.arrived(m,spec) and is_zero_approx(m.travel_speed),"eased stop completed")
		check(same(Smooth.sample(m,"walk").texture,bank[0]),"stop ends on ordinary cel0")
		check(same(Smooth.sample(m,"idle").texture,idle),"idle remains original, no jump changes")
		check(stride/float(spec.cycle_seconds)>=21.99 and stride/float(spec.cycle_seconds)<=28.01,"adult/baby mean speed22..28")
		# Retarget at every authored cel, including both airborne arcs. Never stop midair.
		for requested_cel in range(60):
			m.smooth_walk_cycle.reset();m.feet=Vector2(500,500);m.target=m.feet+Vector2(stride*4,0);m.walk_phase=0
			for tick in range(240):
				m.smooth_walk_cycle.advance(m,1.0/240.0,spec,1.0)
				if int(m.walk_phase*60)>=requested_cel:break
			m.target=m.feet
			for tick in range(720):
				m.smooth_walk_cycle.advance(m,1.0/240.0,spec,1.0)
				if m.smooth_walk_cycle.arrived(m,spec):break
			check(m.smooth_walk_cycle.arrived(m,spec) and is_zero_approx(m.walk_phase),"retarget lands cel0 "+str(requested_cel))
			check(Smooth.sample(m,"walk").root_offset==Vector2.ZERO,"never stops airborne")

	for f in failures:printerr("FENNEC_FAIL ",f)
	print("FENNEC_ROUTING ","PASS" if failures.is_empty() else "FAIL"," checks=",checks," unique_clean_cels=",unique.size()," failures=",failures.size())
	quit(0 if failures.is_empty() else 1)
