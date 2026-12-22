shader_type canvas_item;
// Filtro para daltonismo: calcula qué se pierde con cada tipo y lo pasa a colores que sí se ven
// Colour-blindness filter: works out what each type loses and shifts it into colours that can be seen
uniform sampler2D screen_tex : hint_screen_texture, filter_nearest;
uniform int kind = 1;        // 1 protanopia, 2 deuteranopia, 3 tritanopia

void fragment() {
	vec3 c = texture(screen_tex, SCREEN_UV).rgb;
	// RGB -> LMS
	float l = dot(c, vec3(17.8824, 43.5161, 4.11935));
	float m = dot(c, vec3(3.45565, 27.1554, 3.86714));
	float s = dot(c, vec3(0.0299566, 0.184309, 1.46709));
	if (kind == 1) {
		l = 2.02344 * m - 2.52581 * s;
	} else if (kind == 2) {
		m = 0.494207 * l + 1.24827 * s;
	} else {
		s = -0.395913 * l + 0.801109 * m;
	}
	// LMS -> RGB: así lo ve esa persona / how that person sees it
	vec3 seen = vec3(
		0.0809444479 * l - 0.130504409 * m + 0.116721066 * s,
		-0.0102485335 * l + 0.0540193266 * m - 0.113614708 * s,
		-0.000365296938 * l - 0.00412161469 * m + 0.693511405 * s);
	vec3 lost = c - seen;
	vec3 shift = vec3(0.0, lost.g + 0.7 * lost.r, lost.b + 0.7 * lost.r);
	if (kind == 3) {
		shift = vec3(lost.r + 0.7 * lost.b, lost.g + 0.7 * lost.b, 0.0);
	}
	COLOR = vec4(clamp(c + shift, 0.0, 1.0), 1.0);
}
