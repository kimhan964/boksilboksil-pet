extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Metrics=preload("res://scripts/texture_metrics.gd")
class FastView extends View:
	func prewarm_current_art():pass
var checks=0
var failures=[]
var traces={}
var output=""
func check(ok,label):
	checks+=1
	if not ok and failures.size()<100:failures.append(label)
func _initialize():call_deferred("run")
func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	var p=Pet.new();p.menu=PopupMenu.new();p.ball_window=Window.new();p.view=FastView.new();p.view.motion=p.motion;root.add_child(p.view)
	p.state=preload("res://scripts/pet_state.gd").new();p.state.save_path="user://dance23-unused.json"
	var m=p.motion;m.autonomy=false;m.affection=10;m.bounds=Rect2(0,0,1280,720);m.feet=Vector2(640,500);m.target=m.feet
	var reward=[0];m.bonded.connect(func():reward[0]+=1);m.activity_bonded.connect(func(_a):reward[0]+=1)
	for species in range(16):
		for growth in [0,2]:
			m.species=species;m.growth_stage=growth;m.growth_scale=.65 if growth==0 else 1.0
			for scenario in range(15):
				var hz=[30,60,144][scenario%3]
				var routine=scenario/3-1
				m.phase="idle";m.satiety=90;m.hydration=90;m.energy=90;m.facing=-1;m.outfit_style=1+species%3
				p.requests.next_at=INF;p.requests.initialized=true
				var seed=m.rng.state
				p.menu_action(950)
				m.dance_routine=routine
				check(m.phase=="dance","menu start %d/%d/%d"%[species,growth,hz])
				var key="%d/%d/%d"%[species,growth,routine];var samples=[]
				for frame in range(ceili(m.DANCE_SECONDS*hz)+1):
					m.advance(1.0/hz);p.view.refresh(1.0/hz)
					if m.phase!="dance":continue
					var pose=m.dance_pose();var used=Metrics.used_rect(p.view.sprite.texture)
					var foot=p.view.sprite.transform*Vector2(used.get_center().x,used.end.y)
					check(absf(foot.y-(190-pose.hop))<.001,"foot baseline")
					check(absf(pose.shear)<=.0698 and pose.squash>=0 and pose.squash<=.04 and pose.lift<=.04,"deformation limits")
					check(pose.hop>=0 and pose.hop<=(5.5 if growth==0 else 4.0),"small hop")
					check(m.feet==Vector2(640,500),"logical feet fixed")
					check(p.view.outfit_layer.view==p.view and p.view.outfit_layer.outfit_texture(species,"baby" if growth==0 else "adult",m.outfit_style,m.outfit_color)!=null,"outfit available")
					if (frame+1)%(hz/2)==0:
						var tr=p.view.sprite.transform;samples.append([tr.x.x,tr.x.y,tr.y.x,tr.y.y,tr.origin.x,tr.origin.y])
				check(m.phase=="idle" and m.facing==-1,"idle/facing restoration")
				check(m.rng.state==seed and reward[0]==0,"no rng or reward side effects")
				if hz==30:traces[key]=samples
				else:
					check(samples.size()==traces[key].size(),"sample counts")
					for i in range(mini(samples.size(),traces[key].size())):
						for j in range(6):check(absf(samples[i][j]-traces[key][i][j])<.003,"frame rate independence %s/%d/%d/%d"%[key,hz,i,j])
			# All four screen corners, every phrase and all three outfits.
			for corner in [Vector2(1,1),Vector2(1279,1),Vector2(1,719),Vector2(1279,719)]:
				for t in [.7,2.6,4.7,6.7]:
					m.feet=corner;m.start_dance(Rect2(0,0,1280,720));m.dance_age=t;p.view.refresh()
					var used=Metrics.used_rect(p.view.sprite.texture);var rect=p.view.sprite.transform*Rect2(used);rect.position+=m.feet-View.FEET
					check(Rect2(-.002,-.002,1280.004,720.004).encloses(rect),"screen bounds")
					var pose=m.dance_pose();var foot=p.view.sprite.transform*Vector2(used.get_center().x,used.end.y)
					check(absf(foot.y-(190-pose.hop+p.view.get_meta("dance23_fit").y))<.002,"edge foot compensation")
			m.stop_dance();m.feet=Vector2(640,500)
	# Every relevant policy guard, at the actual menu/automatic entry points.
	for flag in ["held","carried","resting","pointer_grab","prop_dragging","ball_visible","personality_active"]:
		m.set(flag,true);check(not p.begin_dance(),"blocked "+flag);m.set(flag,false)
	for flag in ["feeding","decorating","ball_dragging"]:
		p.set(flag,true);check(not p.begin_dance(),"blocked "+flag);p.set(flag,false)
	for phase in ["wander","visit","eat","drink","drop","dizzy","prop_use","home_use","react"]:
		m.phase=phase;check(not p.begin_dance(),"blocked phase "+phase)
	m.phase="idle"
	for need in ["satiety","hydration","energy"]:
		m.set(need,10);check(not p.begin_dance(),"need start "+need);m.set(need,90)
		check(p.begin_dance(),"start before need");m.set(need,10);p.dance_priority();check(m.phase=="idle","need interrupts");m.set(need,90)
	p.requests.kind="pet";check(not p.begin_dance(),"request blocks");p.requests.kind=""
	for pending in ["peace_pending","attention_pending"]:
		p.requests.set(pending,true);check(not p.begin_dance(),"pending priority");p.requests.set(pending,false)
	p.requests.more_until=p.requests.clock+1;check(not p.begin_dance(),"more priority");p.requests.more_until=0
	p.state.request_frequency="off";m.affection=0;p.requests.cursor_valid=false
	p.initialize_dance_choice();p.dance_wait=p.dance_interval;p.advance_dance_choice(0)
	check(m.phase=="idle","idle threshold required even when interval is due")
	p.dance_idle_age=p.dance_idle_delay;p.advance_dance_choice(0)
	check(m.phase=="dance","off AFK and low affection allow spontaneous dance");m.stop_dance()
	check(p.begin_dance(),"manual still works with off");m.stop_dance()
	p.state.request_frequency="normal"
	p.requests.cursor_valid=true;p.requests.moved_at=p.requests.clock;p.requests.next_at=p.requests.clock
	check(not p.begin_dance(),"due request priority");p.requests.next_at=INF
	check(p.begin_dance(),"start click");p.view.refresh();p.begin_pointer(Vector2(640,420));check(m.phase!="dance" and p.player_interaction.allowed_press,"click routes into existing interaction")
	p.release_pointer();check(m.phase!="dance","pet transition");m.cancel_play();m.cooldown=10;m.start_dance(Rect2(0,0,1280,720));m.pet();check(m.phase=="idle","pet cancels even during reward cooldown")
	check(not FileAccess.file_exists(p.state.save_path),"no save writes")
	var menu_source=FileAccess.get_file_as_string("res://scripts/friend_menu.gd")
	check(menu_source.contains("39,950,940") and menu_source.contains('950:"sparkle-v1"'),"visible menu and existing icon")
	var outfit_source=FileAccess.get_file_as_string("res://scripts/outfit_layer.gd")
	check(outfit_source.contains("draw_set_transform_matrix(view.sprite.transform*fit)"),"garment follows full sprite affine transform")
	scheduler_tests(p)
	var report={"status":"PASS" if failures.is_empty() else "FAIL","checks":checks,"failures":failures,"sequences":480,"species":16,"ages":[0,2],"hz":[30,60,144],"duration":m.DANCE_SECONDS,"bpm":116}
	if output!="":FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
	print("DANCE23_TEST ",report.status," checks=",checks," failures=",failures.size())
	for f in failures:push_error(f)
	p.view.free();p.menu.free();p.ball_window.free();p.free();quit(0 if failures.is_empty() else 1)

