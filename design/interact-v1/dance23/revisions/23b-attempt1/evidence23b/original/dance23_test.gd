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
			for hz in [30,60,144]:
				m.phase="idle";m.satiety=90;m.hydration=90;m.energy=90;m.facing=-1;m.outfit_style=1+species%3
				p.requests.next_at=INF;p.requests.initialized=true
				var seed=m.rng.state
				p.menu_action(950)
				check(m.phase=="dance","menu start %d/%d/%d"%[species,growth,hz])
				var key="%d/%d"%[species,growth];var samples=[]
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
	p.state.request_frequency="off";p.dance_wait=9999;p.advance_dance_choice(1);check(m.phase=="idle" and p.dance_wait==0,"off disables spontaneous")
	check(p.begin_dance(),"manual works with off");m.stop_dance()
	p.state.request_frequency="normal";m.affection=0;p.dance_wait=9999;p.advance_dance_choice(0);check(m.phase=="idle","mood gate")
	m.affection=10;p.advance_dance_choice(0);check(m.phase=="dance","happy spontaneous");m.stop_dance()
	p.requests.cursor_valid=true;p.requests.moved_at=p.requests.clock;p.requests.next_at=p.requests.clock
	check(not p.begin_dance(),"due request priority");p.requests.next_at=INF
	check(p.begin_dance(),"start click");p.view.refresh();p.begin_pointer(Vector2(640,420));check(m.phase!="dance" and p.player_interaction.allowed_press,"click routes into existing interaction")
	p.release_pointer();check(m.phase!="dance","pet transition");m.cancel_play();m.cooldown=10;m.start_dance(Rect2(0,0,1280,720));m.pet();check(m.phase=="idle","pet cancels even during reward cooldown")
	check(not FileAccess.file_exists(p.state.save_path),"no save writes")
	var menu_source=FileAccess.get_file_as_string("res://scripts/friend_menu.gd")
	check(menu_source.contains("39,950,940") and menu_source.contains('950:"sparkle-v1"'),"visible menu and existing icon")
	var outfit_source=FileAccess.get_file_as_string("res://scripts/outfit_layer.gd")
	check(outfit_source.contains("draw_set_transform_matrix(view.sprite.transform*fit)"),"garment follows full sprite affine transform")
	var report={"status":"PASS" if failures.is_empty() else "FAIL","checks":checks,"failures":failures,"sequences":96,"species":16,"ages":[0,2],"hz":[30,60,144],"duration":m.DANCE_SECONDS,"bpm":116}
	if output!="":FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
	print("DANCE23_TEST ",report.status," checks=",checks," failures=",failures.size())
	for f in failures:push_error(f)
	p.view.free();p.menu.free();p.ball_window.free();p.free();quit(0 if failures.is_empty() else 1)
