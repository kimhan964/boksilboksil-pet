extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
class FastView extends View:
	func prewarm_current_art():pass
var rows=[]
func _initialize():call_deferred("run")
func run():
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	for hz in [30,60,144]:
		for kind in ["hold","vertical","horizontal","batch"]:
			var p=Pet.new();p.menu=PopupMenu.new();p.ball_window=Window.new();p.view=FastView.new();p.view.motion=p.motion;root.add_child(p.view);p.monitor_timer=-10000
			var m=p.motion;m.autonomy=false;m.rng.seed=123;m.growth_stage=2;m.feet=Vector2(400,350);m.target=m.feet;m.bounds=Rect2(0,0,1200,800)
			p.advance_frame(0);var origin=m.feet-Vector2(0,40);p.begin_pointer(origin)
			for n in range(hz*4):
				var point=origin
				if kind=="vertical":point+=Vector2(0,-26)
				if kind=="horizontal":point+=Vector2(65,0)
				if kind=="batch":point+=Vector2(200,-100)
				p.move_pointer(point,0 if kind=="batch" and n==0 else 1.0/hz);p.advance_frame(1.0/hz)
				rows.append([hz,kind,n,p.dragging,m.carried,m.is_struggling(),m.should_drop_on_release(),m.carry_elapsed,m.feet.x,m.feet.y,p.gesture.age])
			p.release_pointer();rows.append([hz,kind,"release",m.phase,m.drop_duration,m.drop_dizzy])
			p.view.free();p.menu.free();p.ball_window.free();p.free()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):FileAccess.open(arg.trim_prefix("--out="),FileAccess.WRITE).store_string(JSON.stringify(rows))
	print("POINTER_TIMING20 PASS samples=",rows.size());quit()