func reset_scheduler(p,seed_value: int) -> void:
	var m=p.motion
	m.cancel_play();m.phase="idle";m.reaction="";m.pending_reaction="";m.joy_left=0;m.cooldown=0;m.autonomy=false
	m.satiety=90;m.hydration=90;m.energy=90;m.affection=0;m.rng.seed=seed_value
	p.player_interaction.stroke=false;p.player_interaction.visual=""
	p.requests.kind="";p.requests.initialized=true;p.requests.clock=0;p.requests.next_at=INF;p.requests.more_until=0;p.requests.peace_pending=false;p.requests.attention_pending=false;p.requests.cursor_valid=false
	p.state.request_frequency="off"
	p.dance_initialized=false;p.dance_last_routine=-1;p.initialize_dance_choice()

func scheduler_tests(p) -> void:
	var m=p.motion
	var baseline=[]
	# Same seed and real delta accumulation at all Hz: same choices, <=1 frame jitter.
	for hz in [30,60,144]:
		reset_scheduler(p,230916)
		var events=[];var time=0.0;var previous_time=0.0;var expected=p.dance_interval;var previous=-1
		var original_rng=m.rng.state
		for frame in range(ceili(180.0*12*hz)):
			time+=1.0/hz;p.advance_dance_choice(1.0/hz)
			if p.dance_idle_delay>0:check(p.dance_idle_delay>=8 and p.dance_idle_delay<=20,"idle threshold 8..20")
			if m.phase=="dance":
				check(time-previous_time>=expected-.00001 and time-previous_time<=expected+1.0/hz+.00001,"scheduled interval reached within one frame")
				check(m.dance_routine in [0,1,2,3] and m.dance_routine!=previous,"random routine avoids consecutive repeats")
				events.append([time,m.dance_routine]);previous=m.dance_routine;previous_time=time;expected=p.dance_interval
				check(expected>=60 and expected<=180,"interval 60..180")
				m.stop_dance()
				if events.size()==12:break
		check(events.size()==12,"autonomous starts while AFK/off/low affection")
		check(m.rng.state==original_rng,"existing RNG stream unchanged")
		if hz==30:baseline=events
		else:
			for i in range(mini(events.size(),baseline.size())):
				check(events[i][1]==baseline[i][1] and absf(events[i][0]-baseline[i][0])<(i+1)/30.0+.001,"scheduler frame independent")
	reset_scheduler(p,23555)
	var routines={};var minimum_interval=180.0;var maximum_interval=60.0;var minimum_idle=20.0;var maximum_idle=8.0
	for n in range(120):
		p.advance_dance_choice(0)
		minimum_interval=minf(minimum_interval,p.dance_interval);maximum_interval=maxf(maximum_interval,p.dance_interval)
		minimum_idle=minf(minimum_idle,p.dance_idle_delay);maximum_idle=maxf(maximum_idle,p.dance_idle_delay)
		p.dance_wait=p.dance_interval;p.dance_idle_age=p.dance_idle_delay
		var previous=p.dance_last_routine;p.advance_dance_choice(0)
		check(m.phase=="dance" and m.dance_routine!=previous,"selection no adjacent repeat")
		routines[m.dance_routine]=true
		for t in [0.4,2.0,4.0,6.0]:check(m.dance_pose(t).part==m.dance_routine,"one selected routine throughout")
		m.stop_dance()
	check(routines.size()==4 and minimum_interval<80 and maximum_interval>160 and minimum_idle<10 and maximum_idle>18,"random ranges and all four routines exercised")
	# Continuous idle resets, rather than combining short pauses.
	reset_scheduler(p,234)
	p.dance_wait=p.dance_interval;p.advance_dance_choice(0);var threshold=p.dance_idle_delay
	p.advance_dance_choice(threshold-.1);check(m.phase=="idle","not before idle threshold")
	m.phase="look";p.advance_dance_choice(.2);check(p.dance_idle_age==0 and p.dance_idle_delay==0,"look breaks consecutive idle")
	m.phase="idle";p.advance_dance_choice(0);p.advance_dance_choice(p.dance_idle_delay-.1);check(m.phase=="idle","new idle must reach new threshold")
	# Automatic starts and active interruption share every interaction guard.
	for flag in ["held","carried","resting","pointer_grab","prop_dragging","ball_visible","personality_active"]:
		reset_scheduler(p,12);p.dance_wait=p.dance_interval;m.set(flag,true);p.advance_dance_choice(25)
		check(m.phase=="idle" and p.dance_idle_age==0,"auto blocked "+flag);m.set(flag,false)
		check(p.begin_dance(1),"start interruption fixture");m.set(flag,true);p.dance_priority();check(m.phase=="idle","interrupt "+flag);m.set(flag,false)
	for flag in ["feeding","decorating","ball_dragging"]:
		reset_scheduler(p,12);p.dance_wait=p.dance_interval;p.set(flag,true);p.advance_dance_choice(25)
		check(m.phase=="idle" and p.dance_idle_age==0,"auto blocked "+flag);p.set(flag,false)
		check(p.begin_dance(1),"start host interruption");p.set(flag,true);p.dance_priority();check(m.phase=="idle","interrupt "+flag);p.set(flag,false)
	for phase in ["wander","visit","pet","react","doze","home_use","prop_use","eat","drink","drop","dizzy"]:
		reset_scheduler(p,12);p.dance_wait=p.dance_interval;m.phase=phase;p.advance_dance_choice(25)
		check(m.phase==phase and p.dance_idle_age==0,"auto phase priority "+phase)
	reset_scheduler(p,12);check(p.begin_dance(2),"request interrupt fixture");p.requests.kind="pet";p.dance_priority();check(m.phase=="idle" and p.requests.kind=="pet","request interrupts without consuming request")
	reset_scheduler(p,12);check(p.begin_dance(2),"stroke interrupt fixture");p.player_interaction.stroke=true;p.dance_priority();check(m.phase=="idle","stroke interrupts");p.player_interaction.stroke=false
	reset_scheduler(p,12);check(p.begin_dance(2),"walk event fixture");m.visit(m.feet+Vector2(50,0),"idle","walk-event");check(m.phase=="visit","external walk replaces dance")
	reset_scheduler(p,12);check(p.begin_dance(2),"sleep event fixture");m.react("sleepy",2.4,"doze");check(m.phase=="react" and m.reaction_followup=="doze","sleep event replaces dance")
	# End-to-end real frame pipeline with autonomy enabled and its short idle.
	reset_scheduler(p,230);m.autonomy=true;m.rest_left=.01;p.dance_wait=p.dance_interval;p.monitor_timer=-10000
	var start_time=0.0
	for frame in range(21*60):
		p.advance_frame(1.0/60);start_time+=1.0/60
		if m.phase=="dance":break
	check(m.phase=="dance" and start_time>=8 and start_time<=20.02,"real autonomous idle reservation reaches dance")
	m.stop_dance();p.dance_priority();check(not m.dance_idle_hold,"idle reservation released during next interval")
	reset_scheduler(p,230);m.autonomy=true;m.rest_left=.01;p.dance_wait=p.dance_interval;p.dance_priority();check(m.dance_idle_hold,"idle reserved when due")
	m.satiety=10;p.dance_priority();check(not m.dance_idle_hold,"need releases idle reservation")
