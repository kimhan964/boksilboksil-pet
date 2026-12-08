extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Art=preload("res://scripts/generated_species_art.gd")
const Catalog=preload("res://scripts/animal_catalog.gd")
var failures=[]
var checks=0
var output=""
func check(ok:bool,msg:String):
	checks+=1
	if not ok:failures.append(msg)
func digest(tex:Texture2D)->String:
	var ctx=HashingContext.new();ctx.start(HashingContext.HASH_SHA256);ctx.update(tex.get_image().get_data());return ctx.finish().hex_encode()
func make(s:int,age:String):
	var m=Motion.new();m.species=s;m.growth_stage=0 if age=="baby" else 2;m.growth_scale=.93 if age=="baby" else 1.0
	m.rabbit_pilot=s==0;m.smooth_walk_enabled=s>0;m.autonomy=false;m.phase="idle";return m
func _initialize():call_deferred("run")
func run():
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	ProjectSettings.set_setting("commerce/enabled",false)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
	var dynamic_art=load("res://scripts/generated_species_art.gd")
	var candidate=FileAccess.file_exists("res://scripts/idle19_art.gd")
	var Idle=load("res://scripts/idle19_art.gd") if candidate else null
	var evidence={}
	var varied=[]
	for s in range(16):
		for age in ["adult","baby"]:
			var label=Catalog.IDS[s]+"/"+age
			var m=make(s,age)
			var first=Art.sample(m)
			var entry={"first_sha256":digest(first.texture),"actions":{}}
			if candidate and not (s==0 and age=="adult"):
				check(first.get("idle19",false) and first.index==0,label+" frame0")
				var cycle=float(Idle.data(s,age).cycle_seconds)
				var cels=Idle.frames(s,age)
				check(cels.size()==60,label+" 60 cells")
				var delay=float(m.get_meta("idle19_state").delay);varied.append(delay)
				var indices=[]
				for i in range(60):
					m.elapsed=delay+(i+.01)*cycle/60.0
					var sm=Art.sample(m);indices.append(sm.index)
					check(sm.index==i,label+" progression "+str(i))
					check(sm.texture==cels[i],label+" frame source")
				m.elapsed=delay+cycle+.001
				check(Art.sample(m).index==0,label+" cycle")
				m.elapsed=delay+cycle+cycle*20.01/60.0
				var breathing=Art.sample(m)
				check(breathing.index==20,label+" breath")
				m.phase="wander";m.elapsed=0;m.walk_phase=.13
				var walk=Art.sample(m)
				check(walk.action=="walk" and walk.get("idle19_transition",false),label+" immediate walk")
				check(walk.texture==dynamic_art.legacy_sample19(m).texture,label+" unchanged walk source")
				m.elapsed=.17
				check(not Art.sample(m).get("idle19_transition",false),label+" transition release")
				m.phase="idle";m.elapsed=0
				check(Art.sample(m).index==0,label+" reentry")
				var save_root=Idle.root;Idle.root="res://missing-idle19/";Idle.banks.clear();Idle.specs.clear();Idle.fields.clear();Idle.failures.clear()
				var fallback=Art.sample(m)
				check(not fallback.get("idle19",false) and fallback.texture==dynamic_art.legacy_sample19(m).texture,label+" missing fallback")
				Idle.root=save_root;Idle.banks.clear();Idle.specs.clear();Idle.fields.clear();Idle.failures.clear()
				# Actually exercise decoder failure, confined to this run's isolated user://.
				Idle.root="user://idle19-corrupt/"
				var bad_path=Idle.root+Idle.key(s,age)+".png"
				DirAccess.make_dir_recursive_absolute(bad_path.get_base_dir())
				FileAccess.open(bad_path,FileAccess.WRITE).store_string("not a PNG")
				Idle.specs[Idle.key(s,age)]={"cycle_seconds":cycle}
				check(not Art.sample(m).get("idle19",false),label+" corrupt PNG fallback")
				check(Idle.failures.has(Idle.key(s,age)),label+" failed decode cached")
				Idle.root=save_root;Idle.failures.clear();Idle.specs.clear();Idle.banks.clear();Idle.fields.clear()
				entry.cycle=cycle;entry.indices=indices
			for phase in ["wander","look","sniff","stretch","groom","rub","eat","drink","signature","doze","relax","pet"]:
				m=make(s,age);m.phase=phase;m.elapsed=.43;m.walk_phase=.23
				if phase=="eat":m.food_id=Catalog.DEFAULT_MEALS[s];m.visit_id="bowl"
				if phase=="drink":m.visit_id="water"
				var sm=Art.sample(m)
				entry.actions[phase]={"hash":digest(sm.texture),"index":sm.index,"height":sm.height,"action":sm.action}
				if candidate:check(not sm.get("idle19",false),label+" nonidle "+phase)
			evidence[label]=entry
	if candidate:check(varied.max()-varied.min()>.1,"per-instance phase diversity")
	FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify({"candidate":candidate,"checks":checks,"failures":failures,"species":evidence},"  "))
	for f in failures:push_error(f)
	print("IDLE19_TEST ", "PASS" if failures.is_empty() else "FAIL"," checks=",checks," failures=",failures.size())
	quit(0 if failures.is_empty() else 1)
