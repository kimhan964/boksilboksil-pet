extends SceneTree
# Reproducible, hand-measured masks in original 1024px idle coordinates.
# Never writes idle/left/right or source. Restore occlusions from the same cel.
const C=preload("res://scripts/catalog.gd")
const PAWS=[
 [Vector4(378,754,51,39),Vector4(646,754,51,39)],
 [Vector4(368,755,58,41),Vector4(654,755,58,41)],
 [Vector4(422,748,55,44),Vector4(672,751,52,43)],
 [Vector4(372,758,55,46),Vector4(650,758,55,46)],
 [Vector4(378,751,57,44),Vector4(646,751,57,44)],
 [Vector4(406,760,52,43),Vector4(628,760,52,43)],
 [Vector4(380,761,56,42),Vector4(640,761,56,42)],
 [Vector4(358,758,59,46),Vector4(669,758,59,46)],
 [Vector4(367,763,56,41),Vector4(656,763,56,41)],
 [Vector4(383,750,56,40),Vector4(639,750,56,40)],
 [Vector4(375,759,54,42),Vector4(647,759,54,42)],
 [Vector4(368,755,58,46),Vector4(658,755,58,46)],
 [Vector4(394,750,56,49),Vector4(655,750,56,49)],
 [Vector4(389,763,53,40),Vector4(640,763,53,40)],
 [Vector4(365,766,59,42),Vector4(658,766,59,42)],
 [Vector4(370,768,56,43),Vector4(658,768,56,43)]]
func ink(c: Color) -> bool: return c.r<.43 and c.g<.31 and c.b<.30 and c.a>.5
func radial(p: Vector4,im: Image,body_stroke: float) -> PackedFloat32Array:
 # Hand-traced oval bounds deliberately exclude any connected keyboard ink.
 var radii=PackedFloat32Array()
 for i in range(360):
  var a=TAU*i/360
  var nominal=1/sqrt(pow(cos(a)/p.z,2)+pow(sin(a)/p.w,2))
  var runs=[]
  var begin=-1
  for d in range(int(nominal*.72),int(nominal*1.22)+1):
   var q=Vector2(p.x,p.y)+Vector2(cos(a),sin(a))*d
   if ink(im.get_pixelv(Vector2i(q))):
    if begin<0: begin=d
   elif begin>=0:
    runs.append(Vector2(begin,d))
    begin=-1
  var edge=nominal
  var stroke=body_stroke
  var score=INF
  for run in runs:
   var cost=absf(run.y-nominal)
   if cost<score and run.y-run.x>=3:
    score=cost
    edge=run.y
    stroke=run.y-run.x
  radii.append(edge-maxf(0,stroke-body_stroke*1.10/1.4))
 var copy=radii.duplicate()
 for i in range(360):
  radii[i]=(copy[posmod(i-1,360)]+copy[i]*2+copy[(i+1)%360])/4
 return radii
func face_regions(im: Image) -> Array:
 var result=[]
 for side in range(2):
  var region=Rect2i(280 if side==0 else 525,430,225 if side==0 else 215,245)
  var visited={}
  var best=Rect2i()
  var best_count=0
  for y in range(region.position.y,region.end.y):
   for x in range(region.position.x,region.end.x):
    var key=y*1024+x
    var c=im.get_pixel(x,y)
    if visited.has(key) or c.r>.38 or c.g>.27 or c.b>.25: continue
    var stack=[Vector2i(x,y)]
    visited[key]=true
    var bounds=Rect2i(x,y,1,1)
    var count=0
    while not stack.is_empty():
     var q=stack.pop_back()
     count+=1
     bounds=bounds.expand(q)
     for step in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
      var p=q+step
      var k=p.y*1024+p.x
      if not region.has_point(p) or visited.has(k): continue
      visited[k]=true
      var color=im.get_pixelv(p)
      if color.r<.38 and color.g<.27 and color.b<.25: stack.append(p)
    if count>best_count and bounds.size.x<95 and bounds.size.y<95:
     best=bounds
     best_count=count
  assert(best_count>30,"Eye component must be measured")
  var cheek=Rect2i()
  var eye=best.get_center()
  var search=Rect2i(eye.x-110 if side==0 else eye.x-25,eye.y+5,135,110)
  for y in range(search.position.y,search.end.y):
   for x in range(search.position.x,search.end.x):
    var c=im.get_pixel(x,y)
    if c.r>.65 and c.g>.30 and c.r>c.g+.12 and c.b>c.g-.025 and c.a>.9:
     cheek=Rect2i(x,y,1,1) if not cheek.has_area() else cheek.expand(Vector2i(x,y))
  assert(cheek.has_area(),"Blush region must be measured")
  result.append({"eye":[best.position.x,best.position.y,best.size.x,best.size.y],"cheek":[cheek.position.x,cheek.position.y,cheek.size.x,cheek.size.y]})
 return result
