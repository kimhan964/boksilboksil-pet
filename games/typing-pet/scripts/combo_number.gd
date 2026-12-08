extends Control
# Native rendering inspired by the supplied desktop app's per-key pop timing.
var count=0
var tier=0
var elapsed=1.0
var clock=0.0
var text_scale=1.0
var effects=true
var direction=1.0
func advance(dt: float,value: int,level: int,pressed: bool,scale_: float,enabled: bool):
	var changed=count!=value or tier!=level or text_scale!=scale_ or effects!=enabled
	var was_animating=effects and elapsed<.24
	count=value
	tier=level
	text_scale=scale_
	effects=enabled
	elapsed+=dt
	clock+=dt
	if pressed and enabled:
		elapsed=0
		direction=-direction
	if changed or was_animating or (effects and (elapsed<.24 or tier==4)): queue_redraw()
func _draw():
	var font=preload("res://scripts/cozy_ui.gd").heading_font()
	var t=clampf(elapsed/.24,0,1)
	var pop=(.30*exp(-t*5)*cos(t*PI*2)) if effects and t<1 else 0.0
	var base=clampf((44+tier*2)*text_scale,44,52)
	var pixels=mini(56,roundi(base*(1+pop)))
	var number=str(count)
	while tight_width(font,number,pixels)>size.x-16 and pixels>16: pixels-=1
	var w=tight_width(font,number,pixels)
	var jump=sin(t*PI)*6 if effects and t<1 else 0
	var pos=Vector2((size.x-w)/2,60-jump*.15)
	var fill=[Color("fff6dc"),Color("ffd1db"),Color("ffc785"),Color("f294a1"),Color("eed29c")][tier]
	if tier==4 and effects: fill=Color.from_hsv(fmod(clock*.25,1),.36,1)
	if effects and t<.75:
		tight_text(font,pos+Vector2(direction*3,4),number,pixels,Color(fill,.20*(1-t)),7)
	tight_text(font,pos+Vector2(0,3),number,pixels,Color("604941"),5)
	tight_text(font,pos,number,pixels,Color("604941"),4)
	tight_text(font,pos,number,pixels,fill)
	var caption="COMBO"
	var caption_size=maxi(12,roundi(12*text_scale))
	var cw=font.get_string_size(caption,HORIZONTAL_ALIGNMENT_LEFT,-1,caption_size).x
	draw_string_outline(font,Vector2((size.x-cw)/2,18),caption,HORIZONTAL_ALIGNMENT_LEFT,-1,caption_size,3,Color("fff9ef"))
	draw_string(font,Vector2((size.x-cw)/2,18),caption,HORIZONTAL_ALIGNMENT_LEFT,-1,caption_size,Color("846457"))

static func tight_width(font: Font,text: String,pixels: int) -> float:
	var width=0.0
	for letter in text: width+=font.get_string_size(letter,HORIZONTAL_ALIGNMENT_LEFT,-1,pixels).x-1.2
	return width+1.2
func tight_text(font: Font,pos: Vector2,text: String,pixels: int,color: Color,outline: int=0):
	for letter in text:
		if outline>0: draw_string_outline(font,pos,letter,HORIZONTAL_ALIGNMENT_LEFT,-1,pixels,outline,color)
		else: draw_string(font,pos,letter,HORIZONTAL_ALIGNMENT_LEFT,-1,pixels,color)
		pos.x+=font.get_string_size(letter,HORIZONTAL_ALIGNMENT_LEFT,-1,pixels).x-1.2
