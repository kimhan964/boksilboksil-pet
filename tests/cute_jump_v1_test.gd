extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Jump=preload("res://scripts/jump_gait.gd")
const Catalog=preload("res://scripts/animal_catalog.gd")
var failures=[]
var checks=0
func check(ok: bool,label: String) -> void:
	checks+=1
	if not ok and failures.size()<40: failures.append(label)
func _initialize() -> void:
	if not preload("res://tests/pack_fixture.gd").mount(): quit(1);return
	for species in range(16):
		for baby in [false,true]: run_case(species,baby)
	for failure in failures: printerr("CUTE_JUMP_FAIL ",failure)
	print("CUTE_JUMP ","PASS" if failures.is_empty() else "FAIL"," banks=32 checks=",checks," failures=",failures.size())
	quit(0 if failures.is_empty() else 1)
func run_case(species: int,baby: bool) -> void:
	var m=Motion.new()
	m.species=species;m.growth_stage=0 if baby else 2;m.growth_scale=.93 if baby else 1.0
	m.rabbit_pilot=species==0;m.smooth_walk_enabled=species>0;m.autonomy=false
	m.phase="idle";m.elapsed=0
	var view=View.new();view.motion=m;view.sprite=Sprite2D.new();view.sprite.centered=false;view.add_child(view.sprite)
	view.sprite.material=ShaderMaterial.new();view.sprite.material.shader=preload("res://scripts/animal_blend.gdshader")
	view.show_generated_species()
	var idle=view.sprite.texture.get_image()
	var base_scale=view.sprite.scale
	var base_position=view.sprite.position
	var ground=base_position.y+Jump.bottom(idle)*base_scale.y
	var label="%d/%s"%[species,baby]
	if not baby:
		var used=opaque_size(idle)*base_scale.abs()
		check(used.x<=80.01 and used.y<=84.01,label+" adult opaque idle cap")
		print("CUTE_SIZE ",Catalog.IDS[species]," normalization=",Catalog.size_normalization(species)," idle=",used)
	check(Catalog.visual_height(species)<110*Catalog.HEIGHTS[species],label+" smaller")
	check(is_equal_approx(Catalog.interaction_offset(species,m.growth_scale),42*Catalog.size_ratio(species,m.growth_scale)),label+" reach")
	m.phase="signature"
	var bottoms={}
	for tick in range(181):
		m.elapsed=float(tick)*.01
		view.show_generated_species()
		var texture=view.sprite.texture
		var key=texture.get_instance_id()
		if not bottoms.has(key): bottoms[key]=Jump.bottom(texture.get_image())
		var bottom=view.sprite.position.y+float(bottoms[key])*view.sprite.scale.y
		var lift=Jump.lift(m.elapsed,species,m.growth_scale)
		check(view.sprite.scale.is_equal_approx(base_scale),label+" fixed scale "+str(tick))
		check(absf(bottom-(ground-lift))<.01,label+" registered ground "+str(tick))
		check(is_finite(bottom) and lift>=0,label+" finite")
		var t=Jump.local_time(m.elapsed)
		if t<=Jump.TAKEOFF or t>=Jump.LAND: check(is_zero_approx(lift),label+" grounded")
		else:
			var u=(t-Jump.TAKEOFF)/Jump.FLIGHT
			var apex=14*Catalog.visual_height(species)*m.growth_scale/Catalog.visual_height(5)
			check(is_equal_approx(lift,4*apex*u*(1-u)),label+" parabola")
		if tick>0:
			var moved=Jump.travel(m.elapsed,2)-Jump.travel(m.elapsed-.01,2)
			check(moved>=-.000001,label+" horizontal monotonic")
			if t>.02 and (t<Jump.TAKEOFF or t>Jump.LAND+.01): check(absf(moved)<.00001,label+" grounded horizontal")
	check(view.sprite.texture.get_image().get_data()==idle.get_data(),label+" exact idle endpoint")
	check(view.sprite.position.is_equal_approx(base_position),label+" no end snap")
	check(not FileAccess.get_file_as_string("res://scripts/jump_gait.gd").contains("func recovery_image"),label+" no runtime alpha cross-dissolve")
	var settle=Jump.settle_reports.get(str(species)+"/"+("baby" if baby else "adult"),{})
	check(settle.get("loaded",false),label+" settle atlas loaded and endpoint signature matched")
	check(settle.get("mode","") in ["rife","hard_cut"],label+" no alpha dissolve mode")
	check(int(settle.get("count",0))==4,label+" four baked settle cels")
	if settle.get("mode","")=="hard_cut":
		check(not settle.get("fallback_reason",[]).is_empty(),label+" fallback documented")
		check(int(settle.get("fallback_cel",-1)) in [13,14],label+" authored recovery fallback")
	for i in range(4): check(Jump.cel(.66+.03*i+.001)==13+i,label+" settle cel clock")
	for hold in [.781,.839,.899]: check(Jump.cel(hold)==16,label+" final120ms idle hold")
	# Check the actual final exposed cel, not just elapsed==cycle (which wraps to cel0).
	for ending in [.809,.839,.899,1.799]:
		m.elapsed=ending;view.show_generated_species()
		var diff=silhouette_diff(view.sprite.texture.get_image(),idle)
		check(diff<.02,label+" last recovery silhouette <2% "+str(ending))
		if ending==.899:
			print("JUMP_END_DIFF ",label," ",diff)
			check(view.sprite.texture.get_image().get_data()==idle.get_data(),label+" last cel exact RGBA idle")
			check(view.sprite.position.is_equal_approx(base_position),label+" last cel exact anchor")
	m.habit_start=Vector2(200,500);m.habit_target=Vector2(250,500);m.elapsed=1.8;m.advance_habit()
	check(m.phase=="idle" and m.elapsed==0 and m.feet==m.habit_target,label+" signature complete")
	m.start_playful();check(is_equal_approx(m.action_left,2.7),label+" playful whole cycles")
	m.cancel_play();m.bounds=Rect2(0,0,1000,1000);m.feet=Vector2(500,500);m.target=m.feet
	m.phase="visit";m.visit_action="playful";m.visit_id="home_play";m.visit_reward=false
	m.advance(.01)
	check(m.phase=="playful" and is_equal_approx(m.action_left,2.7),label+" visit playful whole cycles")
	m.elapsed=2.699;m.action_left=.001;m.advance(.002)
	check(m.phase=="idle" and m.elapsed==0,label+" playful completion at idle")
	view.free()


func opaque_size(image: Image) -> Vector2:
	var left=image.get_width();var top=image.get_height();var right=-1;var low=-1
	for y in range(image.get_height()):
		for x in range(image.get_width()):
			if image.get_pixel(x,y).a>=.5:
				left=mini(left,x);right=maxi(right,x);top=mini(top,y);low=maxi(low,y)
	return Vector2(right-left+1,low-top+1)

func silhouette_diff(a: Image,b: Image) -> float:
	var union_count=0;var different=0
	for y in range(256):
		for x in range(256):
			var aa=a.get_pixel(x,y).a>=.5;var bb=b.get_pixel(x,y).a>=.5
			if aa or bb: union_count+=1
			if aa!=bb: different+=1
	return float(different)/maxi(1,union_count)
