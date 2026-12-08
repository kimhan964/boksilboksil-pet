from pathlib import Path
P=Path(__file__).resolve().parent
s=(P.parent/'idle-v1/install19/test_installer19.py').read_text(encoding='utf-8').replace('install_prepared19','install_prepared20').replace('candidate19','candidate20')
(P/'test_installer20.py').write_text(s,encoding='utf-8')
t=(P/'tests/interact20_test.gd').read_text(encoding='utf-8-sig')
needle='\tprint("INTERACT20_TEST checks=",checks," failures=",failures.size())'
extra='''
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
	check(i.visual=="surprised","fast cursor startle")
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
'''
assert needle in t;t=t.replace(needle,extra+'\n'+needle)
# Four-click non-threshold result can also be belly happy; force head region for fixtures.
t=t.replace('p.begin_pointer(point);p.move_pointer(point,0);p.release_pointer()','p.begin_pointer(point);p.player_interaction.region="head";p.move_pointer(point,0);p.release_pointer()')
(P/'tests/interact20_test.gd').write_text(t,encoding='utf-8')
