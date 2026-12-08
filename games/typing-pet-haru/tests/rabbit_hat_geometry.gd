extends RefCounted
const C=preload("res://scripts/catalog.gd")
const P=preload("res://scripts/pin.gd")
static var source_image: Image
static var curve=Vector3.ZERO # center x/y, radius, in native 200px coordinates
static func head_circle() -> Vector3:
 if curve.z>0: return curve
 var image=Image.new()
 image.load_png_from_buffer(FileAccess.get_file_as_bytes(C.folder(0)+"/idle.png"))
 source_image=image
 var cx=(C.EYES[0].x+C.EYES[0].z)*512
 var points=[]
 # Visible upper shoulder pixels, outside both ear roots; no whole-image bbox.
 for x in range(250,776,4):
  if x>320 and x<710: continue
  for y in range(330,600):
   if image.get_pixel(x,y).a>.8:
    points.append(Vector2(x,y))
    break
 # Circle with measured eye midpoint as symmetry axis:
 # (x-cx)^2+y^2 = 2*cy*y + (r^2-cy^2).
 var sy=0.0
 var syy=0.0
 var sz=0.0
 var syz=0.0
 for p in points:
  var z=(p.x-cx)*(p.x-cx)+p.y*p.y
  sy+=p.y;syy+=p.y*p.y;sz+=z;syz+=p.y*z
 var n=float(points.size())
 var cy=(n*syz-sy*sz)/(n*syy-sy*sy)/2
 var radius=sqrt(sz/n-2*cy*sy/n+cy*cy)
 curve=Vector3(cx*200/1024+10,cy*200/1024,radius*200/1024)
 return curve
static func surface(x: float) -> float:
 var c=head_circle()
 return c.y-sqrt(maxf(0,c.z*c.z-(x-c.x)*(x-c.x)))
static func tangent(x: float) -> float:
 var c=head_circle()
 return atan2(x-c.x,sqrt(maxf(.001,c.z*c.z-(x-c.x)*(x-c.x))))
static func brim(pin) -> Array:
 var image=pin.texture_for(pin.kind).get_image()
 var rect=pin.asset_rect()
 var points=[]
 # Bottom envelope across 90% of texture width; ignore the narrow outer fringe.
 # The sprout sits on its bulb, not on its raised leaves.
 for x in range(roundi(image.get_width()*.05),roundi(image.get_width()*.95)):
  for y in range(image.get_height()-1,-1,-1):
   if image.get_pixel(x,y).a>.8:
    if pin.kind=="sprout" and y<image.get_height()*.8: break
    points.append(rect.position+Vector2(x+.5,y+.5)/Vector2(image.get_size())*rect.size)
    break
 return points
static func fit(pin, fraction: float) -> Array:
 var c=head_circle()
 var x=c.x-2*c.z*fraction
 var angle=tangent(x)
 var points=brim(pin)
 var middle=Vector2.ZERO
 for p in points: middle+=p
 middle/=maxi(1,points.size())
 var scale_=1.05
 var normal=Vector2(-sin(angle),cos(angle))
 var position=Vector2(x,surface(x))+normal*(pin.asset_rect().size.y*scale_*.17)
 var t=Transform2D(angle,Vector2.ONE*scale_,0,Vector2.ZERO)
 t.origin=position-t*middle
 var best=t
 var cost=INF
 for degrees in range(-5,6):
  for depth_step in range(17,22):
   var rotation=angle+deg_to_rad(degrees)
   var candidate=Transform2D(rotation,Vector2.ONE*scale_,0,Vector2.ZERO)
   candidate.origin=Vector2(x,surface(x))+normal*(pin.asset_rect().size.y*scale_*depth_step/100.)-candidate*middle
   var check_=metrics(pin,candidate)
   if check_.support>=.9 and check_.inset>=.12 and check_.inset<=.18 and check_.angle_error<=6:
    var score=absf(degrees)*.1+absf(depth_step-17)*.01
    if score<cost: cost=score;best=candidate
 t=best
 return [(t.origin.x-10)/200,t.origin.y/200,rad_to_deg(t.get_rotation()),scale_]
static func metrics(pin,t: Transform2D) -> Dictionary:
 var c=head_circle()
 var points=brim(pin)
 var mean=Vector2.ZERO
 var supported=0
 var depths=[]
 for p in points:
  var q=t*p
  mean+=q
  var depth=c.z-q.distance_to(Vector2(c.x,c.y))
  depths.append(depth)
  var pixel=Vector2i((q-Vector2(10,0))*1024/200)
  if depth>=-.5 and Rect2i(0,0,1024,1024).has_point(pixel) and source_image.get_pixelv(pixel).a>.5: supported+=1
 mean/=maxi(1,points.size())
 var h=pin.asset_rect().size.y*t.get_scale().y
 var mean_depth=0.0
 for depth in depths: mean_depth+=depth
 mean_depth/=maxi(1,depths.size())
 return {"support":float(supported)/maxi(1,points.size()),"inset":mean_depth/h,"angle_error":absf(rad_to_deg(t.get_rotation()-tangent((Vector2(c.x,c.y)+(mean-Vector2(c.x,c.y)).normalized()*c.z).x))),"curve":c}
