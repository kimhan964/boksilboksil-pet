shader_type canvas_item;
uniform vec3 shift=vec3(0.0);
// Midtone lift, saturation, cream highlight adjustment, warmth. Fox is identity.
uniform vec4 balance=vec4(0.0,1.0,0.0,0.0);
uniform vec2 body_motion=vec2(0.0);
uniform vec4 eye_centers=vec4(.396,.527,.633,.527);
uniform vec2 eye_expression=vec2(0.0);
// Kept for existing pose callers; pose artwork has no local UV deformation.
uniform int action_type=-1;
uniform float action_phase=0.0;
// Only the widget opts in; other tone materials keep their original geometry.
uniform bool planted_motion=false;
uniform float keyboard_top=.73;
uniform vec4 pose_motion=vec4(1.0,1.0,0.0,0.0);
varying vec2 sprite_uv;
varying vec4 canvas_tint;
void vertex() {
 canvas_tint=COLOR;
 sprite_uv=UV;
 if (planted_motion) {
  sprite_uv=UV*1.16-.08;
  VERTEX+=(UV*2.0-1.0)*.08/TEXTURE_PIXEL_SIZE;
 }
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
 vec2 uv=sprite_uv;
 float body=1.0-smoothstep(.56,.73,uv.y);
 vec2 posed_uv=uv;
 if (planted_motion) {
  // Taper to identity ABOVE the measured key rim, keeping resting paws attached.
  float weight=1.0-smoothstep(keyboard_top-.14,keyboard_top,uv.y);
  vec2 d=uv-vec2(.5,1.0)+vec2(0.0,pose_motion.z);
  float c=cos(pose_motion.w), s=sin(pose_motion.w);
  vec2 moved=vec2(c*d.x+s*d.y,-s*d.x+c*d.y)/pose_motion.xy+vec2(.5,1.0);
  posed_uv=mix(uv,moved,weight);
 }
 posed_uv-=body_motion*body;
 // Original eyes are never procedurally reshaped. Anchors remain for compatibility.
 vec4 c=texture(TEXTURE,posed_uv);
 if (any(lessThan(posed_uv,vec2(0.0))) || any(greaterThan(posed_uv,vec2(1.0)))) { c=vec4(0.0); }
 float l=dot(c.rgb,vec3(.299,.587,.114));
 float character=1.0-smoothstep(.70,.76,uv.y);
 float pigment=smoothstep(.22,.43,l);
 float middle=1.0-smoothstep(.78,.94,l);
 vec3 graded=mix(vec3(l),c.rgb,balance.y);
 graded+=vec3(balance.x*4.0*l*(1.0-l)*middle);
 graded+=vec3(balance.z*smoothstep(.82,.95,l));
 graded+=balance.w*vec3(1.0,.2,-.65);
 c.rgb=mix(c.rgb,graded,character*pigment);
 // Keep eyes, outlines and keyboard intact, preserve all original alpha and shading.
 float mask=smoothstep(.20,.42,l)*(1.0-smoothstep(.92,1.0,l));
 mask*=1.0-smoothstep(.70,.75,uv.y);
 c.rgb=clamp(c.rgb+shift*mask,vec3(0.0),vec3(1.0));
 COLOR=c*canvas_tint;
}
