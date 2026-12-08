extends Node2D
## Authoring only. Both eyes, face, ears and scarf stay in a single texture.
const ROOT=Vector2(128,232)
const STRIDE=120.0
var baby=false
var parts={}
var rest={}
var meshes={}
var metadata={}
func palette() -> ShaderMaterial:
	var material=ShaderMaterial.new()
	material.shader=preload("res://tools/rabbit_pilot_palette.gdshader")
	return material

func texture(stage: String,name: String) -> Texture2D:
	return ImageTexture.create_from_image(Image.load_from_file("res://assets/rabbit-pilot-v1/parts/"+stage+"-"+name+".png"))

func part(stage: String,name: String,at: Vector2,size: Vector2,pivot: Vector2) -> void:
	var s=Sprite2D.new()
	s.texture=texture(stage,name)
	s.material=palette()
	s.centered=false
	s.offset=-s.texture.get_size()*pivot
	s.position=at
	s.scale=size/s.texture.get_size()
	add_child(s)
	parts[name]=s
	rest[name]=at

func leg(stage: String,name: String,at: Vector2,size: Vector2) -> void:
	var poly=Polygon2D.new()
	poly.texture=texture(stage,name)
	poly.material=palette()
	poly.position=at
	var vertices=PackedVector2Array()
	var uv=PackedVector2Array()
	var triangles=[]
	for row in range(9):
		for col in range(3):
			var ratio=Vector2(col/2.0,row/8.0)
			vertices.append((ratio-Vector2(.5,0))*size)
			uv.append(ratio*poly.texture.get_size())
	for row in range(8):
		for col in range(2):
			var i=row*3+col
			triangles.append(PackedInt32Array([i,i+1,i+4]))
			triangles.append(PackedInt32Array([i,i+4,i+3]))
	poly.polygon=vertices
	poly.uv=uv
	poly.polygons=triangles
	poly.internal_vertex_count=vertices.size()-4
	add_child(poly)
	parts[name]=poly
	rest[name]=at
	meshes[name]={"vertices":vertices,"height":size.y}

func build(stage: String) -> void:
	baby=stage=="baby"
	position=ROOT
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
	part(stage,"tail",Vector2(-38,-38),Vector2(27,27),Vector2(.5,.5))
	leg(stage,"leg_far",Vector2(20,-55),Vector2(44,55))
	leg(stage,"leg_near",Vector2(-16,-59),Vector2(48,59))
	part(stage,"body",Vector2(0,-86),Vector2(86,70),Vector2(.5,0))
	part(stage,"head",Vector2(3,-72),Vector2(144,146),Vector2(.5,1))
	if baby:
		rest.body=Vector2(0,-80)
		parts.body.scale*=Vector2(.92,.86)
		rest.head=Vector2(4,-67)
		parts.head.scale*=Vector2(1.02,.98)
	pose(0,0)

static func foot(phase: float) -> Vector3:
	var p=fposmod(phase,1.0)
	# Half a cycle planted: constant backwards velocity exactly cancels travel.
	if p<.5: return Vector3(STRIDE*(.25-p),0,1)
	var u=(p-.5)*2
	# Hermite swing joins the planted velocity continuously at both contacts.
	var x=(-2*u*u*u+3*u*u)*(STRIDE*.5)-STRIDE*.25
	x+=(u*u*u-2*u*u+u)*(-STRIDE*.5)+(u*u*u-u*u)*(-STRIDE*.5)
	return Vector3(x,-12*pow(sin(u*PI),2),0)

func pose(phase: float,strength: float,settle: bool=false) -> void:
	var bob=-1.6*(1-cos(phase*TAU*2))*.5*strength
	var contacts=[]
	for index in range(2):
		var name="leg_near" if index==0 else "leg_far"
		var f=foot(phase+index*.5)
		var shift=Vector2(f.x*strength,f.y*strength)
		if settle: shift.y-=sin((1-strength)*PI)*6
		var mesh: Dictionary=meshes[name]
		var points=PackedVector2Array()
		for v in mesh.vertices:
			var lower=smoothstep(.10,.68,v.y/mesh.height)
			points.append(v+shift*lower+Vector2(0,bob*(1-lower)))
		parts[name].polygon=points
		parts[name].position=rest[name]
		contacts.append({"name":name,"planted":f.z>0.5 and strength==1.0,"sole":[rest[name].x+shift.x,shift.y]})
	parts.body.position=rest.body+Vector2(0,bob)
	parts.body.rotation=sin(phase*TAU)*.009*strength
	parts.head.position=rest.head+Vector2(sin(phase*TAU-.25)*.4*strength,bob*.75)
	parts.head.rotation=sin(phase*TAU-.3)*.004*strength
	parts.tail.position=rest.tail+Vector2(sin(phase*TAU-.6)*1.1,bob)*strength
	parts.tail.rotation=sin(phase*TAU-.7)*.035*strength
	metadata={"phase":phase,"strength":strength,"contacts":contacts,"face_scale":parts.head.scale,"root":[128,232]}
