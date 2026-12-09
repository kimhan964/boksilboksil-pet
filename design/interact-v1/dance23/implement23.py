from pathlib import Path
P=Path(__file__).resolve().parent
def edit(name,old,new):
 p=P/'resources/scripts'/name;s=p.read_text(encoding='utf-8');assert old in s,(name,old);p.write_text(s.replace(old,new,1),encoding='utf-8')
edit('desktop_pet_motion.gd','var phase="idle"','''# Transient dance; no save fields and no reward signal.
const DANCE_SECONDS=14.0*60.0/116.0
var dance_age=0.0
var dance_facing=1.0
var dance_screen=Rect2(0,0,1280,720)
var phase="idle"''')
edit('desktop_pet_motion.gd','func pet() -> void:\n','func pet() -> void:\n\tstop_dance()\n')
edit('desktop_pet_motion.gd','func cancel_play() -> void:\n','func cancel_play() -> void:\n\tstop_dance()\n')
edit('desktop_pet_motion.gd','\tif held: return\n\t# Recover','''	if phase=="dance":
		if held or carried or satiety<48 or hydration<45 or energy<35:
			stop_dance()
		else:
			dance_age+=maxf(0,delta)
			if dance_age>=DANCE_SECONDS:stop_dance()
			return
	if held: return
	# Recover''')
with (P/'resources/scripts/desktop_pet_motion.gd').open('a',encoding='utf-8') as f:f.write('''
func start_dance(screen: Rect2) -> void:
	# Caller checks needs and interaction priorities. Preserve RNG and autonomy.
	dance_age=0.0;dance_facing=facing;dance_screen=screen
	phase="dance";target=feet;travel_speed=0;elapsed=0
	context_reactions.clear()

func stop_dance() -> void:
	if phase!="dance":return
	phase="idle";facing=dance_facing;elapsed=0;rest_left=2.0

func dance_pose(at: float=-1.0) -> Dictionary:
	var t=dance_age if at<0 else at
	var beat=t*116.0/60.0
	var part=mini(3,int(beat/4.0))
	var wave=sin(beat*TAU)
	var envelope=smoothstep(0.0,.35,t)*(1.0-smoothstep(DANCE_SECONDS-.45,DANCE_SECONDS,t))
	var section_envelope=sin(fposmod(beat,4.0)*PI/4.0)
	var bounce=pow(maxf(0,sin(beat*PI)),2)
	var hop=(5.5 if growth_stage==0 else 4.0)*bounce*envelope
	var shear=.052*sin(beat*PI)*envelope
	var squash=.025*maxf(0,-wave)*envelope
	var lift=0.0
	var flip=1.0
	if part==1:
		# Turn on beat boundaries, with no flattening of the illustrated body.
		flip=-1.0 if int(beat)%4 in [1,2] else 1.0
		shear=.04*wave*envelope
	elif part==2:
		shear=.065*wave*section_envelope*envelope;hop*=.35
	elif part==3:
		lift=.035*bounce*envelope;squash=0
	return {"part":part,"shear":shear,"squash":squash,"lift":lift,"hop":hop,"flip":flip}
''')
edit('desktop_pet.gd','var requests=','var dance_wait=0.0\nvar requests=')
edit('desktop_pet.gd','\tmenu.force_native=true','\tmenu.force_native=true\n\tmenu.add_item("춤추기",950)')
edit('desktop_pet.gd','\trequests.pointer_begin(self)','\tmotion.stop_dance()\n\trequests.pointer_begin(self)')
edit('desktop_pet.gd','\tif requests.menu_action(self,id): return','\tif id==950:\n\t\tbegin_dance();return\n\tif requests.menu_action(self,id): return')
edit('desktop_pet.gd','\trequests.before(self,delta)','\tdance_priority()\n\trequests.before(self,delta)')
edit('desktop_pet.gd','\trequests.advance(self,delta)','\trequests.advance(self,delta)\n\tadvance_dance_choice(delta)')
with (P/'resources/scripts/desktop_pet.gd').open('a',encoding='utf-8') as f:f.write('''
func dance_pending_request() -> bool:
	return not requests.kind.is_empty() or requests.peace_pending or requests.more_until>requests.clock or requests.attention_pending or (requests.initialized and requests.clock>=requests.next_at and requests.active_allowed(self))

func dance_allowed() -> bool:
	return motion.phase in ["idle","look"] and not requests.blocked(self) and not requests.needy(motion) and not motion.pointer_grab and not dance_pending_request() and motion.landing_left<=0 and motion.reaction.is_empty()

func begin_dance() -> bool:
	if not dance_allowed():return false
	motion.start_dance(desktop_bounds());dance_wait=0
	return true

func dance_priority() -> void:
	if motion.phase!="dance":return
	# Make pending requests eligible before their normal scheduler runs.
	if requests.needy(motion) or motion.held or motion.carried or feeding or decorating or ball_dragging or (menu!=null and menu.visible) or not requests.kind.is_empty() or requests.peace_pending or requests.more_until>requests.clock or requests.attention_pending or (requests.initialized and requests.frequency(self)!="off" and requests.clock>=requests.next_at and requests.cursor_valid and requests.clock-requests.moved_at<60):
		motion.stop_dance()

func advance_dance_choice(delta: float) -> void:
	var frequency=requests.frequency(self)
	if frequency=="off":dance_wait=0;return
	# Independent transient timer: idle behavior keeps its original random stream.
	dance_wait+=maxf(0,delta)
	var interval={"often":600.0,"normal":900.0,"rare":1800.0}.get(frequency,900.0)+motion.species*11.0
	if dance_wait>=interval and motion.affection>=6 and motion.energy>=60 and motion.satiety>=65 and motion.hydration>=60 and dance_allowed():begin_dance()
''')
edit('friend_menu.gd','[[38,23,39,940]','[[38,23,39,950,940]')
edit('friend_menu.gd','{38:"play-toys"','{950:"sparkle-v1",38:"play-toys"')
edit('desktop_pet_view.gd','\t\tif motion.has_meta("interaction20"):','\t\tif motion.phase=="dance":apply_dance()\n\t\tif motion.has_meta("interaction20"):')
# Keep a stable existing idle cel for each routine; final phrase uses existing wave art.
edit('desktop_pet_view.gd','\tvar action: String=generated_sample.action','''	if motion.phase=="dance":
		var pose=motion.dance_pose()
		var bank="wave" if pose.part==3 and motion.dance_age<motion.DANCE_SECONDS-.45 else "idle"
		generated_sample=GeneratedArt.sample_frame(motion.species,GeneratedArt.stage_name(motion),bank,0)
		GeneratedArt.apply_dressed(generated_sample,motion)
	var action: String=generated_sample.action''')
