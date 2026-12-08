extends SceneTree
const Pet=preload("res://scripts/desktop_pet.gd")
const View=preload("res://scripts/desktop_pet_view.gd")
class FastView extends View:
	func prewarm_current_art():pass
var output=""
var bench=false
var probe=false
func _initialize():call_deferred("run")
func scalar_state(obj):
	var data={}
	for prop in obj.get_property_list():
		if not (prop.usage & PROPERTY_USAGE_SCRIPT_VARIABLE):continue
		var v=obj.get(prop.name)
		if typeof(v) in [TYPE_BOOL,TYPE_INT,TYPE_FLOAT,TYPE_STRING,TYPE_VECTOR2,TYPE_RECT2]:data[prop.name]=v
	return data
func tick(p,dt):
	p.requests.before(p,dt);p.motion.advance(dt);p.player_interaction.sync_carry_clock(p.motion);p.player_interaction.advance(p.motion,dt);p.requests.advance(p,dt)
func make_pet(s,growth):
	var p=Pet.new();p.menu=PopupMenu.new();p.view=FastView.new();p.view.motion=p.motion
	p.motion.species=s;p.motion.growth_stage=growth;p.motion.autonomy=false;p.motion.rng.seed=220021
	p.motion.satiety=100;p.motion.hydration=100;p.motion.energy=100;p.motion.affection=10
	p.motion.feet=Vector2(128,190);p.motion.target=p.motion.feet;p.motion.bounds=Rect2(0,0,1000,800)
	root.add_child(p.view);p.view.refresh()
	p.requests.cursor(p,Vector2(128,100),0);tick(p,0)
	return p
func dispose(p):
	p.view.free();p.menu.free();p.free()
func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
		if arg=="--bench":bench=true
		if arg=="--probe":probe=true
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	ProjectSettings.set_setting("commerce/enabled",false)
	var rows=[]
	if probe:
		for scenario in ["inactive","blocked_hover"]:
			var p=make_pet(0,0);p.decorating=scenario=="blocked_hover"
			for n in range(120):
				var point=Vector2(128+sin(n*TAU/30*2)*12,100)
				tick(p,1.0/30);p.view.refresh(1.0/30);p.update_hover(1.0/30,point)
				var record=[scalar_state(p.motion),scalar_state(p.requests),scalar_state(p.player_interaction),p.motion.rng.state,p.view.sprite.transform,p.view.generated_sample.get("index",-1)]
				rows.append([record,var_to_bytes(record).hex_encode()])
			dispose(p)
	elif bench:
		var p=make_pet(9,2)
		for mode in ["inactive","blocked_hover","stroke","five"]:
			var timings=[]
			for batch in range(8):
				p.requests.kind="five" if mode=="five" else "";p.requests.stage="wait";p.requests.next_at=INF
				p.motion.phase="idle";p.motion.held=mode=="stroke";p.motion.pointer_grab=mode=="stroke";p.decorating=mode=="blocked_hover"
				var start=Time.get_ticks_usec()
				for n in range(10000):
					p.requests.age=0
					if mode=="stroke":
						p.player_interaction.stroke=true;p.player_interaction.movement_at=p.player_interaction.clock;p.player_interaction.direction=1.0
					p.requests.before(p,1.0/60);p.player_interaction.advance(p.motion,1.0/60);p.requests.advance(p,1.0/60)
					p.update_hover(1.0/60,Vector2(128,100))
					if mode=="five":p.requests.wave_index(p.motion,0)
				var elapsed=Time.get_ticks_usec()-start
				if batch>0:timings.append(float(elapsed)/10000)
			rows.append({"mode":mode,"usec_per_step":timings})
		dispose(p)
	else:
		for s in range(16):
			for growth in [0,2]:
				for hz in [30,60,144]:
					for scenario in ["inactive","blocked_hover","pet","more","hug","five","watch","peace"]:
						var p=make_pet(s,growth)
						if scenario!="inactive" and scenario!="blocked_hover":p.requests.start(p,scenario)
						p.decorating=scenario=="blocked_hover"
						var hash=HashingContext.new();hash.start(HashingContext.HASH_SHA256)
						for n in range(hz*4):
							var point=Vector2(128+sin(n*TAU/hz*2)*12,100)
							if n==hz and scenario in ["pet","more","peace","hug"]:p.begin_pointer(point)
							if n>=hz and n<hz*3 and scenario in ["pet","more","peace","hug"]:p.move_pointer(Vector2(128,20) if scenario=="hug" else point,1.0/hz)
							if n==hz*3 and scenario in ["pet","more","peace","hug"]:p.release_pointer()
							tick(p,1.0/hz);p.view.refresh(1.0/hz);p.update_hover(1.0/hz,point)
							var record=[scalar_state(p.motion),scalar_state(p.requests),scalar_state(p.player_interaction),p.motion.rng.state,p.view.sprite.transform,p.view.generated_sample.get("index",-1)]
							hash.update(var_to_bytes(record))
						rows.append({"species":s,"growth":growth,"hz":hz,"scenario":scenario,"frames":hz*4,"sha256":hash.finish().hex_encode()})
						dispose(p)
	FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify(rows,"  "))
	print("EQUIVALENCE22 PASS rows=",rows.size());quit()
