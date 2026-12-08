extends SceneTree
func _initialize():call_deferred("run")
func run():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 for stage in [0,2]:
  var m=preload("res://scripts/desktop_pet_motion.gd").new();m.species=4;m.growth_stage=stage;m.phase="playful";m.elapsed=.7;m.smooth_walk_enabled=true
  preload("res://scripts/generated_species_art.gd").sample(m)
 var out=""
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--out="):out=arg.trim_prefix("--out=")
 FileAccess.open(out,FileAccess.WRITE).store_string(JSON.stringify(preload("res://scripts/jump_gait.gd").settle_reports,"  "));quit()
