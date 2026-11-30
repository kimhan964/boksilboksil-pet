shader_type canvas_item;
uniform vec3 shift=vec3(0.0);
// Midtone lift, saturation, cream highlight adjustment, warmth. Fox is identity.
uniform vec4 balance=vec4(0.0,1.0,0.0,0.0);
uniform vec2 body_motion=vec2(0.0);
uniform vec4 eye_centers=vec4(.396,.527,.633,.527);
uniform vec2 eye_expression=vec2(0.0);
uniform int action_type=-1;
uniform float action_phase=0.0;
uniform bool puppet=false;
uniform bool rig_palette=false;
uniform bool paw_palette=false;
uniform bool rig_head_soft=false;
uniform vec2 head_crown=vec2(.5,.30);
uniform float rig_pivot=.744;
uniform vec4 color_region=vec4(0.0,0.0,1.0,1.0);
uniform vec2 rig_combo=vec2(0.0);
uniform vec2 rig_body=vec2(0.0); // rotation radians, vertical compression
uniform vec2 rig_ears=vec2(0.0);
uniform bool ears_droop=false;
uniform vec4 ear_left=vec4(0.0);
uniform vec4 ear_base_l=vec4(0.0);
uniform vec4 ear_base_r=vec4(0.0);
uniform vec2 ear_tip_l=vec2(0.0);
uniform vec2 ear_tip_r=vec2(0.0);
uniform vec4 ear_right=vec4(0.0);
uniform vec4 tail_region=vec4(0.0);
uniform float tail_angle=0.0;
varying vec4 canvas_tint;
vec2 local_turn(vec2 uv,vec4 region,float angle) {
 if(region.z<.001) return uv;
 vec2 center=region.xy-vec2(0.0,region.w*.45);
 float weight=(1.0-smoothstep(.90,1.60,length((uv-center)/region.zw)))*(1.0-smoothstep(region.y-.005,region.y+.10,uv.y));
 vec2 head_center=vec2(head_crown.x,(head_crown.y+.73)*.5);
 vec2 head_radius=vec2(.30,(.73-head_crown.y)*.5);
 weight*=smoothstep(.85,1.02,length((uv-head_center)/head_radius));
 vec2 d=uv-region.xy;
 float a=-angle*weight;
 return region.xy+mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)))*d;
}

