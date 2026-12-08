from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'resources/scripts/player_interaction.gd';s=f.read_text(encoding='utf-8-sig')
s=s.replace('var deep_hearts=0','''var deep_hearts=0
var sweep_time=0.0
var pass_entered_at=-1.0
var pass_center=Vector2.ZERO
var pass_radius=0.0
var previous_fast=false
var startle_count=0''')
s=s.replace('func begin(p,point: Vector2) -> void:\n','func begin(p,point: Vector2) -> void:\n\tcancel_pass()\n')
a=s.index('func hover(');b=s.index('\nfunc advance(',a)
s=s[:a]+'''func cancel_pass() -> void:
	pass_entered_at=-1.0
	previous_fast=false

static func circle_crossings(start: Vector2, finish: Vector2, center: Vector2, radius: float) -> Vector2:
	var step=finish-start
	var a=step.length_squared()
	if a<.000001:return Vector2(-1,-1)
	var offset=start-center
	var b=2.0*offset.dot(step)
	var c=offset.length_squared()-radius*radius
	var discriminant=b*b-4.0*a*c
	if discriminant<=0:return Vector2(-1,-1)
	var root=sqrt(discriminant)
	return Vector2((-b-root)/(2*a),(-b+root)/(2*a))

func sweep(point: Vector2,delta: float,center: Vector2,radius: float,threshold: float,enabled: bool,buttons: bool) -> bool:
	# Freeze the circle during an armed pass: facing/art changes cannot move its edge.
	sweep_time+=maxf(0,delta)
	var previous=hover_point
	var valid=cursor_valid
	hover_point=point;cursor_valid=true
	var distance=point.distance_to(previous)
	if not valid or not enabled or buttons or delta<=0 or distance>2000:
		cancel_pass();return false
	var fast=distance/delta>threshold
	if not fast:
		cancel_pass();return false
	var origin=pass_center if pass_entered_at>=0 else center
	var r=pass_radius if pass_entered_at>=0 else radius
	var was_inside=previous.distance_squared_to(origin)<=r*r
	var inside=point.distance_squared_to(origin)<=r*r
	var crossing=circle_crossings(previous,point,origin,r)
	var completed=false
	if pass_entered_at>=0:
		if not inside:
			var exit_time=sweep_time-delta+clampf(crossing.y,0,1)*delta
			completed=crossing.y>=0 and crossing.y<=1 and exit_time-pass_entered_at<=.35+0.000001
			pass_entered_at=-1
		elif sweep_time-pass_entered_at>.35:pass_entered_at=-1
	elif not was_inside and not inside:
		# At low Hz a complete outside-to-outside pass can lie in one sample.
		completed=crossing.x>=0 and crossing.y<=1 and crossing.y>crossing.x and (crossing.y-crossing.x)*delta<=.35+0.000001
	elif not was_inside and inside and previous_fast:
		# A lone outside-to-inside jump is not enough: require a fast approach sample.
		pass_entered_at=sweep_time-delta+clampf(crossing.x,0,1)*delta
		pass_center=center;pass_radius=radius
	previous_fast=fast
	return completed

func hover(p,point: Vector2,delta: float,buttons_down: bool=false) -> void:
	var m=p.motion
	gaze=0
	var box=p.view.visible_pet_bounds()
	var center=Vector2(p.position)+p.view.position+box.get_center()
	var radius=maxf(box.size.x,box.size.y)*1.2
	var enabled=allowed(m) and m.phase=="idle" and not m.held and not p.menu.visible and not p.decorating and not p.ball_dragging and not p.feeding
	var buttons=buttons_down or m.held
	if DisplayServer.get_name()!="headless":buttons=buttons or DisplayServer.mouse_get_button_state()!=0
	var passed=sweep(point,delta,center,radius,maxf(900,box.size.x*9),enabled,buttons)
	if not enabled:return
	if passed and clock-last_startle>=20:
		show(m,"surprised",.5);last_startle=clock;startle_count+=1
		return
	if point.distance_to(center)>radius:return
	var dx=point.x-m.feet.x
	if absf(dx)>maxf(12,box.size.x*.18) and clock-last_facing_at>=.4 and m.facing!=signf(dx):
		m.facing=signf(dx);last_facing_at=clock
	gaze=clampf(dx/maxf(1,box.size.x),-1,1)*.007
	if clock-last_input>=300 and clock-last_greet>=300:
		show(m,"wave",1);last_greet=clock;last_input=clock
''' +s[b:]
f.write_text(s,encoding='utf-8')
f=P/'build20.py';s=f.read_text(encoding='utf-8-sig');s=s.replace("patch('desktop_pet.gd',[","patch('desktop_pet.gd',[\n ('func handle_input(event: InputEvent) -> void:\\n','func handle_input(event: InputEvent) -> void:\\n\\tif event is InputEventMouseButton and event.pressed: player_interaction.cancel_pass()\\n'),")
f.write_text(s,encoding='utf-8')
f=P/'tests/interact20_test.gd';s=f.read_text(encoding='utf-8-sig').replace('check(i.visual=="surprised","fast cursor startle")','check(i.visual=="","fast approach alone does not startle")')
f.write_text(s,encoding='utf-8')
