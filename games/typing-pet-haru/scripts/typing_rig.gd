extends Node2D
const C=preload("res://scripts/catalog.gd")
const UNIT=200.0/1024.0
var available=false
var keyboard_y=.744
var base_texture: Texture2D
var paws: Array[Sprite2D]=[]
var centers: Array[Vector2]=[]
var colors: Array[Color]=[]
var radii: Array[Vector2]=[]
var eye_bounds: Array[Rect2]=[]
var cheek_bounds: Array[Rect2]=[]
var ages=[1.0,1.0]
var offsets=[Vector2.ZERO,Vector2.ZERO]
var scale_factors=[Vector2.ONE,Vector2.ONE]
var taps=[0.0,0.0]
var queue: Array[int]=[]
var next_hand=0
var since_input=1.0
var beat_clock=1.0
var clock=0.0
var twitch_wait=6.0
var twitch_age=1.0
var combo_lift=0.0
var combo_squash=0.0
var body_angle=0.0
var compression=0.0
var ears=Vector2.ZERO
var amplitude=1.0
var species=0
var tone=Vector4(0,1,0,0)
var shift=Vector3.ZERO
var rng=RandomNumberGenerator.new()
var jitter=[0.0,0.0]
func _init():
 rng.randomize()
 for i in range(2):
  var paw=Sprite2D.new()
  paw.name="PawLeft" if i==0 else "PawRight"
  paw.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
  var mat=ShaderMaterial.new()
  mat.shader=preload("res://scripts/tone.gdshader")
  mat.set_shader_parameter("paw_palette",true)
  paw.material=mat
  add_child(paw)
  paws.append(paw)
func read_texture(path: String) -> Texture2D:
 if not FileAccess.file_exists(path): return null
 var im=Image.new()
 if im.load_png_from_buffer(FileAccess.get_file_as_bytes(path))!=OK: return null
 im.generate_mipmaps()
 return ImageTexture.create_from_image(im)
func configure(id: int) -> bool:
 species=id
 var folder=C.folder(id)+"/rig/"
 available=false
 visible=false
 if not FileAccess.file_exists(folder+"rig.json"): return false
 var data=JSON.parse_string(FileAccess.get_file_as_string(folder+"rig.json"))
 if not data is Dictionary or not data.has("centers"): return false
 # A source replacement must be rebuilt, never silently reuse a stale rig.
 if data.get("source_sha256","")!=FileAccess.get_sha256(C.folder(id)+"/idle.png"): return false
 base_texture=read_texture(folder+"base.png")
 paws[0].texture=read_texture(folder+"paw_l.png")
 paws[1].texture=read_texture(folder+"paw_r.png")
 if base_texture==null or paws[0].texture==null or paws[1].texture==null: return false
 keyboard_y=data.get("keyboard_y",.744)
 centers.clear()
 colors.clear()
 radii.clear()
 eye_bounds.clear()
 cheek_bounds.clear()
 for i in range(2):
  centers.append(Vector2(data.centers[i][0],data.centers[i][1])*200+Vector2(10,0))
  colors.append(Color(data.colors[i]))
  radii.append(Vector2(data.radii[i][0],data.radii[i][1])*UNIT)
  for pair in [["eye",eye_bounds],["cheek",cheek_bounds]]:
   var rect=data.face[i][pair[0]]
   pair[1].append(Rect2(Vector2(rect[0],rect[1])*UNIT+Vector2(10,0),Vector2(rect[2],rect[3])*UNIT))

  var uv=Vector2(data.centers[i][0],data.centers[i][1])-Vector2.ONE*80/1024
  paws[i].material.set_shader_parameter("color_region",Vector4(uv.x,uv.y,160.0/1024,160.0/1024))
 available=true
 visible=true
 reset()
 return true
func reset():
 ages=[1.0,1.0]
 offsets=[Vector2.ZERO,Vector2.ZERO]
 taps=[0.0,0.0]
 queue.clear()
 since_input=1
 beat_clock=1
 next_hand=0
 combo_lift=0
 combo_squash=0
 body_angle=0
 compression=0
 ears=Vector2.ZERO
 clock=0
 twitch_age=1
 twitch_wait=rng.randf_range(5,9)
 update_pose()
func cosmetics(value: Vector4,tint: Vector3):
 tone=value
 shift=tint
 for paw in paws:
  paw.material.set_shader_parameter("balance",tone)
  paw.material.set_shader_parameter("shift",shift)
 queue_redraw()
func trigger(hand: int):
 ages[hand]=0
 jitter[hand]=rng.randf_range(3.05,5)*(-1 if hand==0 else 1)
 beat_clock=0