void vertex() {
 canvas_tint=COLOR;
}
// Hard support: below the attachment line and beyond either side is exactly identity.
vec2 ear_turn(vec2 uv,vec4 base,vec2 tip,float angle) {
 vec2 tangent=normalize(base.zw-base.xy);
 vec2 normal=vec2(-tangent.y,tangent.x);
 vec2 pivot=(base.xy+base.zw)*.5;
 if(dot(tip-pivot,normal)<0.0) normal=-normal;
 float height=dot(tip-pivot,normal);
 float along=dot(uv-base.xy,tangent);
 float width=distance(base.xy,base.zw);
 float h=dot(uv-pivot,normal);
 if(h<=0.0 || along<=0.0 || along>=width || height<.001) return uv;
 float side=smoothstep(0.0,.15,along/width)*(1.0-smoothstep(.85,1.0,along/width));
 float weight=smoothstep(0.0,.70,h/height)*side*(1.0-smoothstep(1.10,1.30,h/height));
 // Tip travel is independent of short/long ears; 3.5px at the normal typing peak.
 return uv-tangent*(angle*.13)*weight;
}
vec2 expressive_eye(vec2 uv, vec2 center, float amount) {
 vec2 d=uv-center;
 float horizontal=1.0-smoothstep(.040,.064,abs(d.x));
 float smile=amount*.012*(1.0-pow(clamp(d.x/.055,-1.0,1.0),2.0));
 float y=d.y+smile;
 float radius=.055*(1.0-amount*.78);
 float ay=abs(y);
 float mapped=ay;
 if (ay<radius) { mapped=ay*.055/radius; }
 else if (ay<.095) { mapped=.055+(ay-radius)*(.095-.055)/(.095-radius); }
 float shaped=sign(y)*mapped;
 float edge=1.0-smoothstep(.085,.10,abs(d.y));
 uv.y+=(shaped-d.y)*horizontal*edge;
 return uv;
}
void fragment() {
 float body=1.0-smoothstep(.56,.73,UV.y);
 vec2 posed_uv=UV-body_motion*body;
 if (action_type>=0) {
  vec2 left=vec2(.34,.69);
  vec2 right=vec2(.66,.69);
  vec2 radius=vec2(.14,.09);
  if (action_type==2) { left=vec2(.28,.38); right=vec2(.72,.38); radius=vec2(.17,.22); }
  float l=1.0-smoothstep(.25,1.0,length((posed_uv-left)/radius));
  float r=1.0-smoothstep(.25,1.0,length((posed_uv-right)/radius));
  float tap=sin(action_phase*10.0)*.016;
  posed_uv.y+=tap*(r-(action_type==1 ? 0.0 : l));
 }
 if(puppet) {
  float weight=1.0-smoothstep(rig_pivot-.074,rig_pivot,UV.y);
  vec2 d=posed_uv-vec2(.5,rig_pivot)+vec2(0.0,rig_combo.x*weight);
  float a=-rig_body.x*weight;
  d=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)))*d;
  d.x/=1.0+rig_combo.y*weight;
  d.y/=(1.0-rig_body.y*weight)*(1.0-rig_combo.y*weight);
  posed_uv=d+vec2(.5,rig_pivot);
  if(rig_head_soft) {
   // Earless/tufted heads keep their complete silhouette under the body affine transform.
  } else {
   posed_uv=ear_turn(posed_uv,ear_base_l,ear_tip_l,rig_ears.x);
   posed_uv=ear_turn(posed_uv,ear_base_r,ear_tip_r,rig_ears.y);
  }
  float tail_mask=1.0-smoothstep(tail_region.x-.05,tail_region.x,posed_uv.x);
  posed_uv=mix(posed_uv,local_turn(posed_uv,tail_region,tail_angle),tail_mask);
 }
 posed_uv=expressive_eye(posed_uv,eye_centers.xy,eye_expression.x);
 posed_uv=expressive_eye(posed_uv,eye_centers.zw,eye_expression.y);
 vec4 c=texture(TEXTURE,posed_uv);
 float l=dot(c.rgb,vec3(.299,.587,.114));
 vec2 color_uv=color_region.xy+UV*color_region.zw;
 float character=1.0-smoothstep(.70,.76,color_uv.y);
 if(rig_palette) character=posed_uv.y<rig_pivot ? 1.0 : 0.0;
 if(paw_palette) character=1.0;
 bool ink=c.r<.43 && c.g<.31 && c.b<.30;
 bool blush=c.r>c.g+.10 && c.b>c.g-.02 && c.b>.45;
 float protected_color=(ink || blush) ? 0.0 : 1.0;
 if(rig_palette || paw_palette) character*=protected_color;
 float pigment=smoothstep(.22,.43,l);
 float middle=1.0-smoothstep(.78,.94,l);
 vec3 graded=mix(vec3(l),c.rgb,balance.y);
 graded+=vec3(balance.x*4.0*l*(1.0-l)*middle);
 graded+=vec3(balance.z*smoothstep(.82,.95,l));
 graded+=balance.w*vec3(1.0,.2,-.65);
 c.rgb=mix(c.rgb,graded,character*pigment);
 // Keep eyes, outlines and keyboard intact, preserve all original alpha and shading.
 float mask=smoothstep(.20,.42,l)*(1.0-smoothstep(.92,1.0,l));
 mask*=(rig_palette || paw_palette) ? character : 1.0-smoothstep(.70,.75,color_uv.y);
 c.rgb=clamp(c.rgb+shift*mask,vec3(0.0),vec3(1.0));
 COLOR=c*canvas_tint;
}
