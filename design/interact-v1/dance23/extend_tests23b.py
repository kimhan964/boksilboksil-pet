from pathlib import Path
P=Path(__file__).resolve().parent
p=P/'tests/dance23_test.gd';s=p.read_text(encoding='utf-8')
s=s.replace('for hz in [30,60,144]:','for scenario in range(15):\n\t\t\t\tvar hz=[30,60,144][scenario%3]\n\t\t\t\tvar routine=scenario/3-1')
s=s.replace('p.menu_action(950)','p.menu_action(950)\n\t\t\t\tm.dance_routine=routine',1)
s=s.replace('var key="%d/%d"%[species,growth]','var key="%d/%d/%d"%[species,growth,routine]')
a=s.index('\tp.state.request_frequency="off";p.dance_wait=9999');b=s.index('\tp.requests.cursor_valid=true;',a)
s=s[:a]+'''\tp.state.request_frequency="off";m.affection=0;p.requests.cursor_valid=false
	p.initialize_dance_choice();p.dance_wait=p.dance_interval;p.advance_dance_choice(0)
	check(m.phase=="idle","idle threshold required even when interval is due")
	p.dance_idle_age=p.dance_idle_delay;p.advance_dance_choice(0)
	check(m.phase=="dance","off AFK and low affection allow spontaneous dance");m.stop_dance()
	check(p.begin_dance(),"manual still works with off");m.stop_dance()
	p.state.request_frequency="normal"
'''+s[b:]
s=s.replace('\tvar report={','\tscheduler_tests(p)\n\tvar report={',1).replace('"sequences":96','"sequences":480')
s+='''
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
'''
p.write_text(s,encoding='utf-8');print('dance23 test extended')
