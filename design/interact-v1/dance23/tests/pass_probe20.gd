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
	test_species_passes();print("PROBE ","PASS" if failures.is_empty() else "FAIL"," failures=",failures);quit(0 if failures.is_empty() else 1)

func test_pass_through():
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
	for species in [10]:
		for age in [0,2]:
			for hz in [30,60,144]:
				var p=make_pet(species,age);var m=p.motion;var i=p.player_interaction
				var box=p.view.visible_pet_bounds();var center=Vector2(p.position)+p.view.position+box.get_center()
				var radius=maxf(box.size.x,box.size.y)*1.2;var stride=2000.0/hz;var x=-radius-3*stride
				i.hover(p,center+Vector2(x,0),1.0/hz)
				while x<=radius+stride:
					x+=stride;i.advance(m,1.0/hz);i.hover(p,center+Vector2(x,0),1.0/hz);p.view.refresh()
					if hz==30:print("probe ",age," x=",x," box=",p.view.visible_pet_bounds()," frozen=",i.pass_center," entered=",i.pass_entered_at," fast=",i.previous_fast," phase=",m.phase," count=",i.startle_count)
				check(i.startle_count==1,"32 ages pass at each Hz %d/%d/%d"%[species,age,hz])
				dispose(p)

