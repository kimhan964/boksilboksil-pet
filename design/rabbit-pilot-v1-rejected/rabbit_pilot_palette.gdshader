shader_type canvas_item;
// A shared authoring palette for both ages. Preserve alpha, ink and eyes.
void fragment() {
	vec4 c=texture(TEXTURE,UV);
	float warm=smoothstep(.10,.16,c.r-c.g)*smoothstep(.70,.90,c.r)*smoothstep(.40,.65,c.g);
	float light=clamp((c.g-.50)/.35,0.0,1.0);
	vec3 peach=mix(vec3(.94,.68,.54),vec3(1.0,.81,.70),light);
	c.rgb=mix(c.rgb,peach,warm);
	float green=smoothstep(1.16,1.30,c.g/max(.01,c.b))*(1.0-smoothstep(.78,.9,c.r))*smoothstep(.42,.58,c.g);
	vec3 sage=mix(vec3(.45,.53,.25),vec3(.70,.77,.45),clamp((c.g-.45)/.35,0.0,1.0));
	c.rgb=mix(c.rgb,sage,green);
	COLOR=c;
}
