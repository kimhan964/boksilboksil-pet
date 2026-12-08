extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Requests=preload("res://scripts/pet_requests.gd")
class FastView extends View:
	func prewarm_current_art():pass
var checks=0
var failures=[]
var rewards=0
func check(ok,label):
	checks+=1
	if not ok:failures.append(label)
func _initialize():call_deferred("run")
func tick(p,dt):
	p.requests.before(p,dt);p.motion.advance(dt);p.player_interaction.sync_carry_clock(p.motion);p.player_interaction.advance(p.motion,dt);p.requests.advance(p,dt)
func reset(p):
	p.requests.cancel(p);p.requests=Requests.new();p.motion.cancel_play();p.motion.autonomy=false;p.motion.resting=false;p.motion.satiety=100;p.motion.hydration=100;p.motion.energy=100;p.motion.affection=10;p.motion.feet=Vector2(128,190);p.motion.target=p.motion.feet;p.motion.bounds=Rect2(0,0,1000,800);p.motion.cooldown=0;p.player_interaction=preload("res://scripts/player_interaction.gd").new();p.dragging=false
	p.requests.cursor(p,Vector2(128,100),0);tick(p,0)
func rub(p,seconds,hz):
	var origin=Vector2(128,100);p.begin_pointer(origin)
	for n in range(int(seconds*hz)):
		p.move_pointer(origin+Vector2(sin(n*TAU/hz*2)*12,0),1.0/hz);tick(p,1.0/hz)
func run():
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	ProjectSettings.set_setting("commerce/enabled",false)
	var p=Pet.new();p.menu=PopupMenu.new();p.view=FastView.new();p.view.motion=p.motion;root.add_child(p.view)
	p.state=preload("res://scripts/pet_state.gd").new();p.state.save_path="user://request21-isolated.json"
	p.motion.bonded.connect(func():rewards+=1)
	for value in [null,123,"broken",{},[]]:check(Requests.sanitize(value)=="normal","bad frequency")
	for s in range(16):
		for growth in [0,2]:
			p.motion.species=s;p.motion.growth_stage=growth;p.view.refresh()
			for hz in [30,60,144]:
				reset(p);var r=p.requests
				check(r.start(p,"pet"),"pet start")
				rub(p,1.4,hz);check(r.successes==1,"pet satisfied %d/%d/%d"%[s,growth,hz]);p.release_pointer()
				reset(p);r=p.requests;check(r.start(p,"hug"),"hug start")
				p.begin_pointer(Vector2(128,100));p.move_pointer(Vector2(128,20),.1)
				check(p.dragging and r.comfort_left==8,"hug pickup")
				for n in range(7*hz):tick(p,1.0/hz);check(not p.motion.is_struggling(),"protected hold")
				p.release_pointer();check(p.motion.phase!="drop" and p.motion.phase!="dizzy","soft set down")
				reset(p);r=p.requests;r.start(p,"five");p.begin_pointer(Vector2(128,100));p.move_pointer(Vector2(128,100),.05);p.release_pointer();check(r.successes==1,"five click")
				reset(p);r=p.requests;r.start(p,"watch")
				var pt=p.view.visible_pet_bounds().get_center()+p.view.position+Vector2(p.position)
				for n in range(2*hz):r.cursor(p,pt,1.0/hz)
				check(r.successes==1,"watch two seconds")
				reset(p);r=p.requests;r.start(p,"peace");rub(p,.5,hz);check(r.successes==1,"peace stroke");p.release_pointer()
				reset(p);r=p.requests;rub(p,1.8,hz);p.release_pointer();tick(p,.01);check(r.kind=="more","reactive more");rub(p,.5,hz);check(r.successes==1,"more satisfied");p.release_pointer()
			reset(p)
			for setting in ["often","normal","rare","off"]:
				p.state.request_frequency=setting;var limits=p.requests.interval(p)
				check(limits.x>0 and limits.y>=limits.x,"frequency interval")
				if setting=="off":check(not p.requests.start(p,"pet") and not p.requests.start(p,"peace"),"off blocks active and peace")
			p.state.request_frequency="normal"
	reset(p)
	for phase in ["eat","drink","doze","rest","prop_use","home_use","ball_ready","drop","dizzy"]:
		p.motion.phase=phase;check(not p.requests.start(p,"pet"),"blocked "+phase)
	reset(p);p.motion.satiety=10;check(not p.requests.start(p,"pet"),"needs priority")
	reset(p);var r=p.requests
	for n in range(2):r.start(p,"watch");r.stage="wait";r.age=r.wait_limit;tick(p,.01)
	check(r.rest_until-r.clock>=899.9,"two ignores rest")
	reset(p);r=p.requests;r.start(p,"peace");r.age=19.99;tick(p,.02);check(r.kind=="" and r.last_result=="ignored","peace timeout")
	reset(p);r=p.requests;r.start(p,"hug");p.begin_pointer(Vector2(128,100));p.move_pointer(Vector2(128,0),.1)
	for n in range(480):tick(p,1.0/60)
	check(p.motion.carry_elapsed<.04 and not p.motion.is_struggling(),"eight seconds fresh clock")
	for n in range(121):tick(p,1.0/60)
	check(p.motion.is_struggling(),"struggle restarted after protection")
	p.release_pointer()
	reset(p);rewards=0;r=p.requests;r.start(p,"five");p.begin_pointer(Vector2(128,100));p.release_pointer();p.begin_pointer(Vector2(128,100));p.release_pointer();check(rewards==1,"no duplicate rewards")
	revision_checks(p)
	print("REQUEST21_TEST checks=",checks," failures=",failures.size())
	for f in failures:push_error(f)
	p.view.free();p.menu.free();p.free();quit(0 if failures.is_empty() else 1)

