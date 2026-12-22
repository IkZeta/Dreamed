shader_type canvas_item;
// La gente del final solitario: siluetas sin cara de dos tonos / The lonely ending's people: faceless two-tone silhouettes
uniform vec4 dark : source_color = vec4(0.16, 0.17, 0.22, 1.0);
uniform vec4 lite : source_color = vec4(0.34, 0.36, 0.44, 1.0);

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float l = dot(c.rgb, vec3(0.3, 0.6, 0.1));
	COLOR = vec4(mix(dark.rgb, lite.rgb, smoothstep(0.1, 0.62, l)), c.a * COLOR.a);
}
