shader_type canvas_item;
uniform bool idle19_active=false;
uniform bool idle19_transition=false;
uniform sampler2D idle19_field : filter_linear, repeat_disable;
uniform vec3 idle19_coefficients;
uniform sampler2D body_texture : filter_linear;
uniform vec2 body_size=vec2(256.0);
uniform vec2 fit_origin;
uniform vec2 fit_scale=vec2(1.0);
uniform vec2 garment_size;
uniform float head_boundary=0.0;
uniform bool lying=false;
uniform bool fennec_ribbon=false;
varying vec4 idle19_vertex_tint;
void vertex(){idle19_vertex_tint=COLOR;}
void fragment(){
	vec2 body_pixel=fit_origin+UV*garment_size*fit_scale;
	vec2 original_pixel=body_pixel;
	if(idle19_active){
		vec3 f=texture(idle19_field,body_pixel/256.0).rgb;
		vec2 shift=f.r*idle19_coefficients.xy;
		if(idle19_transition){shift+=f.gb*idle19_coefficients.z;shift*=min(1.0,2.0/max(length(shift),0.00001));}
		original_pixel-=shift;
	}
	vec2 cloth_uv=(original_pixel-fit_origin)/(garment_size*fit_scale);
	vec4 cloth_sample=texture(TEXTURE,cloth_uv);
	vec4 cloth=idle19_active ? cloth_sample*cloth_sample*idle19_vertex_tint : cloth_sample*COLOR;
	cloth.a*=step(0.0,cloth_uv.x)*step(0.0,cloth_uv.y)*step(cloth_uv.x,1.0)*step(cloth_uv.y,1.0);
	vec2 body_uv=(idle19_transition?original_pixel:body_pixel)/body_size;
	float inside=step(0.0,body_uv.x)*step(0.0,body_uv.y)*step(body_uv.x,1.0)*step(body_uv.y,1.0);
	float body_alpha=texture(body_texture,clamp(body_uv,vec2(0.0),vec2(1.0))).a*inside;
	float face_mask=lying?1.0-smoothstep(head_boundary-3.0,head_boundary+3.0,original_pixel.x):smoothstep(head_boundary-2.0,head_boundary+2.0,original_pixel.y);
	cloth.a*=body_alpha*face_mask;
	vec3 fur=texture(body_texture,clamp(body_uv,vec2(0.0),vec2(1.0))).rgb;
	if(fennec_ribbon && fur.r>fur.g*1.2 && fur.b>fur.g*1.05 && fur.r>.51){cloth.a=0.0;}
	COLOR=cloth;
}
