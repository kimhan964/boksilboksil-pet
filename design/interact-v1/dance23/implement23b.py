from pathlib import Path
import hashlib,json,shutil
P=Path(__file__).resolve().parent
E=P/'evidence23b';E.mkdir(exist_ok=True)
original=E/'original';original.mkdir(exist_ok=False)
names=['resources/scripts/desktop_pet.gd','resources/scripts/desktop_pet_motion.gd','tests/dance23_test.gd','SUMMARY23.md']
for n in names:shutil.copy2(P/n,original/Path(n).name)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
(E/'protected.json').write_text(json.dumps({n:sha(P/n) for n in ['candidate22.pck','candidate23.pck','release-seal23.json','install_prepared23.py','dance23_preview.gif','dance23_preview.webp','dance23_contact.png']},indent=2),encoding='utf-8')
p=P/'resources/scripts/desktop_pet.gd';s=p.read_text(encoding='utf-8')
s=s.replace('var dance_wait=0.0','''var dance_wait=0.0
var dance_idle_age=0.0
var dance_idle_delay=0.0
var dance_interval=0.0
var dance_initialized=false
var dance_last_routine=-1
# Same Godot RNG API, separate stream so existing behavior/reward RNG is intact.
var dance_rng: RandomNumberGenerator''')
s=s[:s.index('func dance_pending_request()')]+'''func dance_pending_request() -> bool:
	return not requests.kind.is_empty() or requests.peace_pending or requests.more_until>requests.clock or requests.attention_pending or (requests.initialized and requests.clock>=requests.next_at and requests.active_allowed(self))

func dance_interacting() -> bool:
	return player_interaction.stroke or not player_interaction.visual.is_empty() or motion.joy_left>0 or motion.cooldown>0 or not motion.pending_reaction.is_empty()

func dance_allowed() -> bool:
	return motion.phase in ["idle","look"] and not requests.blocked(self) and not requests.needy(motion) and not motion.pointer_grab and not dance_pending_request() and not dance_interacting() and motion.landing_left<=0 and motion.reaction.is_empty()

func initialize_dance_choice() -> void:
	if dance_initialized:return
	dance_initialized=true
	dance_rng=RandomNumberGenerator.new()
	dance_rng.seed=motion.rng.seed ^ 0x23b116
	schedule_dance_choice()

func schedule_dance_choice() -> void:
	dance_interval=dance_rng.randf_range(60.0,180.0)
	dance_wait=0.0;dance_idle_age=0.0;dance_idle_delay=0.0
	motion.dance_idle_hold=false

func begin_dance(routine: int=-1) -> bool:
	if not dance_allowed():return false
	initialize_dance_choice()
	motion.start_dance(desktop_bounds(),routine)
	schedule_dance_choice()
	return true

func dance_priority() -> void:
	# Ordinary autonomy has 1–2s idle pauses. Once due, let this idle reach its
	# sampled 8–20s threshold, without postponing needs, requests or input.
	motion.dance_idle_hold=dance_initialized and dance_wait>=dance_interval and motion.phase=="idle" and dance_allowed()
	if motion.phase!="dance":return
	if requests.needy(motion) or motion.held or motion.carried or motion.pointer_grab or motion.resting or motion.ball_visible or motion.prop_dragging or motion.personality_active or not motion.social_kind.is_empty() or not motion.silly_kind.is_empty() or motion.visit_id.begins_with("home_") or dance_interacting() or feeding or decorating or ball_dragging or (menu!=null and menu.visible) or not requests.kind.is_empty() or requests.peace_pending or requests.more_until>requests.clock or requests.attention_pending or (requests.initialized and requests.frequency(self)!="off" and requests.clock>=requests.next_at and requests.cursor_valid and requests.clock-requests.moved_at<60):
		motion.stop_dance()

func advance_dance_choice(delta: float) -> void:
	initialize_dance_choice()
	dance_wait+=maxf(0,delta)
	# No mood, cursor activity or request_frequency gate. Only consecutive idle
	# counts; blocked frames reset the streak and sample a new threshold on entry.
	if motion.phase!="idle" or not dance_allowed():
		dance_idle_age=0.0;dance_idle_delay=0.0;motion.dance_idle_hold=false
		return
	if dance_idle_delay<=0:dance_idle_delay=dance_rng.randf_range(8.0,20.0)
	dance_idle_age+=maxf(0,delta)
	if dance_wait+0.000001<dance_interval or dance_idle_age+0.000001<dance_idle_delay:return
	var chosen=dance_rng.randi_range(0,3) if dance_last_routine<0 else (dance_last_routine+dance_rng.randi_range(1,3))%4
	if begin_dance(chosen):dance_last_routine=chosen
'''
p.write_text(s,encoding='utf-8')
p=P/'resources/scripts/desktop_pet_motion.gd';s=p.read_text(encoding='utf-8')
s=s.replace('var dance_age=0.0','var dance_routine=-1\nvar dance_idle_hold=false\nvar dance_age=0.0')
s=s.replace('elif not resting and autonomy:\n','elif not resting and autonomy and not dance_idle_hold:\n')
s=s.replace('func start_dance(screen: Rect2) -> void:','func start_dance(screen: Rect2, routine: int=-1) -> void:')
s=s.replace('\tdance_age=0.0;dance_facing=facing;dance_screen=screen','\tdance_routine=clampi(routine,-1,3);dance_idle_hold=false\n\tdance_age=0.0;dance_facing=facing;dance_screen=screen')
s=s.replace('var part=mini(3,int(beat/4.0))','var part=dance_routine if dance_routine>=0 else mini(3,int(beat/4.0))')
s=s.replace('\treturn {"part":part,','\tif t>=DANCE_SECONDS-.45:flip=1.0\n\treturn {"part":part,')
p.write_text(s,encoding='utf-8')
# Versioned runners keep all 23 evidence intact.
s=(P/'build23.py').read_text(encoding='utf-8').replace("out=P/'candidate23.pck'","out=P/'candidate23b.pck'")
a=s.index(' if out.exists():');b=s.index(' before=index',a)
s=s[:a]+" assert not out.exists(), 'Refusing to overwrite candidate23b'\n"+s[b:]
s=s.replace("NAMES,'dance23'","NAMES,'dance23b'").replace('evidence23/','evidence23b/')
(P/'build23b.py').write_text(s,encoding='utf-8')
s=(P/'validate23.py').read_text(encoding='utf-8').replace("P/'evidence23'","P/'evidence23b'").replace('[22,23]',"[22,'23b']").replace('GATE23','GATE23B')
(P/'validate23b.py').write_text(s,encoding='utf-8')
(P/'test_dance23b.py').write_text("import validate23b\nv=validate23b.v\nprint(v.run('dance23_test','23b'))\n",encoding='utf-8')
print('23b sources and runners prepared')
