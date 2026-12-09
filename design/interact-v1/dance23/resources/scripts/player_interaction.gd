extends RefCounted
## Transient player gestures. Never awards rewards or writes save data.
const ALLOWED_PHASES=["idle","look","pet","react","wander","chase","return","greet","wave"]
const CARRY_EXCLUDED_PHASES=["drop","dizzy","prop_use","home_use"]
var clock=0.0
var last_input=0.0
var last_greet=-300.0
var last_startle=-20.0
var clicks=[]
var paired_at=-100.0
var previous_click=-100.0
var last_point=Vector2.ZERO
var cursor_valid=false
var stroke=false
var stroke_age=0.0
var movement_at=-100.0
var direction=0.0
var lean=0.0
var velocity=0.0
var gaze=0.0
var pulse_at=-100.0
var pulse_size=0.0
var visual=""
var visual_until=0.0
var allowed_press=true
var region="head"
var press_point=Vector2.ZERO
var heart_sent=false
var stroke_distance=0.0
var stroked_press=false
var hold_age=0.0
var hover_point=Vector2.ZERO
var last_facing_at=-100.0
var carry_fade_at=-1.0
var carry_fade_lean=0.0
var deep_hearts=0
var sweep_time=0.0
var pass_entered_at=-1.0
var pass_center=Vector2.ZERO
var pass_radius=0.0
var previous_fast=false
var startle_count=0
var button_since_sample=false

func allowed(m) -> bool:
	return not m.carried and not m.prop_dragging and not m.is_struggling() and m.silly_kind.is_empty() and not m.personality_active and m.social_kind.is_empty() and not m.visit_id.begins_with("home_") and m.phase in ALLOWED_PHASES

func part(point: Vector2, box: Rect2, facing: float) -> String:
	var p=(point-box.position)/box.size.max(Vector2.ONE)
	if p.y<=.36: return "head"
	var x=p.x if facing>0 else 1.0-p.x
	return "rear" if x<.24 else "belly"

func begin(p,point: Vector2) -> void:
	pointer_button()
	allowed_press=allowed(p.motion) and not p.decorating and not p.menu.visible
	last_input=clock;press_point=point;last_point=point
	stroke=false;stroke_age=0;heart_sent=false;stroke_distance=0;stroked_press=false;hold_age=0;carry_fade_at=-1;visual=""
	if p.view:
		region=part(point-Vector2(p.position)-p.view.position,p.view.visible_pet_bounds(),p.motion.facing)

func move(p,point: Vector2,kind: String,delta: float) -> void:
	var distance=point.distance_to(last_point)
	var dx=point.x-last_point.x
	last_point=point
	hold_age+=maxf(0,delta)
	if p.dragging:return
	if kind=="drag":
		# A distance lift after rubbing starts a fresh carry clock, never 10s old.
		if stroked_press:p.motion.carry_elapsed=0
		stroke=false
		return
	stroke_distance+=distance
	if kind=="stroke" and allowed_press and stroke_distance>=6.0:
		stroked_press=true
		if distance>.05:
			stroke=true;hold_age=0;p.motion.carry_elapsed=0
			direction=signf(dx) if absf(dx)>.05 else direction;movement_at=clock;last_input=clock
			if stroke_age>=2.0 and not heart_sent:
				heart_sent=true;deep_hearts+=1
				if p.view:p.view.dizzy_effects.burst("heart",(point-Vector2(p.position)-p.view.position).clamp(Vector2(16,20),Vector2(240,200)),8)
	if stroked_press and clock-movement_at>.6:stroke=false

func hold_seconds(p) -> float:
	return hold_age if stroked_press else p.gesture.age

func sync_carry_clock(m) -> void:
	# Ordinary presses/drags keep the original advance() clock exactly.
	if stroked_press and m.pointer_grab and m.held and not m.carried:
		m.carry_elapsed=hold_age

func carry_residual(m) -> bool:
	return m.carried and not m.is_struggling() and m.phase not in CARRY_EXCLUDED_PHASES and not m.visit_id.begins_with("home_")

func face(m,point: Vector2) -> void:
	var dx=point.x-m.feet.x
	if absf(dx)>12.0: m.facing=signf(dx)

func show(m,kind: String,duration: float) -> void:
	visual=kind;visual_until=clock+duration
	if kind in ["happy","angry","surprised"]:m.react(kind,duration)
	elif kind=="wave":m.react("greet",duration)

