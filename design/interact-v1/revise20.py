from pathlib import Path
P=Path(__file__).resolve().parent
f=P/'resources/scripts/player_interaction.gd';s=f.read_text(encoding='utf-8-sig')
s=s.replace('var heart_sent=false','''var heart_sent=false
var stroke_distance=0.0
var stroked_press=false
var hold_age=0.0
var hover_point=Vector2.ZERO
var last_facing_at=-100.0
var carry_fade_at=-1.0
var carry_fade_lean=0.0
var deep_hearts=0''')
s=s.replace('stroke=false;stroke_age=0;heart_sent=false','stroke=false;stroke_age=0;heart_sent=false;stroke_distance=0;stroked_press=false;hold_age=0;carry_fade_at=-1;visual=""')
a=s.index('func move(');b=s.index('\nfunc face(',a)
s=s[:a]+'''func move(p,point: Vector2,kind: String,delta: float) -> void:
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
			direction=clampf(dx/8.0,-1,1);movement_at=clock;last_input=clock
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
	return m.carried and not m.is_struggling() and m.phase not in ["drop","dizzy","prop_use","home_use"] and not m.visit_id.begins_with("home_")
''' +s[b:]
s=s.replace('if not allowed_press:return','if not allowed_press or stroked_press:return')
s=s.replace('point.distance_to(last_point)/maxf(delta,.001)','point.distance_to(hover_point)/maxf(delta,.001)').replace('last_point=point;cursor_valid=true;gaze=0','hover_point=point;cursor_valid=true;gaze=0')
s=s.replace('var dx=point.x-center.x\n\tif absf(dx)>maxf(12,box.size.x*.18):m.facing=signf(dx)','''var dx=point.x-m.feet.x
	if absf(dx)>maxf(12,box.size.x*.18) and clock-last_facing_at>=.4 and m.facing!=signf(dx):
		m.facing=signf(dx);last_facing_at=clock''')
s=s.replace('if stroke:stroke_age+=delta','if stroke and clock-movement_at<=.6:stroke_age+=delta\n\tif clock-movement_at>.6:stroke=false')
s=s.replace('if not allowed(m):lean=0;velocity=0;gaze=0;visual=""','''if not allowed(m):
		gaze=0;visual=""
		if carry_residual(m):
			if carry_fade_at<0:carry_fade_at=clock-delta;carry_fade_lean=lean
			var t=clampf((clock-carry_fade_at)/.12,0,1)
			lean=carry_fade_lean*(1-t*t*(3-2*t));velocity=0
		else:lean=0;velocity=0;carry_fade_at=-1
	else:carry_fade_at=-1''')
s=s.replace('if stroke and m.pointer_grab and m.held:return "pet"','if stroke and clock-movement_at<=.6 and m.pointer_grab and m.held:return "pet"')
s=s.replace('if not allowed(view.motion):return','if not allowed(view.motion) and not carry_residual(view.motion):return').replace('var q=squash()','var q=squash() if not view.motion.carried else 0.0')
s=s.replace('Vector2(clampf(lean,-.0698,.0698),','Vector2(-clampf(lean,-.0698,.0698),')
f.write_text(s,encoding='utf-8')
f=P/'build20.py';s=f.read_text(encoding='utf-8-sig')
s=s.replace('player_interaction.move(self,screen_point,kind)','player_interaction.move(self,screen_point,kind,delta)')
s=s.replace(" ('\\tdragging=false\\n\\nfunc pointer_desktop_position'", " ('gesture.age>=motion.STRUGGLE_HOLD_SECONDS','player_interaction.hold_seconds(self)>=motion.STRUGGLE_HOLD_SECONDS'),\n ('\\tdragging=false\\n\\nfunc pointer_desktop_position'")
s=s.replace('\\tmotion.advance(delta)\\n\\tplayer_interaction.advance','\\tmotion.advance(delta)\\n\\tplayer_interaction.sync_carry_clock(motion)\\n\\tplayer_interaction.advance')
a=s.index(" ('func update_hover");b=s.index('])',a)
s=s[:a]+''' ('func update_hover(delta: float) -> void:\\n\\tif DisplayServer.get_name()=="headless": return', 'func update_hover(delta: float, screen_point: Vector2=Vector2.INF) -> void:\\n\\tif screen_point==Vector2.INF:\\n\\t\\tif DisplayServer.get_name()=="headless": return\\n\\t\\tscreen_point=Vector2(DisplayServer.mouse_get_position())\\n\\tplayer_interaction.hover(self,screen_point,delta)'),
 ('\\tif hovered and hover_age>.35 and motion.phase in ["idle","look"]:\\n\\t\\tvar dx=float(DisplayServer.mouse_get_position().x)-motion.feet.x\\n\\t\\tif absf(dx)>22: motion.facing=signf(dx)\\n','')''' +s[b:]
s=s.replace('unexpected_changes=[],untouched_entries=', 'resources={n:b[n] for n in names},unexpected_changes=[],untouched_entries=')
f.write_text(s,encoding='utf-8')
