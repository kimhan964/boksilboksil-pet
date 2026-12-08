extends SceneTree
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Art=preload("res://scripts/generated_species_art.gd")
const Catalog=preload("res://scripts/animal_catalog.gd")
func _initialize():call_deferred("run")
func run():
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	var out=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):out=arg.trim_prefix("--out=")
	for s in range(16):
		for age in ["adult","baby"]:
			var m=Motion.new();m.species=s;m.growth_stage=0 if age=="baby" else 2;m.growth_scale=.93 if age=="baby" else 1.0;m.rabbit_pilot=s==0;m.smooth_walk_enabled=s>0;m.autonomy=false;m.phase="idle"
			var im=Art.sample(m).texture.get_image()
			print(Catalog.IDS[s],"/",age," format=",im.get_format()," size=",im.get_size()," bytes=",im.get_data().size()," mipmaps=",im.has_mipmaps())
			im.convert(Image.FORMAT_RGBA8);im.save_png(out.path_join(Catalog.IDS[s]+"-"+age+".png"))
	quit()