func release(p,was_drag: bool) -> void:
	stroke=false;stroke_age=0;last_input=clock
	if was_drag:
		if p.motion.phase not in ["drop","dizzy"] and not p.furniture_drop_accepted:
			pulse_at=clock;pulse_size=.035
		return
	if not allowed_press or stroked_press:return
	pulse_at=clock;pulse_size=.018
	clicks.append(clock)
	while not clicks.is_empty() and clock-float(clicks[0])>4.0:clicks.pop_front()
	var recent=0
	for t in clicks:
		if clock-float(t)<=1.5:recent+=1
	# Threshold gestures win over a pair; pairs do not consume burst history.
	if clicks.size()>=8:
		show(p.motion,"angry",2.0);clicks.clear();paired_at=clock
	elif recent>=4:
		show(p.motion,"happy",1.1);pulse_size=.04;paired_at=clock
	elif clock-previous_click<=.35 and previous_click>paired_at:
		face(p.motion,last_point);show(p.motion,"wave",1.0);paired_at=clock
	elif region=="rear":
		face(p.motion,last_point);show(p.motion,"surprised",.65)
	elif region=="belly":show(p.motion,"happy",.65)
	previous_click=clock

func pointer_button() -> void:
	button_since_sample=true
	cancel_pass()

func cancel_pass() -> void:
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
	var clicked=button_since_sample
	button_since_sample=false
	if not valid or not enabled or buttons or clicked or delta<=0:
		cancel_pass();return false
	var distance=point.distance_to(previous)
	if distance>2000:
		cancel_pass();return false
	var fast=distance/delta>threshold
	if not fast:
		cancel_pass();return false
	var origin=pass_center if pass_entered_at>=0 else center
	var r=pass_radius if pass_entered_at>=0 else radius
	var edge_squared=(r+.001)*(r+.001) # Stable float boundary before facing changes.
	var was_inside=previous.distance_squared_to(origin)<=edge_squared
	var inside=point.distance_squared_to(origin)<=edge_squared
	var crossing=circle_crossings(previous,point,origin,r+.001)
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
	var enabled=allowed(m) and m.phase=="idle" and not m.held and not p.menu.visible and not p.decorating and not p.ball_dragging and not p.feeding
	if not enabled:
		# Preserve sweep clocks, cursor history and button consumption without geometry.
		sweep(point,delta,Vector2.ZERO,0,0,false,false)
		return
	var box=p.view.visible_pet_bounds()
	var center=Vector2(p.position)+p.view.position+box.get_center()
	var radius=maxf(box.size.x,box.size.y)*1.2
	var buttons=buttons_down or m.held
	if DisplayServer.get_name()!="headless":buttons=buttons or DisplayServer.mouse_get_button_state()!=0
	var passed=sweep(point,delta,center,radius,maxf(900,box.size.x*9),enabled,buttons)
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

func advance(m,delta: float) -> void:
	clock+=maxf(0,delta)
	if stroke and clock-movement_at<=.6:stroke_age+=delta
	if clock-movement_at>.6:stroke=false
	if m.carried or m.is_struggling():stroke=false
	var can_interact=allowed(m)
	var target=0.0
	if stroke and clock-movement_at<.12:
		target=direction*(.045 if stroke_age<2 else .065)
	elif can_interact and not m.held:target=gaze
	if m.has_meta("requests21"):
		var deep=m.get_meta("requests21").deep_target(m,self)
		if deep!=0:target=deep
	# Exact critically damped spring, independent of frame subdivision.
	if lean!=target or velocity!=0:
		var w=18.0
		var e=lean-target
		var c=velocity+w*e
		var decay=exp(-w*delta)
		lean=target+(e+c*delta)*decay
		velocity=(velocity-w*c*delta)*decay
	if target==0 and absf(lean)<.00001 and absf(velocity)<.0001:lean=0;velocity=0
	if not can_interact:
		gaze=0;visual=""
		if carry_residual(m):
			if carry_fade_at<0:carry_fade_at=clock-delta;carry_fade_lean=lean
			var t=clampf((clock-carry_fade_at)/.12,0,1)
			lean=carry_fade_lean*(1-t*t*(3-2*t));velocity=0
		else:lean=0;velocity=0;carry_fade_at=-1
	else:carry_fade_at=-1
	if clock>=visual_until:visual=""
	if not m.has_meta("interaction20") or m.get_meta("interaction20")!=self:m.set_meta("interaction20",self)

func action(m) -> String:
	if not allowed(m):return ""
	if stroke and clock-movement_at<=.6 and m.pointer_grab and m.held:return "pet"
	if visual=="wave":return "wave"
	return ""

func squash() -> float:
	var age=clock-pulse_at
	return pulse_size*sin(age*PI/.32)*exp(-age*3) if age>=0 and age<.32 else 0.0

func apply(view) -> void:
	if not allowed(view.motion) and not carry_residual(view.motion):return
	var q=squash() if not view.motion.carried else 0.0
	if lean==0 and q==0:return
	# Foot-line-preserving shear: all points on the sole line remain fixed.
	# OutfitLayer uses this exact sprite transform, including embedded ribbons.
	var used=preload("res://scripts/texture_metrics.gd").used_rect(view.sprite.texture)
	var foot=view.sprite.transform*Vector2(used.get_center().x,used.end.y)
	var basis=Transform2D(Vector2(1,0),Vector2(-clampf(lean,-.0698,.0698),1-clampf(q,0,.04)),Vector2.ZERO)
	basis.origin=foot-basis*foot
	view.sprite.transform=basis*view.sprite.transform


