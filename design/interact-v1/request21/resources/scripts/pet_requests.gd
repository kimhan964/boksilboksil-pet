extends RefCounted
## Transient requests. Only request_frequency is serialized by PetState.
const FREQUENCIES=["often","normal","rare","off"]
const SWEET_SPECIES=[9,0,10,5]
const ALOOF_SPECIES=[8,7,12]
const SLOW_SPECIES=[6,11,14,13]
const ALLOWED_PHASES=["idle","look","pet","react","wander","chase","return","greet","wave","visit"]
const INTERVALS={"often":Vector2(90,180),"normal":Vector2(180,360),"rare":Vector2(480,900),"off":Vector2(INF,INF)}
const LABELS=["자주","보통","가끔","끄기"]
const WORDS={"pet":["쓰다듬어 줘~","여기 만져 줘!","손길이 좋아~"],"more":["조금만 더~","벌써 끝이야?","한 번만 더!"],"hug":["안아 줘~","품에 쏙!","올려 줘!"],"five":["하이파이브!","손 맞대자~","짝! 해 줘"],"watch":["나 좀 봐~","여기 있어!","빤히…"],"peace":["이제 괜찮아…","우리 화해할까?","슬쩍…"]}
const SUCCESS={"pet":["헤헤 좋아~","포근해~"],"more":["행복해~","최고야!"],"hug":["포근해~","따뜻해~"],"five":["짝!","나이스!"],"watch":["헤헤…","봐줘서 좋아"],"peace":["화해!","이제 괜찮아"]}
const SHY={"pet":["저기… 쓰다듬어 줄래?","살짝만 만져 줘…"],"more":["조금 더… 괜찮아?","한 번만 더…"],"hug":["살짝 안아 줄래?","품에 가도 돼…?"],"five":["손… 맞대 볼까?","작게 짝…!"],"watch":["저기… 나 여기 있어","잠깐 봐 줄래…?"],"peace":["우리… 화해할까?","이젠 괜찮아…"]}
const ALOOF={"pet":["…만져도 돼","조금은 쓰다듬어 줘"],"more":["…조금만 더","벌써 가려고?"],"hug":["잠깐 안아도 돼","…품 좀 빌릴게"],"five":["손, 맞대 볼까?","…짝 해 줘"],"watch":["…여기 보고 있어","나 좀 봐도 돼"],"peace":["…이제 괜찮아","화해해도 돼"]}
var success_phrase=""
var success_until=0.0
var success_press=false
var deep_press=false
var deep_until=0.0
var deep_direction=1.0
var kind=""
var stage=""
var age=0.0
var clock=0.0
var next_at=0.0
var initialized=false
var attention_pending=false
var cursor_point=Vector2.ZERO
var cursor_valid=false
var moved_at=-100.0
var wait_limit=12.0
var repeated=false
var ignored=0
var rest_until=0.0
var stroke_total=0.0
var hover_total=0.0
var more_count=0
var more_until=0.0
var more_cooldown=0.0
var sulk_seen=false
var peace_pending=false
var comfort_left=0.0
var comfort_elapsed=0.0
var away=1.0
var last_result=""
var successes=0
var prompts=0
var saved_target=Vector2.ZERO
var was_autonomy=false
var last_phrase=""
var hand_indices={}

static func sanitize(value) -> String:
	return value if value is String and value in FREQUENCIES else "normal"
func frequency(p) -> String:
	return sanitize(p.state.request_frequency) if p.state else "normal"
func personality(m) -> String:
	if m.species in SWEET_SPECIES:return "sweet"
	if m.species in ALOOF_SPECIES:return "aloof"
	if m.species in SLOW_SPECIES:return "slow"
	return "shy" if m.species==3 else "playful"
func interval(p) -> Vector2:
	var base=INTERVALS[frequency(p)]
	var factor=(1.3 if personality(p.motion)=="sweet" else 1.0)*(1.25 if p.motion.growth_stage==0 else 1.0)
	return base/factor
func schedule(p) -> void:
	var limits=interval(p)
	next_at=INF if is_inf(limits.x) else clock+p.motion.rng.randf_range(limits.x,limits.y)
