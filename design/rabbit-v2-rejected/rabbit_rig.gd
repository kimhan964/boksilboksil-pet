extends Node2D
## Authoring rig only. Runtime uses the baked RGBA frames, with no chroma key.
const ROOT=Vector2(128,232)
var parts: Dictionary={}
var rest: Dictionary={}
var head: Node2D
var body: Node2D
var baby=false
var closed=false

func texture(name: String) -> Texture2D:
	return ImageTexture.create_from_image(Image.load_from_file("res://assets/rabbit-v2/parts/"+name+".png"))

func part(id: String, source: String, parent: Node2D, at: Vector2, size: Vector2, pivot: Vector2) -> Sprite2D:
	var s=Sprite2D.new()
	s.texture=texture(source)
	s.centered=false
	s.offset=-s.texture.get_size()*pivot
	s.position=at
	s.scale=size/s.texture.get_size()
	parent.add_child(s)
	parts[id]=s
	rest[id]={"position":at,"scale":s.scale,"rotation":0.0}
	return s

func build(is_baby: bool) -> void:
	baby=is_baby
	position=ROOT
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
	body=Node2D.new()
	add_child(body)
	part("tail","tail",body,Vector2(-34,-30),Vector2(26,26),Vector2(.5,.5))
	part("arm_far","arm_far",body,Vector2(30,-64),Vector2(25,32),Vector2(.7,.12))
	part("foot_far","foot_far",body,Vector2(-18,-34),Vector2(34,47),Vector2(.5,.28))
	part("foot_near","foot_near",body,Vector2(15,-35),Vector2(37,49),Vector2(.5,.28))
	part("body","body",body,Vector2(0,-77),Vector2(74,65),Vector2(.5,0))
	part("bow","bow",body,Vector2(-27,-73),Vector2(40,28),Vector2(.75,.4))
	part("arm_near","arm_near",body,Vector2(-11,-63),Vector2(29,34),Vector2(.22,.12))
	head=Node2D.new()
	head.position=Vector2(11,-73)
	add_child(head)
	part("ear_up","ear_up",head,Vector2(-8,-64),Vector2(38,69),Vector2(.5,.93))
	part("ear_out","ear_out",head,Vector2(-29,-59),Vector2(62,56),Vector2(.80,.85))
	part("head","head",head,Vector2.ZERO,Vector2(99,86),Vector2(.48,.95))
	part("eyes_open","eyes_open",head,Vector2(17,-42),Vector2(49,21.3),Vector2(.5,.5))
	part("eyes_closed","eyes_closed",head,Vector2(17,-41),Vector2(49,10.6),Vector2(.5,.5))
	pose("idle",0.0)