with (P/'resources/scripts/desktop_pet_view.gd').open('a',encoding='utf-8') as f:f.write('''
func apply_dance() -> void:
	var pose=motion.dance_pose()
	var used=Metrics.used_rect(sprite.texture)
	var foot=sprite.transform*Vector2(used.get_center().x,used.end.y)
	# Normalize base-pose offsets before adding foot-pivoted choreography.
	sprite.position+=FEET-foot
	var basis=Transform2D(Vector2(pose.flip,0),Vector2(-pose.shear,1.0-pose.squash+pose.lift),Vector2.ZERO)
	basis.origin=FEET-basis*FEET-Vector2(0,pose.hop)
	sprite.transform=basis*sprite.transform
	# Clamp actual illustrated bounds in desktop coordinates, including hop/shear.
	var rect=sprite.transform*Rect2(used)
	var origin=motion.feet-FEET
	var screen=motion.dance_screen
	var correction=Vector2.ZERO
	for axis in [0,1]:
		var lo=screen.position[axis]-origin[axis]-rect.position[axis]
		var hi=screen.end[axis]-origin[axis]-rect.end[axis]
		correction[axis]=clampf(0.0,lo,hi) if lo<=hi else (lo+hi)*.5
	sprite.position+=correction
	set_meta("dance23_fit",correction)
''')
print('implemented23')
