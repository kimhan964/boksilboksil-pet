extends SceneTree
func _initialize():
 var c=preload("res://scripts/cozy_ui.gd").theme()
 assert(c.default_font.get_string_size("복슬복슬 친구").x>0)
 print("UI14_FONT_OK ",c.default_font.get_font_name())
 var m=preload("res://scripts/main.gd").new();m.free()
 print("UI14_SMOKE PASS");quit()