func pose(action: String, phase: float) -> void:
	var t=phase*TAU
	for id in parts:
		var s: Sprite2D=parts[id]
		s.position=rest[id].position
		s.scale=rest[id].scale
		s.rotation=0
		s.visible=true
	position=ROOT
	rotation=0
	scale=Vector2.ONE
	body.position=Vector2.ZERO
	body.rotation=0
	body.scale=Vector2(.90,.89) if baby else Vector2.ONE
	head.position=Vector2(9,-68) if baby else Vector2(11,-73)
	head.rotation=0
	head.scale=Vector2.ONE
	closed=false
	var blink=phase>.82 and phase<.91
	parts.ear_up.rotation=sin(t-.3)*.025
	parts.ear_out.rotation=sin(t-.8)*.035
	parts.bow.rotation=sin(t-.6)*.018
	match action:
		"idle":
			body.scale.y*=1+sin(t)*.006
			head.position.y-=sin(t)*.45
		"walk":
			var step=sin(t)
			for id in ["foot_near","foot_far"]:
				var k=step if id=="foot_near" else -step
				parts[id].position+=Vector2(k*7,-maxf(0,k)*5)
				parts[id].rotation=k*.13
			parts.arm_near.rotation=-step*.18
			parts.arm_far.rotation=step*.16
			body.position.y=-absf(step)*1.7
			head.position.y-=absf(step)*1.7
			head.rotation=sin(t+.4)*.016
			parts.ear_up.rotation=sin(t-.8)*.07
			parts.ear_out.rotation=sin(t-1.2)*.09
		"pet","rub","groom":
			var sway=sin(t)*.055
			head.rotation=sway
			head.position.y+=1.2*(1-cos(t))
			parts.ear_up.rotation=.12+sin(t-.7)*.07
			parts.ear_out.rotation=-.12+sin(t-.9)*.09
			parts.arm_near.rotation=-.15+sin(t)*.08
			closed=true
			if action=="groom":
				parts.arm_near.rotation=-1.0+sin(t)*.15
				parts.arm_near.position+=Vector2(6,-7)
			if action=="rub":
				rotation=sin(t)*.06
		"eat","drink","toy":
			var chew=maxf(0,sin(t*2))
			head.rotation=.035+chew*.02
			head.position.y+=chew*1.3
			parts.arm_near.rotation=-.85
			parts.arm_near.position+=Vector2(5,-1-chew*.3)
			parts.arm_far.rotation=.6
			parts.arm_far.position+=Vector2(-2,0)
			parts.ear_up.rotation=.06+sin(t-.5)*.035
			blink=phase>.67 and phase<.78
		"sleep","rest":
			closed=action=="sleep"
			body.rotation=.12
			body.position+=Vector2(-5,4)
			head.position+=Vector2(17,34+sin(t)*.65)
			head.rotation=.14
			parts.ear_up.rotation=-.65
			parts.ear_out.rotation=-.4
			parts.arm_near.position+=Vector2(11,14)
			parts.arm_near.rotation=-.6
			parts.arm_far.visible=false
			parts.foot_near.position+=Vector2(7,-2)
			parts.foot_far.position+=Vector2(-5,-2)
		"carry":
			parts.foot_near.rotation=-.22+sin(t)*.09
			parts.foot_far.rotation=.23-sin(t)*.08
			parts.foot_near.position.y+=4
			parts.foot_far.position.y+=4
			parts.arm_near.rotation=-.45+sin(t)*.08
			parts.arm_far.rotation=.45-sin(t)*.08
			parts.ear_up.rotation=-.08+sin(t-.5)*.10
			head.rotation=sin(t)*.035
		"land":
			var squash=sin(phase*PI)*.045
			scale=Vector2(1+squash,1-squash)
			closed=phase>.1 and phase<.55
		"jump":
			var jump=maxf(0,sin(t))
			position.y-=jump*20
			parts.foot_near.rotation=-jump*.24
			parts.foot_far.rotation=jump*.2
			parts.arm_near.rotation=-jump*.4
			parts.arm_far.rotation=jump*.3
			parts.ear_up.rotation=-sin(t-.8)*.12
			parts.ear_out.rotation=-sin(t-1.1)*.14
		"look","sniff":
			head.rotation=sin(t)*.045
			head.position.x+=sin(t)*1.4
			if action=="sniff": head.position.y+=sin(t*2)*.8
		"wave":
			parts.arm_far.rotation=-1.4+sin(t*2)*.2
			parts.arm_far.position+=Vector2(5,-4)
			head.rotation=sin(t)*.025
		"stretch":
			var reach=sin(phase*PI)
			parts.arm_near.rotation=-reach*1.55
			parts.arm_far.rotation=reach*1.3
			head.position.y-=reach*2
			parts.ear_up.rotation=-reach*.08
			closed=reach>.6
	parts.eyes_open.visible=not (closed or blink)
	parts.eyes_closed.visible=closed or blink

func anchors() -> Dictionary:
	var mouth=to_global(head.position+head.transform.basis_xform(Vector2(24,-29)))
	var paw: Sprite2D=parts.arm_near
	var grip=paw.to_global(paw.texture.get_size()*(Vector2(.75,.80)-Vector2(.22,.12)))
	return {"mouth":[mouth.x,mouth.y],"hand":[grip.x,grip.y]}

func transition(action: String, weight: float) -> void:
	pose("idle",0)
	var nodes: Array=[self,body,head]
	for p in parts.values(): nodes.append(p)
	var starts: Array=[]
	for node in nodes: starts.append(node.transform)
	pose(action,0)
	var amount=smoothstep(0,1,weight)
	for i in range(nodes.size()):
		nodes[i].transform=starts[i].interpolate_with(nodes[i].transform,amount)
	parts.eyes_open.visible=weight<.65 or action=="rest"
	parts.eyes_closed.visible=not parts.eyes_open.visible