func blocked(p,allow_pointer=false) -> bool:
	var m=p.motion
	return (p.menu!=null and p.menu.visible) or p.decorating or p.feeding or p.ball_dragging or m.ball_visible or m.resting or m.carried or (m.held and not allow_pointer) or m.prop_dragging or m.personality_active or not m.social_kind.is_empty() or not m.silly_kind.is_empty() or m.visit_id.begins_with("home_") or m.phase not in ALLOWED_PHASES or (m.phase=="visit" and m.visit_id!="request21")
func needy(m) -> bool:
	return m.satiety<48 or m.hydration<45 or m.energy<35
func active_allowed(p) -> bool:
	return frequency(p)!="off" and clock>=rest_until and cursor_valid and clock-moved_at<60 and not blocked(p) and not needy(p.motion)
func start(p,request: String) -> bool:
	if not kind.is_empty() or blocked(p) or needy(p.motion):return false
	if request in ["pet","hug","five","watch"] and not active_allowed(p):return false
	if request=="hug" and p.motion.affection<6:return false
	if request=="five" and p.motion.affection<3:return false
	if request=="peace" and frequency(p)=="off":return false
	kind=request;stage="notice";age=0;stroke_total=0;hover_total=0;repeated=false;last_result=""
	p.motion.context_reactions.clear()
	saved_target=p.motion.target;was_autonomy=p.motion.autonomy
	var style=personality(p.motion)
	wait_limit=(16.0 if style=="slow" else (8.0 if style=="sweet" else 12.0))*(.8 if p.motion.growth_stage==0 else 1.0)
	if kind=="more":wait_limit=4;stage="wait";prompt(p)
	if kind=="peace":wait_limit=20;stage="wait";away=-signf(cursor_point.x-p.motion.feet.x);prompt(p)
	p.motion.autonomy=false
	return true
func cancel(p) -> void:
	if kind.is_empty():return
	if p.motion.visit_id=="request21":p.motion.cancel_play()
	p.motion.autonomy=was_autonomy
	kind="";stage="";age=0
	p.player_interaction.gaze=0
	schedule(p)
func finish(p,ok: bool) -> void:
	var completed=kind
	if completed.is_empty():return
	if ok:
		ignored=0;successes+=1;last_result="fulfilled"
		success_phrase=SUCCESS[completed][p.motion.rng.randi_range(0,SUCCESS[completed].size()-1)]
		success_until=clock+1.8;success_press=p.motion.pointer_grab
		if completed=="pet":
			deep_press=true;deep_until=clock+1.2
			deep_direction=p.player_interaction.direction if p.player_interaction.direction!=0 else p.motion.facing
		# Visual response only. The original input pet()/bonded cooldown owns rewards.
		if not p.motion.carried:p.motion.react("happy",1.8)
		p.player_interaction.pulse_at=p.player_interaction.clock;p.player_interaction.pulse_size=.04
		burst(p,10)
	else:
		last_result="ignored"
		if completed in ["pet","hug","five","watch"]:
			ignored+=1
			if ignored>=2:rest_until=clock+900;ignored=0
		if personality(p.motion)=="aloof":p.motion.facing=-signf(cursor_point.x-p.motion.feet.x)
	cancel(p)
	if ok:display_success(p)
func display_success(p) -> void:
	if success_phrase.is_empty():return
	p.motion.voice_text=success_phrase;p.motion.voice_left=maxf(0,success_until-clock)
	p.motion.reaction_words=success_phrase
func success_words(m) -> String:
	return success_phrase if not success_phrase.is_empty() and clock<success_until and not m.is_struggling() and m.phase not in ["drop","dizzy"] else ""
func after_release(p) -> void:
	deep_press=false
	if not success_press:return
	success_press=false;success_until=clock+1.8
	if not p.motion.carried and p.motion.phase not in ["drop","dizzy"]:
		p.motion.react("happy",1.8)
	display_success(p)
func deep_target(m,i) -> float:
	if not deep_press or not m.pointer_grab or not m.held or not i.allowed(m):return 0.0
	if clock>=deep_until and (not i.stroke or i.clock-i.movement_at>.12):return 0.0
	return (i.direction if i.direction!=0 else deep_direction)*.065
