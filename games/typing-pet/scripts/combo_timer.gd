extends Control
var background=StyleBoxFlat.new()
var fill=StyleBoxFlat.new()
var value=0.0:
	set(next):
		var clamped=clampf(next,0,1)
		if value==clamped: return
		value=clamped
		fill.bg_color=fill_color()
		queue_redraw()
func _init() -> void:
	background.bg_color=Color("ece4d7")
	background.set_corner_radius_all(4)
	fill.bg_color=fill_color()
	fill.set_corner_radius_all(4)
func fill_color() -> Color:
	if value<.3: return Color("d5a19a")
	if value<.65: return Color("e6c56c")
	return Color("a5b997")
func _draw():
	draw_style_box(background,Rect2(Vector2.ZERO,size))
	if value>0:
		draw_style_box(fill,Rect2(Vector2.ZERO,Vector2(size.x*value,size.y)))
