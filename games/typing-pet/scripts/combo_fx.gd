extends Node2D
var particles=[]
var textures=[]
var aura: Sprite2D
var cooldown=0.0
var last_tier=0
var celebration=0.0
var celebration_tier=0
var beat=0.0
var judgment=0.0
var judgment_tier=0
var judgment_cooldown=0.0
var text_scale=1.0:
	set(next):
		if text_scale==next: return
		text_scale=next
		if judgment>0: queue_redraw()
func _ready():
	for i in range(4):
		var image=Image.new()
		if image.load_png_from_buffer(FileAccess.get_file_as_bytes("res://assets/combo-v2/effect-%d.png"%i))==OK:
			image.generate_mipmaps()
			textures.append(ImageTexture.create_from_image(image))
	aura=Sprite2D.new()
	aura.position=Vector2(110,91)
	aura.visible=false
	get_parent().add_child(aura)
	get_parent().move_child(aura,0)
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
func poof(center: Vector2,enabled: bool=true) -> void:
	if not enabled: return
	for i in range(3):
		particles.append({"age":0.0,"kind":2,"center":center,"direction":Vector2.from_angle(i*TAU/3-.3),"life":.32+i*.015,"seed":i})
	while particles.size()>12: particles.remove_at(0)
	queue_redraw()
func advance(dt: float,tier: int,pressed: bool,enabled: bool) -> void:
	var had_visuals=judgment>0 or beat>0 or not particles.is_empty()
	judgment=maxf(0,judgment-dt)
	judgment_cooldown=maxf(0,judgment_cooldown-dt)
	cooldown=maxf(0,cooldown-dt)
	celebration=maxf(0,celebration-dt)
	beat=maxf(0,beat-dt)
	if not enabled:
		judgment=0
		judgment_cooldown=0
		if not particles.is_empty(): particles.clear()
		if aura.visible: aura.hide()
		last_tier=0
		celebration=0
		beat=0
		if had_visuals: queue_redraw()
		return
	if pressed and tier>0 and (judgment_cooldown==0 or tier>last_tier):
		judgment=.65
		judgment_tier=tier
		judgment_cooldown=.55
	var particle_index=particles.size()-1
	while particle_index>=0:
		particles[particle_index].age+=dt
		if particles[particle_index].age>=particles[particle_index].get("life",1.1): particles.remove_at(particle_index)
		particle_index-=1
	if pressed and tier>0 and cooldown==0:
		cooldown=1.8
		for side in range(2):
			var occupied=false
			for p in particles:
				if p.kind<2 and p.side==side: occupied=true
			if not occupied: particles.append({"age":0.0,"x":16.0+side*188,"side":side,"kind":0 if tier<2 else 1,"tier":tier,"seed":side})
	if tier>last_tier and tier>=1:
		for i in range(4): particles.append({"age":0.0,"kind":3,"life":.5,"seed":i})
	while particles.size()>12: particles.remove_at(0)
	aura.hide()
	last_tier=tier
	if had_visuals or judgment>0 or beat>0 or not particles.is_empty(): queue_redraw()
func _draw() -> void:
	if judgment>0:
		var t=1-judgment/.65
		var alpha=minf(1,(1-t)*4)
		var font=preload("res://scripts/cozy_ui.gd").heading_font()
		var word=["","GOOD!","GREAT!","PERFECT!","PERFECT!"][judgment_tier]
		var base_pixels=22+judgment_tier*2+roundi(5*exp(-t*7)*sin(t*PI*4))
		var pixels=maxi(12,roundi(base_pixels*text_scale))
		while preload("res://scripts/combo_number.gd").tight_width(font,word,pixels)>200 and pixels>12: pixels-=1
		var w=preload("res://scripts/combo_number.gd").tight_width(font,word,pixels)
		var baseline=15-sin(t*PI)*3+maxf(0,font.get_ascent(pixels)-font.get_ascent(base_pixels))
		var pos=Vector2(110-w/2,baseline)
		var ink=[Color.WHITE,Color("bed5b1"),Color("f3c195"),Color("f0a8b9"),Color("efd28e")][judgment_tier]
		for letter in word:
			draw_string_outline(font,pos+Vector2(0,2),letter,HORIZONTAL_ALIGNMENT_LEFT,-1,pixels,5,Color(.32,.23,.22,alpha))
			draw_string_outline(font,pos,letter,HORIZONTAL_ALIGNMENT_LEFT,-1,pixels,3,Color(1,.97,.90,alpha))
			draw_string(font,pos,letter,HORIZONTAL_ALIGNMENT_LEFT,-1,pixels,Color(ink,alpha))
			pos.x+=font.get_string_size(letter,HORIZONTAL_ALIGNMENT_LEFT,-1,pixels).x-1.2
	for p in particles:
		if p.age<0: continue
		if p.kind==2:
			draw_poof(p)
			continue
		if p.kind==3:
			draw_sparkle(p)
			continue
		if textures.size()!=4: continue
		var t=p.age/1.1
		var pos=Vector2(p.x+sin(t*4+p.seed)*2,138-t*85)
		var width=14*( .7+.3*sin(t*PI))
		draw_texture_rect(textures[p.kind],Rect2(pos-Vector2.ONE*width/2,Vector2.ONE*width),false,Color(1,1,1,sin(PI*t)*.45))
func draw_poof(p: Dictionary) -> void:
	var t=clampf(p.age/p.life,0,1)
	var spread=1-pow(1-t,2)
	var pos=p.center+p.direction*Vector2(1,.6)*(5+12*spread)+Vector2(0,-5*t)
	var radius=(2.2+(p.seed%3)*.4)*(.85+.3*t)
	var alpha=pow(1-t,2)*.36
	var tint=Color("eee8d9") if p.seed%2==0 else Color("ccd8c0")
	draw_circle(pos,radius+2.2,Color(tint,alpha*.18),true,-1,true)
	draw_circle(pos,radius,Color(tint,alpha),true,-1,true)
	draw_circle(pos+Vector2(-.8,-1),radius*.4,Color(1,.98,.91,alpha*.65),true,-1,true)
	if p.seed%2==0:
		var highlight=pos+Vector2(radius+1,-radius)
		var length_=1.1*(1-t)
		draw_line(highlight-Vector2(length_,0),highlight+Vector2(length_,0),Color(1,.98,.91,alpha),1,true)
		draw_line(highlight-Vector2(0,length_),highlight+Vector2(0,length_),Color(1,.98,.91,alpha),1,true)

func draw_sparkle(p: Dictionary) -> void:
	var t=p.age/.5
	var pos=Vector2(56+p.seed*36,46+(p.seed%2)*9-5*t)
	var alpha=.45*(1-t)
	var radius=2.2*sin(PI*t)
	draw_line(pos-Vector2(radius,0),pos+Vector2(radius,0),Color(.91,.80,.58,alpha),1,true)
	draw_line(pos-Vector2(0,radius),pos+Vector2(0,radius),Color(.91,.80,.58,alpha),1,true)
