extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Interaction=preload("res://scripts/player_interaction.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
class FastView extends View:
	func prewarm_current_art():pass
var failures=[]
var checks=0
var rewards=0
func check(value,label):
	checks+=1
	if not value:failures.append(label)
func _initialize():call_deferred("run")
func click(p,point,wait=.1):
	p.player_interaction.advance(p.motion,wait)
	p.begin_pointer(point);p.player_interaction.region="head";p.move_pointer(point,0);p.release_pointer()
func run():
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	ProjectSettings.set_setting("commerce/enabled",false)
	var p=Pet.new();p.menu=PopupMenu.new();p.view=FastView.new();p.view.motion=p.motion
	root.add_child(p.view)
	var m=p.motion;m.autonomy=false;m.growth_stage=2;m.feet=Vector2(128,190);m.bounds=Rect2(0,0,1200,800)
	m.bonded.connect(func():rewards+=1)
	p.view.refresh()
	var i=p.player_interaction
	for face in [-1,1]:
		check(i.part(Vector2(50,10),Rect2(0,0,100,100),face)=="head","head")
		check(i.part(Vector2(10 if face==1 else 90,70),Rect2(0,0,100,100),face)=="rear","mirrored rear")
		check(i.part(Vector2(60 if face==1 else 40,70),Rect2(0,0,100,100),face)=="belly","mirrored belly")
	for s in range(16):
		for stage in [0,2]:
			m.species=s;m.growth_stage=stage;m.phase="idle";m.visit_id="";m.cooldown=0;m.joy_left=0;m.reaction=""
			p.view.refresh();var point=Vector2(128,100)
			p.begin_pointer(point);p.move_pointer(point+Vector2(10,0),.2);i.advance(m,.02)
			check(i.action(m)=="pet","stroke cel %d/%d"%[s,stage])
			p.view.refresh();check(p.view.generated_sample.action=="pet","actual stroke sample %d/%d"%[s,stage])
			p.release_pointer();i.gaze=0
			for step in range(180):i.advance(m,1.0/60)
			check(i.lean==0 and i.squash()==0,"exact restoration")
	m.species=0;m.phase="idle";m.cooldown=0;i.clicks.clear();i.previous_click=-100;i.paired_at=-100
	rewards=0
	click(p,Vector2(128,100));click(p,Vector2(128,100),.35)
	check(i.visual=="wave","inclusive double boundary");check(rewards==1,"cooldown no duplicate reward")
	click(p,Vector2(128,100));click(p,Vector2(128,100))
	check(i.visual=="happy","four clicks override double")
	for n in range(4):click(p,Vector2(128,100))
	check(i.visual=="angry","eight clicks override double");check(rewards==1,"burst no rewards")
	i.advance(m,2.01);check(i.visual=="","sulk expires")
	for phase in ["eat","drink","doze","prop_use","ball_ready","home_use","drop","dizzy"]:
		m.phase=phase;i.visual="";i.last_input=i.clock-301
		i.hover(p,Vector2(128,100),.02)
		check(i.visual=="" and i.gaze==0,"excluded "+phase)
	m.phase="idle";m.held=false;i.last_input=i.clock-301;i.last_greet=i.clock-301;i.hover(p,Vector2(128,100),.02)
	check(i.visual=="wave","return greeting")
	i.visual="";m.phase="idle";i.hover(p,Vector2(129,100),.02);check(i.visual=="","greet cooldown")
	var ends=[]
	for hz in [30,60,144]:
		var a=Interaction.new();a.lean=.06
		for n in range(hz):a.advance(m,1.0/hz)
		ends.append(a.lean)
	check(absf(ends[0]-ends[2])<.00001,"frame independent spring")
	m.phase="idle";p.begin_pointer(Vector2(128,100));p.move_pointer(Vector2(128,100),1.999)
	check(not p.dragging,"before 2s hold");p.move_pointer(Vector2(128,100),.0011)
	check(p.dragging,"2s hold unchanged")
	m.carry_elapsed=2.999;check(not m.should_drop_on_release(),"before 3s drop")
	m.carry_elapsed=3;check(m.should_drop_on_release(),"3s drop unchanged")
	p.release_pointer()

	# Exact burst-window boundaries with real begin/move/release calls.
	for gap in [.35,.3501]:
		p.player_interaction=Interaction.new();i=p.player_interaction;m.phase="idle";m.carried=false;m.held=false;m.pointer_grab=false;m.hold_release.clear()
		click(p,Vector2(128,100));click(p,Vector2(128,100),gap)
		check((i.visual=="wave")==(gap<=.35),"double boundary "+str(gap))
	for span in [1.5,1.5003]:
		p.player_interaction=Interaction.new();i=p.player_interaction;m.phase="idle"
		click(p,Vector2(128,100))
		for n in range(3):click(p,Vector2(128,100),span/3)
		check((i.visual=="happy")==(span<=1.5),"four-click window "+str(span))
	for span in [4.0,4.0007]:
		p.player_interaction=Interaction.new();i=p.player_interaction;m.phase="idle"
		click(p,Vector2(128,100))
		for n in range(7):click(p,Vector2(128,100),span/7)
		check((i.visual=="angry")==(span<=4.0),"eight-click window "+str(span))
	m.phase="idle";i.visual="";m.held=false;m.carried=false
	for flag in ["decorating","ball_dragging","feeding"]:
		p.set(flag,true);i.last_input=i.clock-301;i.last_greet=i.clock-301
		i.hover(p,Vector2(128,100),.02);check(i.visual=="" and i.gaze==0,"blocked "+flag);p.set(flag,false)
	m.prop_dragging=true;i.hover(p,Vector2(128,100),.02);check(i.visual=="","prop exclusion");m.prop_dragging=false
	m.silly_kind="test";i.hover(p,Vector2(128,100),.02);check(i.visual=="","slapstick exclusion");m.silly_kind=""
	m.visit_id="home_sofa";i.hover(p,Vector2(128,100),.02);check(i.visual=="","home exclusion");m.visit_id=""
	i.last_input=i.clock;i.cursor_valid=false;i.last_startle=i.clock-21
	i.hover(p,Vector2(-1000,100),.01);i.hover(p,Vector2(128,100),.01)
	check(i.visual=="","fast approach alone does not startle")
	i.visual="";m.phase="idle";i.hover(p,Vector2(-1000,100),.01);i.hover(p,Vector2(128,100),.01)
	check(i.visual=="","20s startle cooldown")
	m.phase="idle";i.gaze=0;i.lean=0;i.velocity=0
	p.begin_pointer(Vector2(128,100));p.move_pointer(Vector2(168,100),.1);m.carry_elapsed=.1;p.release_pointer()
	check(i.pulse_size==.035 and m.phase!="drop","gentle landing squash")
	for step in range(120):i.advance(m,1.0/60)
	check(i.squash()==0 and i.lean==0,"landing exact reset")
	# Analytic transform invariants on real cel geometry, both mirrored facings.
	for facing in [-1,1]:
		m.facing=facing;m.phase="idle";m.reaction="";m.joy_left=0;m.hold_release.clear();i.lean=0;i.pulse_at=-100
		p.view.refresh();var original=p.view.sprite.transform
		var used=p.view.Metrics.used_rect(p.view.sprite.texture)
		var foot=original*Vector2(used.get_center().x,used.end.y)
		i.lean=.0698;i.apply(p.view)
		var warped=p.view.sprite.transform
		check((warped*Vector2(used.get_center().x,used.end.y)).distance_to(foot)<.0001,"fixed sole pivot")
		for x in range(0,257,16):
			check((warped*Vector2(x,used.end.y)).distance_to(original*Vector2(x,used.end.y))<.0001,"whole sole line")
		i.lean=0;p.view.refresh();check(p.view.sprite.transform==original,"identity transform")

	print("INTERACT20_TEST checks=",checks," failures=",failures.size())
	for f in failures:push_error(f)
	p.view.free();p.menu.free();p.free()
	quit(0 if failures.is_empty() else 1)