func revision_checks(p):
	# Explicit release ordering: fulfillment -> original pet()/bonded -> display.
	for request in ["pet","more","hug","five","watch","peace"]:
		reset(p);var r=p.requests;r.start(p,request)
		if request in ["pet","more","peace"]:
			rub(p,1.4,60);p.release_pointer()
		elif request=="hug":p.begin_pointer(Vector2(128,100));p.move_pointer(Vector2(128,0),.1)
		elif request=="five":p.begin_pointer(Vector2(128,100));p.release_pointer()
		else:
			var point=p.view.visible_pet_bounds().get_center()+p.view.position+Vector2(p.position)
			for n in range(120):r.cursor(p,point,1.0/60)
		check(r.successes==1,"revision actual fulfillment "+request)
		check(r.success_words(p.motion) in Requests.SUCCESS[request],"success bubble "+request)
		check(p.motion.voice_text==r.success_phrase and p.motion.reaction_words==r.success_phrase,"success both words "+request)
		if p.dragging:p.release_pointer()
		# A new unrelated click removes the display override; cooldown/reward still original.
		p.player_interaction.clicks.clear();p.player_interaction.previous_click=-100;p.player_interaction.paired_at=-100
		p.motion.cooldown=0;p.begin_pointer(Vector2(128,100));p.release_pointer()
		check(r.success_words(p.motion)=="","ordinary click no overlay")
		check(p.motion.reaction_context=="pet","ordinary click original context")
	var saved_view=p.view;p.view=null
	for species in range(16):
		for growth in [0,2]:
			p.motion.species=species;p.motion.growth_stage=growth
			for request in Requests.WORDS:
				reset(p);var r=p.requests;var prompts={};var successes_seen={}
				p.motion.rng.seed=species*91+growth+50
				var options=r.prompt_words(p.motion,request)
				check(options.size()>=2 and options.size()<=3,"prompt list size")
				for n in range(32):
					r.kind=request;r.prompt(p);prompts[r.last_phrase]=true
					check(r.last_phrase in options,"prompt range")
					r.finish(p,true);successes_seen[r.success_phrase]=true
					check(r.success_phrase in Requests.SUCCESS[request],"success range")
				check(prompts.size()==options.size() and successes_seen.size()==2,"random covers choices")
	p.view=saved_view
	for hz in [30,60,144]:
		reset(p);p.requests.start(p,"pet");rub(p,1.4,hz)
		var r=p.requests;var i=p.player_interaction
		check(r.deep_until>r.clock,"deep 1.2 second deadline")
		for n in range(int(.55*hz)):p.move_pointer(i.last_point,1.0/hz);tick(p,1.0/hz)
		check(absf(i.lean)>.063,"deep held through stopped hand")
		var remaining=r.deep_until-r.clock-.001
		p.move_pointer(i.last_point,remaining);tick(p,remaining)
		check(absf(r.deep_target(p.motion,i))==.065,"deep before 1.2 boundary")
		p.move_pointer(i.last_point,.002);tick(p,.002)
		check(r.deep_target(p.motion,i)==0,"deep stops after 1.2 without motion")
		p.release_pointer();check(not r.deep_press,"release clears deep")
		# Isolate spring recovery from the separate, intentionally reactive more request.
		r.more_until=0
		i.gaze=0
		for n in range(hz):tick(p,1.0/hz)
		check(i.lean==0,"deep exact recovery")
		reset(p);p.requests.start(p,"pet");rub(p,3.0,hz)
		check(absf(p.requests.deep_target(p.motion,p.player_interaction))==.065,"continued stroke keeps deep target");p.release_pointer()
	# Time-scaled travel must equal unchanged travel advanced for .75 elapsed time,
	# including the gait phase (not merely a smaller final position).
	for species in range(16):
		for growth in [0,2]:
			for hz in [30,60,144]:
				var a=preload("res://scripts/desktop_pet_motion.gd").new()
				var b=preload("res://scripts/desktop_pet_motion.gd").new()
				var r=Requests.new();r.kind="pet";r.stage="approach";a.set_meta("requests21",r)
				for m in [a,b]:
					m.species=species;m.growth_stage=growth;m.growth_scale=.65 if growth==0 else 1.0;m.feet=Vector2(128,190);m.target=Vector2(1000,190);m.visit_id="request21";m.phase="visit";m.smooth_walk_enabled=species>0;m.rabbit_pilot=species==0
				var rate=.75 if species in [6,11,14,13] else 1.0
				check(r.travel_scale(a)==rate,"species request speed")
				for n in range(hz):a.advance_travel(1.0/hz);b.advance_travel(rate/hz)
				check(a.feet.distance_to(b.feet)<.001 and absf(a.walk_phase-b.walk_phase)<.0001,"distance and gait clock")
				a.visit_id="ordinary";check(r.travel_scale(a)==1.0,"ordinary travel unmodified")