func advance(dt: float,keys: int,tier: int,paused: bool):
 if not available or paused: return
 clock+=dt
 since_input=0 if keys>0 else since_input+dt
 beat_clock+=dt
 for i in range(2): ages[i]+=dt
 amplitude=1.0+.25*clampf(tier/4.0,0,1)
 if keys>0:
  for i in range(mini(keys,8)):
   if queue.size()<4: queue.append(next_hand)
   next_hand=1-next_hand
 if since_input>.08: queue.clear()
 if not queue.is_empty() and beat_clock>=.085: trigger(queue.pop_front())
 twitch_wait-=dt
 twitch_age+=dt
 if twitch_wait<=0 and since_input>.3:
  twitch_age=0
  twitch_wait=rng.randf_range(5,9)
 update_pose()
func body_point(point: Vector2) -> Vector2:
 var pivot=Vector2(110,keyboard_y*200)
 var weight=1-smoothstep(keyboard_y*200-14.8,keyboard_y*200,point.y)
 var d=point-pivot
 d.x*=1+combo_squash*weight
 d.y*=(1-compression*weight)*(1-combo_squash*weight)
 return pivot+d.rotated(body_angle*weight)-Vector2(0,combo_lift*weight)
func face_transform() -> Transform2D:
 var pivot=Vector2(110,keyboard_y*200)
 var t=Transform2D(body_angle,Vector2(1+combo_squash,(1-compression)*(1-combo_squash)),0,Vector2.ZERO)
 t.origin=pivot-t*pivot-Vector2(0,combo_lift)
 return t
func update_pose():
 var impulses=[0.0,0.0]
 for i in range(2):
  var t=ages[i]
  var lift=0.0
  var strike=0.0
  if t<.08: lift=8*sin(t/.08*PI/2)
  elif t<.13: lift=lerpf(8,-2,smoothstep(.08,.13,t))
  elif t<.24: strike=sin((t-.13)/.11*PI); lift=-2*(1-smoothstep(.13,.24,t))
  var envelope=clampf(1-t/.24,0,1)
  impulses[i]=sin(clampf(t/.24,0,1)*PI)*envelope
  offsets[i]=Vector2(jitter[i]*clampf(maxf(lift,0)/8,0,1),-minf(8,lift*amplitude))
  taps[i]=strike
  scale_factors[i]=Vector2(1.2+maxf(lift,0)/8*.08+strike*.20,1.2+maxf(lift,0)/8*.08-strike*.20)
 body_angle=deg_to_rad(4.3)*(impulses[1]-impulses[0])*amplitude
 var breath=.01*sin(clock*TAU/4) if since_input>.25 else 0.0
 compression=maxf(taps[0],taps[1])*.04*amplitude+breath
 ears=Vector2(impulses[0]-impulses[1]*.35,impulses[1]-impulses[0]*.35)*deg_to_rad(18)*amplitude
 if twitch_age<.5 and since_input>.3: ears+=Vector2(1,-.4)*sin(twitch_age*TAU*4)*exp(-twitch_age*7)*.10
 for i in range(2):
  paws[i].position=centers[i]+offsets[i]+Vector2(0,-impulses[1-i]*3-combo_lift*.75)
  # Keep a complete paw close to the fixed keyboard; no arm or wrist cutout.
  var bottom=keyboard_y*200-2
  paws[i].position.y=maxf(paws[i].position.y,bottom-radii[i].y*scale_factors[i].y)
  paws[i].scale=Vector2.ONE*UNIT*scale_factors[i]
  if eye_bounds.size()==2:
   var eye=face_transform()*eye_bounds[i]
   var cheek=body_point(cheek_bounds[i].get_center())
   var min_top=maxf(eye.end.y+2,cheek.y+1)
   paws[i].position.y=maxf(paws[i].position.y,min_top+radii[i].y*scale_factors[i].y)
   offsets[i].y=paws[i].position.y-centers[i].y+impulses[1-i]*3+combo_lift*.75

 queue_redraw()
func grade(c: Color,y: float) -> Color:
 var lum=c.r*.299+c.g*.587+c.b*.114
 var pigment=smoothstep(.22,.43,lum)
 var character=1-smoothstep(.70,.76,y)
 var graded=Color(lum,lum,lum).lerp(c,tone.y)
 var lift=tone.x*4*lum*(1-lum)*(1-smoothstep(.78,.94,lum))+tone.z*smoothstep(.82,.95,lum)
 graded+=Color(lift+tone.w,lift+tone.w*.2,lift-tone.w*.65,0)
 var result=c.lerp(graded,character*pigment)
 var mask=smoothstep(.20,.42,lum)*(1-smoothstep(.92,1,lum))*(1-smoothstep(.70,.75,y))
 return Color(result.r+shift.x*mask,result.g+shift.y*mask,result.b+shift.z*mask,1)
func _draw():
 if not available: return
 for i in range(2):
  if taps[i]>0:
   draw_set_transform(centers[i]+Vector2(0,6),0,Vector2(1,.35))
   draw_circle(Vector2.ZERO,9,Color(1,.55,.68,.5*taps[i]),true,-1,true)
   draw_set_transform(Vector2.ZERO)
