extends SceneTree
func _initialize():call_deferred("run")
func run():
 if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
 var manager=preload("res://scripts/animal_pack_manager.gd").new();root.add_child(manager)
 var dir=""
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--animal-pack-dir="):dir=arg.trim_prefix("--animal-pack-dir=")
 assert(manager.mount_verified(dir.path_join("pet-cat.pck"),"cat"))
 var storage=preload("res://scripts/asset_images.gd");var count=0
 for path in storage.metadata():
  if "/cat/" not in path or "/outfits-" in path:continue
  var im=storage.load_image(path);assert(im!=null and not im.is_empty(),path);count+=1
 assert(count>=64)
 var tone=preload("res://scripts/animal_tone.gd");var im=storage.load_image("res://assets/walk-v14/cat/adult-idle.png");var tex=ImageTexture.create_from_image(im);tone.register([tex],8,"adult");assert(tex!=null)
 for stage in [0,2]:
  var m=preload("res://scripts/desktop_pet_motion.gd").new();m.species=8;m.growth_stage=stage;m.phase="playful";m.elapsed=.7;m.smooth_walk_enabled=true
  preload("res://scripts/generated_species_art.gd").sample(m)
  var key="8/"+("baby" if stage==0 else "adult");assert(preload("res://scripts/jump_gait.gd").settle_reports[key].loaded)
 print("CAT17_TEST PASS decoded=",count," jump_banks=2");quit()
