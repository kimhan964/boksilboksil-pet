extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
class FastView extends View:
	func prewarm_current_art():pass
var failures=[]
var checks=0
var data=[]
func check(v,label):
	checks+=1
	if not v:failures.append(label)
func make_pet(species=0,stage=2):
	var p=Pet.new();p.menu=PopupMenu.new();p.ball_window=Window.new();p.view=FastView.new();p.view.motion=p.motion
	root.add_child(p.view);p.monitor_timer=-10000
	var m=p.motion;m.species=species;m.growth_stage=stage;m.growth_scale=.93 if stage==0 else 1.0;m.autonomy=false;m.rabbit_pilot=species==0;m.smooth_walk_enabled=species>0
	m.feet=Vector2(128,190);m.target=m.feet;m.bounds=Rect2(0,0,1200,800);p.advance_frame(0)
	return p
func dispose(p):
	p.view.free();p.menu.free();p.ball_window.free();p.free()
func step(p,point,dt):
	if p.motion.held:p.move_pointer(point,dt)
	p.advance_frame(dt)
func _initialize():call_deferred("run")
func run():
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	for species in range(16):
		for stage in [0,2]:
			var p=make_pet(species,stage);var m=p.motion;var i=p.player_interaction
			for facing in [-1,1]:
				for direction in [-1,1]:
					m.facing=facing;i.lean=0;p.view.refresh()
					var used=p.view.Metrics.used_rect(p.view.sprite.texture)
					var head=Vector2(used.get_center().x,used.position.y+used.size.y*.2)
					var before=p.view.sprite.transform*head
					var original_transform=p.view.sprite.transform
					i.lean=direction*.045;i.apply(p.view)
					check(((p.view.sprite.transform*head).x-before.x)*direction>0,"screen head lean %d/%d/%d/%d"%[species,stage,facing,direction])
					for foot_x in [used.position.x,used.get_center().x,used.end.x]:
						var sole=Vector2(foot_x,used.end.y)
						check((p.view.sprite.transform*sole).distance_to(original_transform*sole)<.0001,"sole line fixed all species")
					i.lean=0;p.view.refresh();i.gaze=0;i.velocity=0
					m.phase="idle";i.last_startle=i.clock;i.hover(p,m.feet+Vector2(direction*30,-30),1.0/60);i.advance(m,1.0/60)
					# Rebase after facing changes; inspect the added gaze transform itself.
					var gaze_lean=i.lean;i.lean=0;p.view.refresh();before=p.view.sprite.transform*head;i.lean=gaze_lean;i.apply(p.view)
					check(((p.view.sprite.transform*head).x-before.x)*direction>0,"gaze head direction")
			m.phase="idle";m.facing=-1;i.last_startle=i.clock
			var cursor=m.feet+Vector2(30,-35);var changes=0;var last=m.facing
			for n in range(300):
				p.update_hover(1.0/60,cursor);p.advance_frame(1.0/60)
				if m.facing!=last:changes+=1;last=m.facing
			check(changes<=1,"fixed cursor five seconds %d/%d"%[species,stage])
			# Actual 10s rub: no direct state injection, 60Hz input + real frame path.
			m.phase="idle";m.reaction="";m.joy_left=0;m.context_reactions.clear()
			p.begin_pointer(m.feet-Vector2(0,35));var origin=p.press_screen;var cels={};var max_lean=0.0
			for n in range(600):
				cursor=origin+Vector2(sin(n/60.0*TAU*1.3)*12,0)
				step(p,cursor,1.0/60)
				if p.view.generated_sample.action=="pet":cels[p.view.generated_sample.index]=true
				max_lean=maxf(max_lean,absf(i.lean))
			check(not p.dragging and not m.is_struggling() and m.carry_elapsed<.04,"10s no carry %d/%d"%[species,stage])
			check(cels.size()>=3,"animated pet cels %d/%d"%[species,stage])
			check(i.heart_sent and i.deep_hearts==1 and i.stroke_age>2,"deep heart once")
			check(max_lean>.045,"deep lean reachable")
			for n in range(6):step(p,cursor,1.0/60)
			check(p.view.generated_sample.action=="pet","100ms pause holds pet")
			for n in range(31):step(p,cursor,1.0/60)
			check(p.view.generated_sample.action=="idle","idle after 600ms pause")
			p.release_pointer();check(i.clicks.is_empty(),"rub excluded from clicks")
			data.append({"species":species,"stage":stage,"cels":cels.size(),"max_lean":max_lean,"facing_changes":changes})
			dispose(p)
	var p=make_pet();var m=p.motion;var i=p.player_interaction
	for n in range(20):
		p.begin_pointer(Vector2(128,140));step(p,Vector2(138,140),.2);step(p,Vector2(118,140),.02);p.release_pointer()
		check(i.visual!="angry" and i.clicks.is_empty(),"20 rub releases not taps")
	for duration in [.18,.5,1.99]:
		p.begin_pointer(Vector2(128,140));step(p,Vector2(128,140),duration)
		check(not p.dragging and p.view.generated_sample.action=="idle","stationary press no pet cel")
		var count=i.clicks.size();p.release_pointer();check(i.clicks.size()==count+1,"stationary press counts tap")
	# Lift after rubbing: preserve residual only 120ms; no old carry time.
	p.begin_pointer(Vector2(128,140));step(p,Vector2(138,140),.2);step(p,Vector2(148,140),.02)
	i.lean=.04
	step(p,Vector2(200,140),1.0/60)
	check(p.dragging and m.carry_elapsed<.04 and not m.is_struggling(),"fresh distance carry clock")
	check(i.lean>0 and i.lean<.04,"carry residual starts smoothly")
	for n in range(8):step(p,Vector2(200,140),1.0/60)
	check(i.lean==0,"carry residual exact zero by 120ms")
	p.release_pointer()
	# No motion for 2s after real stroke: hold starts at the last movement.
	p.begin_pointer(Vector2(128,140));step(p,Vector2(138,140),.2)
	step(p,Vector2(138,140),1.999);check(not p.dragging,"post-rub pause before 2s")
	step(p,Vector2(138,140),.0011);check(p.dragging and m.is_struggling(),"post-rub pause at 2s")
	check(not m.should_drop_on_release(),"no immediate fall at 2s")
	step(p,Vector2(138,140),1.0);check(m.should_drop_on_release(),"post-rub 3s fall")
	p.release_pointer()
	# Legacy hover event/effect/state remain on the real function path.
	m.phase="idle";m.carried=false;m.held=false;m.context_reactions.clear();p.was_hovered=false;p.hover_cooldown=0;p.mouse_passthrough=false
	p.update_hover(.01,m.feet-Vector2(0,30))
	check(p.was_hovered and p.hover_cooldown==5 and p.view.dizzy_effects.hover_left==1.2,"legacy hover state/effect")
	check(m.context_reactions.pending.get("event","")=="hello","legacy hello queued")
	m.phase="idle";m.carried=false;m.held=false;m.visit_id="";m.reaction="";m.context_reactions.clear();i.last_startle=i.clock
	m.facing=-1;i.last_facing_at=i.clock-.4;i.hover(p,m.feet+Vector2(35,-35),.01)
	check(m.facing==1,"facing initial switch")
	i.clock+=.399;i.hover(p,m.feet+Vector2(-35,-35),.01);check(m.facing==1,"facing 399ms locked")
	i.clock+=.0011;i.hover(p,m.feet+Vector2(-35,-35),.01);check(m.facing==-1,"facing 400ms switch")
	for hz in [30,60,144]:
		i.lean=.04;i.velocity=0;i.carry_fade_at=-1;m.carried=true;m.pointer_grab=true;m.held=true;m.carry_elapsed=0;m.phase="idle"
		for n in range(ceili(.12*hz)):i.advance(m,1.0/hz)
		check(i.lean==0,"carry reset at all rates")
		for phase in ["drop","dizzy","prop_use","home_use"]:
			i.lean=.04;m.phase=phase;i.advance(m,1.0/hz);check(i.lean==0,"no residual in "+phase)
	dispose(p)
	test_pass_through()
	test_species_passes()
	var out={"checks":checks,"failures":failures,"rows":data}
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):FileAccess.open(arg.trim_prefix("--out="),FileAccess.WRITE).store_string(JSON.stringify(out,"  "))
	print("INTERACT20_REVISION checks=",checks," failures=",failures.size())
	for f in failures:push_error(f)
	quit(0 if failures.is_empty() else 1)


