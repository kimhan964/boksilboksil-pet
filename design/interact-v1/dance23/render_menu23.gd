extends SceneTree
class Host extends Node:
	var species=0
	var state=preload("res://scripts/pet_state.gd").new()
	var view
	var menu
	var motion=preload("res://scripts/desktop_pet_motion.gd").new()
	func menu_action(_id):pass
func _initialize():call_deferred("run")
func run():
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	root.position=Vector2i(-32000,-32000);root.size=Vector2i(600,850);root.gui_embed_subwindows=true
	var host=Host.new();root.add_child(host)
	host.menu=preload("res://scripts/friend_menu.gd").new();host.menu.force_native=false;host.add_child(host.menu)
	for entry in [[38,"놀이감 꺼내기"],[23,"마우스 따라오기"],[39,"놀이 안내"],[950,"춤추기"]]:host.menu.add_item(entry[1],entry[0])
	var req=preload("res://scripts/pet_requests.gd").new();req.install_menu(host)
	host.menu.heading.text="모루 · 토끼";host.menu.detail.text="함께하는 시간"
	host.menu.about_to_popup.disconnect(host.menu.prepare)
	host.menu.popup(Rect2i(20,20,560,800));host.menu.rebuild()
	await process_frame;await process_frame;await RenderingServer.frame_post_draw
	var out=""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):out=arg.trim_prefix("--out=")
	root.get_texture().get_image().save_png(out)
	var found=false
	for node in host.menu.body.get_children():
		if node is Button and node.text=="춤추기":
			found=true;var seen=[false];host.menu.id_pressed.connect(func(id):seen[0]=id==950);node.pressed.emit();await process_frame
			assert(seen[0],"menu dispatch 950")
	assert(found,"dance menu visible")
	print("DANCE23_MENU PASS visible button and dispatch 950");quit()