func _initialize():
 var review=Image.create(1536,1536,false,Image.FORMAT_RGBA8)
 review.fill(Color("fff7ec"))
 for species in range(16):
  var original=Image.new()
  assert(original.load_png_from_buffer(FileAccess.get_file_as_bytes(C.folder(species)+"/idle.png"))==OK)
  original.convert(Image.FORMAT_RGBA8)
  assert(original.get_size()==Vector2i(1024,1024))
  var widths=[]
  for yy in range(400,650,10):
   var start=-1
   for xx in range(80,410):
    if ink(original.get_pixel(xx,yy)):
     if start<0: start=xx
    elif start>=0:
     if xx-start>=4 and xx-start<24: widths.append(float(xx-start))
     break
  widths.sort()
  var body_stroke=widths[widths.size()/2] if not widths.is_empty() else 9.0
  var restored=original.duplicate()
  var dir=C.folder(species)+"/rig"
  DirAccess.make_dir_recursive_absolute(dir)
  var body_rows=[]
  for y in range(630,830):
   var rs=[]
   var gs=[]
   var bs=[]
   for x in range(480,544):
    var c=original.get_pixel(x,y)
    rs.append(c.r); gs.append(c.g); bs.append(c.b)
   rs.sort(); gs.sort(); bs.sort()
   body_rows.append(Color(rs[32],gs[32],bs[32],1))
  var board_y=762
  for yy in range(750,791):
   var left_ink=0
   var right_ink=0
   for xx in range(224,264):
    if ink(original.get_pixel(xx,yy)): left_ink+=1
    if ink(original.get_pixel(xx+536,yy)): right_ink+=1
   if left_ink>=20 and right_ink>=20:
    board_y=yy
    break
  var smooth_rows=body_rows.duplicate()
  for row in range(200):
   var rs=[]; var gs=[]; var bs=[]
   for j in range(-12,13):
    var c=body_rows[clampi(row+j,0,199)]
    rs.append(c.r); gs.append(c.g); bs.append(c.b)
   rs.sort(); gs.sort(); bs.sort()
   smooth_rows[row]=Color(rs[12],gs[12],bs[12],1)
  for row in range(1,200):
   if ink(smooth_rows[row]): smooth_rows[row]=smooth_rows[row-1]
  body_rows=smooth_rows
  var centers=[]
  var colors=[]
  for hand in range(2):
   var p=PAWS[species][hand]
   var center=Vector2(p.x,p.y)
   var radii=radial(p,original,body_stroke)
   var join_y=int(p.y-p.w-10)
   var join_x=p.x+(-p.z if hand==0 else p.z)
   var found_join=false
   for xx in range(int(p.x-p.z*2),int(p.x+p.z*2)):
    if hand==0 and xx>p.x-p.z*.5 or hand==1 and xx<p.x+p.z*.5: continue
    if ink(original.get_pixel(xx,join_y)):
     if hand==0 or not found_join: join_x=xx
     found_join=true
   var paw=Image.create(160,160,false,Image.FORMAT_RGBA8)
   var fur=original.get_pixelv(Vector2i(center))
   colors.append(fur.to_html())
   centers.append([p.x/1024,p.y/1024])
   for y in range(-80,80):
    for x in range(-80,80):
     var offset=Vector2(x,y)
     var a=posmod(roundi(offset.angle()*360/TAU),360)
     var radius=radii[a]
     var distance=offset.length()
     var coverage=clampf(radius+.5-distance,0,1)
     var pixel=original.get_pixelv(Vector2i(center)+Vector2i(x,y))
     pixel.a*=coverage
     paw.set_pixel(x+80,y+80,pixel)
     # Remove complete old outline and its AA fringe, including wrist remnants.
     if distance<radius+14:
      var target=Vector2i(center)+Vector2i(x,y)
      var source_x=480+posmod(target.x-280,62)
      var restored_color=body_rows[target.y-630] if target.y<board_y else original.get_pixel(source_x,target.y)
      if species!=15 and found_join and target.y>=join_y and target.y<board_y:
       var u=clampf((target.y-join_y)/float(board_y-join_y),0,1)
       var end_x=p.x+(-p.z*.85 if hand==0 else p.z*.85)
       var boundary=lerpf(join_x,end_x,1-sqrt(maxf(0,1-u*u)))
       var slope=(end_x-join_x)*PI/2*cos(u*PI/2)/float(board_y-join_y)
       var inward=(target.x-boundary)*(1 if hand==0 else -1)/sqrt(1+slope*slope)
       if inward<9: restored_color=Color("493027")
       restored_color.a=clampf(inward+.5,0,1)
      restored.set_pixelv(target,restored_color)
   # Continue the whole lower body corner, not just the circular paw hole.
   if species!=15 and found_join:
    for yy in range(join_y,board_y):
     var u=clampf((yy-join_y)/float(board_y-join_y),0,1)
     var end_x=p.x+(-p.z*.85 if hand==0 else p.z*.85)
     var boundary=lerpf(join_x,end_x,1-sqrt(maxf(0,1-u*u)))
     var lo=int(minf(join_x,end_x)-12) if hand==0 else int(p.x-p.z-12)
     var hi=int(p.x+p.z+12) if hand==0 else int(maxf(join_x,end_x)+12)
     for xx in range(lo,hi):
      var inward=(xx-boundary)*(1 if hand==0 else -1)
      if inward>=0:
       var c=body_rows[yy-630]
       if inward<8: c=Color("493027")
       c.a=clampf(inward+.5,0,1)
       restored.set_pixel(xx,yy,c)
   assert(paw.save_png(dir+("/paw_l.png" if hand==0 else "/paw_r.png"))==OK)
  if species in [9,13]:
   # The original chin line must not remain as a second keyboard rim.
   for yy in range(board_y-17,board_y):
    for xx in range(int(PAWS[species][0].x),int(PAWS[species][1].x)):
     restored.set_pixel(xx,yy,body_rows[board_y-650])
  # Restore the central upper key row as a continuous same-source pattern.
  var left=int(PAWS[species][0].x-PAWS[species][0].z-10)
  var right=int(PAWS[species][1].x+PAWS[species][1].z+10)
  for yy in range(board_y,824):
   for xx in range(left,right):
    var source_x=480+posmod(xx-280,62)
    restored.set_pixel(xx,yy,original.get_pixel(source_x,yy))
  if species==15:
   # Remove the two redundant side-wing bulges; reconnect the head/body contour.
   for y in range(540,761):
    var u=clampf((y-540)/220.0,0,1)
    var edge=224+92*u*u
    for x in range(170,340):
     for side in [0,1]:
      var xx=x if side==0 else 1023-x
      var old=restored.get_pixel(xx,y)
      if old.a<.01: continue
      var alpha=clampf(x-edge+.5,0,1)
      var fill=original.get_pixel(int(edge+16) if side==0 else 1023-int(edge+16),y)
      if x<edge+10: fill=Color("493027")
      fill.a=alpha
      if x<edge+12: restored.set_pixel(xx,y,fill)
  assert(restored.save_png(dir+"/base.png")==OK)
  var data={"centers":centers,"radii":[[PAWS[species][0].z,PAWS[species][0].w],[PAWS[species][1].z,PAWS[species][1].w]],"colors":colors,"face":face_regions(original),"keyboard_y":board_y/1024.0,"source_sha256":FileAccess.get_sha256(C.folder(species)+"/idle.png")}
  var file=FileAccess.open(dir+"/rig.json",FileAccess.WRITE)
  file.store_string(JSON.stringify(data," "))
  # Base-only proof makes hidden hand remnants visible.
  var thumb=restored.duplicate()
  thumb.resize(384,384,Image.INTERPOLATE_LANCZOS)
  review.blend_rect(thumb,Rect2i(0,0,384,384),Vector2i(species%4*384,species/4*384))
 assert(review.save_png("res://builds/rig-base-review.png")==OK)
 print("BUILD_PAW_RIG_PASS: 16 idle sources preserved; 16 bases + 32 paws + metadata")
 quit()