func travel_scale(m) -> float:
	return .75 if stage=="approach" and not kind.is_empty() and m.visit_id=="request21" and personality(m)=="slow" else 1.0
func prompt_words(m,request: String) -> Array:
	return ALOOF[request] if personality(m)=="aloof" else SHY[request] if personality(m)=="shy" else WORDS[request]
func burst(p,count: int) -> void:
	if p.view:p.view.dizzy_effects.burst("heart",Vector2(128,100),count)
func prompt(p) -> void:
	var list=prompt_words(p.motion,kind)
	var index=p.motion.rng.randi_range(0,list.size()-1)
	last_phrase=list[index];p.motion.say(last_phrase);prompts+=1;burst(p,3)
	p.player_interaction.pulse_at=p.player_interaction.clock
	p.player_interaction.pulse_size=.018 if personality(p.motion) in ["slow","shy"] else .04
func approach_target(p) -> Vector2:
	var m=p.motion
	if personality(m)=="aloof" or kind in ["watch","more","peace"]:return m.feet
	var width=p.view.visible_pet_bounds().size.x if p.view else 100.0
	var direction=(cursor_point-m.feet).normalized()
	var destination=cursor_point-direction*width*(.6 if personality(m)=="sweet" else .9)
	if m.feet.distance_to(cursor_point)<=width*.9:return m.feet
	if personality(m)=="shy":destination=m.feet.lerp(destination,.5)
	return destination.clamp(m.bounds.position,m.bounds.end)
func cursor(p,point: Vector2,delta: float) -> void:
	if not cursor_valid or cursor_point.distance_to(point)>.5:moved_at=clock
	cursor_point=point;cursor_valid=true
	if kind=="watch" and not p.motion.held:
		var box=p.view.visible_pet_bounds()
		hover_total=hover_total+delta if box.has_point(point-Vector2(p.position)-p.view.position) else 0.0
		if hover_total>=2.0-0.00001:finish(p,true)
func pointer_begin(p) -> void:
	success_phrase="";success_until=0;success_press=false;deep_press=false
	if kind.is_empty():return
	# Stop our travel, preserving the requested response until input is classified.
	if p.motion.visit_id=="request21":p.motion.cancel_play()
func pointer_release(p) -> void:
	var i=p.player_interaction
	if not p.dragging and i.stroked_press and i.stroke_age>=1.5 and clock>=more_cooldown:
		more_until=clock+1.5
	if kind=="five" and not p.dragging and not i.stroked_press:finish(p,true)
	elif kind=="peace" and i.region=="head" and not p.dragging:finish(p,true)
	elif not kind.is_empty():cancel(p)
func pickup(p) -> void:
	if not p.dragging:return
	if kind=="hug":
		comfort_left=8;comfort_elapsed=0;p.motion.carry_elapsed=0;p.motion.carry_started_at=0
		finish(p,true)
	elif not kind.is_empty():cancel(p)
func soft_release(p) -> bool:
	if comfort_left<=0 or not p.dragging:return false
	var m=p.motion
	m.held=false;m.pointer_grab=false;m.carried=false;m.carry_elapsed=0;m.hold_release.clear()
	m.feet=m.feet.clamp(m.bounds.position,m.bounds.end);m.target=m.feet;m.phase="idle";m.rest_left=4
	m.context_reactions.queue("set_down")
	p.player_interaction.release(p,true);p.dragging=false;comfort_left=0
	after_release(p)
	return true
func before(p,delta: float) -> void:
	if not p.motion.has_meta("requests21") or p.motion.get_meta("requests21")!=self:p.motion.set_meta("requests21",self)
	if comfort_left>0:
		var protected_step=minf(delta,comfort_left)
		comfort_left=maxf(0,comfort_left-delta)
		comfort_elapsed+=delta
		# advance increments this once; negative pre-offset yields exact zero.
		p.motion.carry_elapsed=-protected_step
		p.motion.carry_started_at=0
		if int(comfort_elapsed/2)>int((comfort_elapsed-delta)/2):burst(p,3)
