from pathlib import Path
P=Path(__file__).resolve().parent;f=P/'tests/interact20_revision_test.gd';s=f.read_text(encoding='utf-8-sig')
s=s.replace('\tvar out={"checks":checks', '\ttest_pass_through()\n\tvar out={"checks":checks')
s+='''
func test_pass_through():
	for hz in [30,60,144]:
		for mode in ["pass","approach_stop","decelerate","click","middle_click","buttons","teleport","whole_segment","huge_jump","timeout"]:
			var p=make_pet();var m=p.motion;var i=p.player_interaction
			var box=p.view.visible_pet_bounds();var center=Vector2(p.position)+p.view.position+box.get_center();var radius=maxf(box.size.x,box.size.y)*1.2
			var dt=1.0/hz;var stride=2000.0*dt
			if mode in ["teleport","whole_segment","huge_jump"]:
				i.hover(p,center-Vector2(radius+5,0),dt)
				check(i.startle_count==0,"first sample ignored")
				if mode=="teleport":
					i.advance(m,dt);i.hover(p,center,dt)
					check(i.startle_count==0,"outside-inside teleport ignored")
					i.advance(m,dt);i.hover(p,center+Vector2(radius+5,0),dt)
				elif mode=="whole_segment":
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
'''
f.write_text(s,encoding='utf-8')
