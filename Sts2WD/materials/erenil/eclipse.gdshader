shader_type canvas_item;
render_mode unshaded;

uniform vec2 orb_center = vec2(1632.0, 303.0);
uniform float threshold : hint_range(0.0, 1.0) = 0.0;

float merge_surface(float a, float b, float width) {
	float overlap = max(width - abs(a - b), 0.0);
	return min(a, b) - 0.25 * overlap * overlap / width;
}

// The neck meets the upper liquid surface tangentially. A round, heavier
// bulb remains on the free end as the surface draws across the illustration.
float hanging_drop(vec2 point, float x, float extent, float width) {
	vec2 q = point - vec2(x, -sqrt(1.0 - x * x));
	float stem = length(q - vec2(0.0, clamp(q.y, 0.0, extent))) - width * 0.42;
	float tip = length(q - vec2(0.0, extent)) - width;
	return merge_surface(stem, tip, 0.85 * width);
}

void fragment() {
	vec2 view = vec2(SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x, 1.0);
	// Same registered cover as selection_frame.gd, measured in screen heights.
	float k = max(view.x / 1920.0, 1.0 / 1080.0);
	vec2 origin = (view - vec2(1920.0, 1080.0) * k) * 0.5;
	origin.x = min(origin.x, view.x - 1816.0 * k);
	origin.y = max(origin.y, -72.0 * k);
	vec2 focus = origin + orb_center * k - 0.5 * view;
	vec2 p = (UV - 0.5) * view - focus;
	float reach = length(0.5 * view + abs(focus));
	float opening = mix(reach + 0.13, -0.065, threshold);
	float unit = max(0.065, opening);
	vec2 q = p / unit;
	float swell = 0.045 * cos(5.0 * q.y - 8.0 * threshold) * sin(3.0 * q.x);
	float edge = opening / unit - length(q) - swell;
	edge = merge_surface(edge, hanging_drop(q, -0.90, 0.62, 0.034), 0.12);
	edge = merge_surface(edge, hanging_drop(q, -0.789, 0.36, 0.023), 0.058);
	edge = merge_surface(edge, hanging_drop(q, 0.864, 0.54, 0.041), 0.10);
	edge = merge_surface(edge, hanging_drop(q, -0.56, 0.16, 0.041), 0.078);
	edge = merge_surface(edge, hanging_drop(q, -0.22, 0.08, 0.027), 0.052);
	edge = merge_surface(edge, hanging_drop(q, 0.27, 0.27, 0.056), 0.084);
	edge = merge_surface(edge, hanging_drop(q, 0.64, 0.12, 0.032), 0.082);
	edge *= unit;

	float aa = max(fwidth(edge), SCREEN_PIXEL_SIZE.y);
	float coverage = 1.0 - smoothstep(-aa, aa, edge);
	float wet = smoothstep(-0.065, -0.004, edge) * smoothstep(0.0, 0.12, opening);
	float rim = 1.0 - smoothstep(0.0, max(0.0045, aa), abs(edge + 0.005));
	float reflection = clamp(dot(normalize(vec2(dFdx(edge), dFdy(edge)) + 0.000001),
			vec2(0.6, 0.8)), 0.0, 1.0);
	vec3 blood = vec3(0.53, 0.011, 0.069) * wet * wet * wet;
	vec3 gloss = vec3(0.48, 0.44, 0.49) * rim * pow(reflection, 6.0) * wet;
	COLOR = vec4(blood + gloss, coverage * smoothstep(0.0, 0.045, threshold));
}
