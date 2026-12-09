extends SceneTree
const View=preload("res://scripts/desktop_pet_view.gd")
const Motion=preload("res://scripts/desktop_pet_motion.gd")
const Catalog=preload("res://scripts/animal_catalog.gd")
class ReviewView extends View:
	func prewarm_current_art():pass
var output=""
func _initialize():call_deferred("run")
func label_at(parent,text,point,size,color):
	var label=Label.new();label.text=text;label.position=point;label.add_theme_font_size_override("font_size",size);label.add_theme_color_override("font_color",Color(color))
	var font=SystemFont.new();font.font_names=PackedStringArray(["Malgun Gothic"]);label.add_theme_font_override("font",font);parent.add_child(label);return label
func run():
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--out="):output=arg.trim_prefix("--out=")
	if not preload("res://tests/pack_fixture.gd").mount():quit(1);return
	ProjectSettings.set_setting("commerce/enabled",false);Engine.max_fps=0
	root.position=Vector2i(-32000,-32000)
	var vp=SubViewport.new();vp.size=Vector2i(1280,824);vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	RenderingServer.set_default_clear_color(Color("faf8f3"))
	label_at(vp,"복슬복슬펫 · 춤추는 시간",Vector2(24,12),24,"59564f")
	var caption=label_at(vp,"",Vector2(24,48),15,"6d786c")
	var views=[]
	for species in range(16):
		for age in [2,0]:
			var index=species*2+(1 if age==0 else 0);var column=index%8;var row=index/8
			var m=Motion.new();m.species=species;m.growth_stage=age;m.growth_scale=.65 if age==0 else 1.0;m.autonomy=false;m.feet=Vector2(640,500);m.target=m.feet;m.satiety=90;m.hydration=90;m.energy=90
			# Alternate dressed pairs demonstrate existing garments following the body.
			m.outfit_style=1+species%3 if species%2==1 else 0;m.outfit_color=species%6
			var view=ReviewView.new();view.motion=m;view.scale=Vector2.ONE*1.4;view.position=Vector2(column*160+80-128*1.4,82+row*180+148-190*1.4);vp.add_child(view)
			label_at(vp,Catalog.NAMES[species]+(" · 아기" if age==0 else " · 성체"),Vector2(column*160+12,82+row*180+151),13,"59564f")
			m.start_dance(Rect2(0,0,1280,720));views.append(view)
	var evidence=[]
	for frame in range(128):
		var t=frame/16.0
		var part=mini(3,int(t*116.0/60.0/4.0))
		caption.text=(["살랑살랑 · 작은 통통","빙글빙글 · 반전 스텝","씰룩씰룩 · 엉덩이 흔들기","기분 좋아 · 인사하고 마무리"][part] if t<Motion.DANCE_SECONDS else "다시 편안한 일상으로")+"   |   기존 그림만 사용 · 116 BPM · candidate23 미설치 미리보기"
		for view in views:
			if frame>0:view.motion.advance(1.0/16)
			view.refresh(1.0/16)
		await process_frame;await RenderingServer.frame_post_draw
		var name="dance-%03d.png"%frame;vp.get_texture().get_image().save_png(output.path_join(name))
		evidence.append({"file":name,"seconds":t,"part":part,"phase":views[0].motion.phase})
	FileAccess.open(output.path_join("evidence.json"),FileAccess.WRITE).store_string(JSON.stringify(evidence,"  "))
	for view in views:view.free()
	print("DANCE23_PREVIEW PASS frames=",evidence.size()," pets=32");quit()
