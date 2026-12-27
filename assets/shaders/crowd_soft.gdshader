shader_type canvas_item;
// La gente de los finales de los amigos: con cara y color, pero un paso por detrás de los protagonistas
// The people in the friends' endings: with faces and colour, but one step behind the leads
uniform vec4 lite : source_color = vec4(0.9, 0.89, 0.93, 1.0);
uniform float fade = 0.1;

void fragment() {
	vec4 c = COLOR;
	float l = dot(c.rgb, vec3(0.3, 0.6, 0.1));
	COLOR = vec4(mix(c.rgb, vec3(l), fade) * lite.rgb, c.a);
}