func test_pass_through():
	for hz in [30,60,144]:
		var detector=preload("res://scripts/player_interaction.gd").new()
		var fired=0
		for x in [-400.0,-300.0,0.0,100.0005,200.0]:
			if detector.sweep(Vector2(x,0),1.0/hz,Vector2.ZERO,100,900,true,false):fired+=1
		check(fired==1,"same tolerance for circle roots and membership "+str(hz))
	for hz in [30,60,144]:
		for mode in ["pass","approach_stop","decelerate","click","middle_click","buttons","teleport","whole_segment","whole_segment_button","huge_jump","timeout"]:
			var p=make_pet();var m=p.motion;var i=p.player_interaction
			var box=p.view.visible_pet_bounds();var center=Vector2(p.position)+p.view.position+box.get_center();var radius=maxf(box.size.x,box.size.y)*1.2
			var dt=1.0/hz;var stride=2000.0*dt
			if mode in ["teleport","whole_segment","whole_segment_button","huge_jump"]:
				i.hover(p,center-Vector2(radius+5,0),dt)
				check(i.startle_count==0,"first sample ignored")
				if mode=="teleport":
					i.advance(m,dt);i.hover(p,center,dt)
					check(i.startle_count==0,"outside-inside teleport ignored")
					i.advance(m,dt);i.hover(p,center+Vector2(radius+5,0),dt)
				elif mode in ["whole_segment","whole_segment_button"]:
					if mode=="whole_segment_button":
						var event=InputEventMouseButton.new();event.button_index=MOUSE_BUTTON_MIDDLE;event.pressed=true;p.handle_input(event)
					i.advance(m,dt);i.hover(p,center+Vector2(radius+5,0),dt)
				else:
					i.advance(m,dt);i.hover(p,center+Vector2(2100,0),dt)
			else:
				var x=-radius-3*stride
				i.hover(p,center+Vector2(x,0),dt)
				var interrupted=false
				while x<=radius+stride:
					x+=stride
					i.advance(m,dt);i.hover(p,center+Vector2(x,0),dt)
					if x<radius and x>-radius:
						check(i.startle_count==0,"never startle on entry "+mode+str(hz))
						if not interrupted and mode!="pass":
							interrupted=true
							if mode=="click":p.begin_pointer(center+Vector2(x,0));p.release_pointer();m.phase="idle";m.reaction=""
							elif mode=="middle_click":
								var event=InputEventMouseButton.new();event.button_index=MOUSE_BUTTON_MIDDLE;event.pressed=true;p.handle_input(event)
							elif mode=="buttons":i.hover(p,center+Vector2(x,0),dt,true)
							elif mode=="approach_stop":
								for n in range(ceili(.4*hz)):i.advance(m,dt);i.hover(p,center+Vector2(x,0),dt)
							elif mode=="decelerate":
								i.advance(m,dt);i.hover(p,center+Vector2(x+.1,0),dt)
							elif mode=="timeout":
								for n in range(ceili(.4*hz)):
									i.advance(m,dt);i.hover(p,center+Vector2(radius*.8*(1 if n%2==0 else -1),0),dt)
								x=radius*.8*(1 if (ceili(.4*hz)-1)%2==0 else -1)
			check(i.startle_count==(1 if mode in ["pass","whole_segment"] else 0),"pass detection %s/%d"%[mode,hz])
			if mode=="whole_segment":
				m.phase="idle";m.reaction="";i.advance(m,dt);i.hover(p,center-Vector2(radius+5,0),dt)
				check(i.startle_count==1,"20s cooldown preserved")
				i.advance(m,20.01);i.hover(p,center+Vector2(radius+5,0),dt)
				check(i.startle_count==2,"cooldown rearmed")
			dispose(p)

func test_species_passes():
	for species in range(16):
		for age in [0,2]:
			for hz in [30,60,144]:
				var p=make_pet(species,age);var m=p.motion;var i=p.player_interaction
				var box=p.view.visible_pet_bounds();var center=Vector2(p.position)+p.view.position+box.get_center()
				var radius=maxf(box.size.x,box.size.y)*1.2;var stride=2000.0/hz;var x=-radius-3*stride
				i.hover(p,center+Vector2(x,0),1.0/hz)
				while x<=radius+stride:
					x+=stride;i.advance(m,1.0/hz);i.hover(p,center+Vector2(x,0),1.0/hz);p.view.refresh()
				check(i.startle_count==1,"32 ages pass at each Hz %d/%d/%d"%[species,age,hz])
				dispose(p)
