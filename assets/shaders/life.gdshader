shader_type canvas_item;
// Final solitario: los colores se van apagando con los años, con viñeta y algo de grano
// Lonely ending: colours fade as the years go by, with a vignette and a bit of grain
uniform float sat : hint_range(0.0, 1.0) = 0.8;
uniform float fade : hint_range(0.0, 1.0) = 0.0;

float rnd(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float g = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	vec3 col = mix(vec3(g) * vec3(0.94, 0.97, 1.06), c.rgb, sat);
	float d = distance(UV, vec2(0.5));
	col *= 1.0 - smoothstep(0.32, 0.8, d) * 0.62;
	col += (rnd(floor(UV * vec2(640.0, 360.0)) + floor(TIME * 12.0)) - 0.5) * 0.025;
	COLOR = vec4(col * (1.0 - fade), 1.0);
}
