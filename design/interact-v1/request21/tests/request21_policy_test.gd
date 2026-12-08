extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
const Requests=preload("res://scripts/pet_requests.gd")
class FastView extends View:
	func prewarm_current_art():pass
var failures=[]
var checks=0
func check(ok,label):
	checks+=1
	if not ok:failures.append(label)
func _initialize():call_deferred("run")
func run():
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	var p=Pet.new();p.menu=PopupMenu.new();p.view=FastView.new();p.view.motion=p.motion;root.add_child(p.view)
	p.state=preload("res://scripts/pet_state.gd").new();p.state.save_path="user://request21-policy.json"
	for data in [{},{"request_frequency":"???"},{"request_frequency":4},{"request_frequency":"off"}]:
		FileAccess.open(p.state.save_path,FileAccess.WRITE).store_string(JSON.stringify(data));p.state.load_game()
		check(p.state.request_frequency==("off" if str(data.get("request_frequency"))=="off" else "normal"),"load compatibility")
	p.state.request_frequency="rare";p.state.save_game()
	check(JSON.parse_string(FileAccess.get_file_as_string(p.state.save_path)).request_frequency=="rare","saved frequency")
	p.state.request_frequency="normal"
	var m=p.motion;var r=p.requests;m.autonomy=false;m.feet=Vector2(128,190);m.bounds=Rect2(0,0,1000,800);m.affection=10
	for species in range(16):
		for growth in [0,2]:
			m.species=species;m.growth_stage=growth;p.view.refresh();r.cursor(p,Vector2(700,190),0);r.kind="pet"
			var target=r.approach_target(p)
			check(m.bounds.has_point(target),"clamped approach")
			if species in [8,7,12]:check(target==m.feet,"aloof stays")
			elif species==3:check(target.x<450,"shy half step")
			else:check(target.x<700 and target.x>128,"stops before cursor")
			r.kind=""
	for flag in ["decorating","feeding","ball_dragging"]:
		p.set(flag,true);check(not r.start(p,"pet"),"blocked "+flag);p.set(flag,false)
	for flag in ["resting","ball_visible","prop_dragging","personality_active","carried"]:
		m.set(flag,true);check(not r.start(p,"pet"),"blocked "+flag);m.set(flag,false)
	m.social_kind="test";check(not r.start(p,"pet"),"social");m.social_kind=""
	m.silly_kind="test";check(not r.start(p,"pet"),"slapstick");m.silly_kind=""
	r.moved_at=r.clock-60;check(not r.start(p,"pet"),"AFK60");r.cursor(p,Vector2(710,190),0)
	p.state.request_frequency="off";check(r.start(p,"more"),"more retained off");r.cancel(p);check(not r.start(p,"peace"),"peace off")
	p.state.request_frequency="normal";r.more_count=2;r.more_cooldown=r.clock+60;r.more_until=r.clock+1.5;r.advance(p,.01);check(r.kind=="","more max2 cooldown")
	r.clock=r.more_cooldown;r.advance(p,0);check(r.more_count==0,"more cooldown reset")
	m.affection=0;check(not r.start(p,"hug") and not r.start(p,"five"),"bond gate")
	print("REQUEST21_POLICY PASS checks=",checks," failures=",failures.size())
	for f in failures:push_error(f)
	p.view.free();p.menu.free();p.free();quit(0 if failures.is_empty() else 1)