func advance(p,delta: float) -> void:
	clock+=delta
	var m=p.motion;var i=p.player_interaction
	if not initialized:initialized=true;schedule(p)
	if i.visual=="angry":sulk_seen=true
	elif sulk_seen:sulk_seen=false;peace_pending=true
	if kind.is_empty():
		if peace_pending:
			peace_pending=false
			start(p,"peace")
		elif more_until>clock and more_count<2 and clock>=more_cooldown:
			if start(p,"more"):
				more_until=0;more_count+=1
				if more_count>=2:more_cooldown=clock+60
		elif clock>=next_at and active_allowed(p):
			var options=["pet","watch"]
			if m.affection>=6:options.append("hug")
			if m.affection>=3:options.append("five")
			if personality(m)=="playful" and m.affection>=3:options.append("five")
			start(p,"pet" if attention_pending else options[m.rng.randi_range(0,options.size()-1)])
			attention_pending=false
		if more_count>=2 and clock>=more_cooldown:more_count=0
		return
	if blocked(p,true) or needy(m):cancel(p);return
	if m.pointer_grab:
		if i.stroke and i.clock-i.movement_at<=.12:
			stroke_total+=delta
			if (kind=="pet" and stroke_total>=1.0-.00001) or kind=="more" or (kind=="peace" and i.region=="head"):finish(p,true)
		return
	age+=delta
	var facing=signf(cursor_point.x-m.feet.x)
	if facing!=0:m.facing=facing
	if stage=="notice" and age>=.8:
		var destination=approach_target(p)
		if destination.distance_to(m.feet)>2:
			m.visit(destination,"look","request21",false);stage="approach";age=0
		else:stage="wait";age=0;prompt(p)
	elif stage=="approach":
		if m.feet.distance_to(m.target)<=3 or age>=8:
			m.cancel_play();stage="wait";age=0;prompt(p)
	elif stage=="wait":
		if age>=wait_limit:finish(p,false);return
		if age>=wait_limit*.5 and not repeated and kind not in ["more","peace"]:repeated=true;prompt(p)
		if kind in ["pet","more"]:i.lean=clampf(facing*.06+sin(age*2)*.005,-.065,.065);i.velocity=0
		if kind=="peace":m.facing=-away if fmod(age,2.5)<.35 else away
func action(m) -> String:
	if kind.is_empty() or m.pointer_grab or m.carried:return ""
	if stage=="approach":return ""
	if stage=="notice":return "look"
	return "wave" if kind in ["five","hug","watch"] else "pet" if kind in ["pet","more"] else "look"
func wave_index(m,fallback: int) -> int:
	if kind!="five" or stage!="wait" or m.pointer_grab:return fallback
	var art=preload("res://scripts/generated_species_art.gd")
	var stage_name=art.stage_name(m)
	# Value key avoids formatting/concatenation; stage_name remains authoritative.
	var key=Vector2i(m.species,0 if stage_name=="baby" else 1)
	if not hand_indices.has(key):
		var seq=art.frames(m.species,stage_name,"wave")
		var best=-1;var highest=INF
		for n in range(seq.size()):
			var sample=art.sample_frame(m.species,stage_name,"wave",n)
			if sample.has("hand") and sample.hand.y<highest:highest=sample.hand.y;best=n
		hand_indices[key]=best
	return fallback if hand_indices[key]<0 else hand_indices[key]
func install_menu(p) -> void:
	var sub=PopupMenu.new();sub.name="RequestFrequency"
	for n in range(4):sub.add_radio_check_item(LABELS[n],941+n)
	p.menu.add_child(sub);p.menu.add_submenu_item("요구 빈도","RequestFrequency",940)
	sub.id_pressed.connect(p.menu_action);refresh_menu(p)
func refresh_menu(p) -> void:
	var sub=p.menu.get_node_or_null("RequestFrequency")
	if sub:
		for n in range(4):sub.set_item_checked(n,FREQUENCIES[n]==frequency(p))
func menu_action(p,id: int) -> bool:
	if id<941 or id>944:return false
	if p.state:p.state.request_frequency=FREQUENCIES[id-941];p.state.save_game()
	cancel(p);schedule(p);refresh_menu(p);return true
