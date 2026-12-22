shader_type canvas_item;
render_mode unshaded;

varying float age;
varying vec4 tint;

void vertex() {
	// The energy counter restarts one particle on gain. Its lifetime is
	// independent of the scene clock, including two gains in quick succession.
	age = INSTANCE_CUSTOM.y;
	tint = COLOR;
}

float merge(float a, float b) {
	float neck = max(5.0 - abs(a - b), 0.0);
	return min(a, b) - neck * neck * 0.05;
}

void fragment() {
	vec2 p = (UV - 0.5) * 256.0;
	float radius = length(p);
	float angle = atan(p.y, p.x + 0.001);
	float surge = smoothstep(0.0, 0.45, age) * (1.0 - smoothstep(0.45, 1.0, age));
	float wave = sin(angle * 5.0 + age * 9.0) + 0.7 * sin(angle * 8.0 - age * 6.0);
	float rim = 56.0 + (18.0 + wave * 1.8) * surge;
	float surface = abs(radius - rim) - 2.0 - 3.5 * surge;

	// A large and a small drop approach along each curved path.
	for (int i = 0; i < 7; i++) {
		float index = float(i);
		float offset = fract(index * 0.618);
		float t = smoothstep(0.18 * offset, 0.67 + 0.18 * offset, age);
		float a = 0.47 + index * (TAU / 7.0) + (0.22 + 0.28 * offset) * (1.0 - t);
		vec2 direction = vec2(cos(a), sin(a));
		float reach = mix(97.0 + offset * 15.0, 44.0, t);
		vec2 q = p - direction * reach;
		float along = dot(q, direction);
		q -= direction * along * (0.12 + 0.32 * sin(t * PI));
		float size = (4.5 + offset * 4.0) * smoothstep(0.0, 0.15, age);
		surface = merge(surface, length(q) - size);
		q -= direction * (10.0 - 4.0 * t) + vec2(-direction.y, direction.x) * 3.0;
		surface = merge(surface, length(q) - size * 0.37);
	}

	vec2 grad = vec2(dFdx(surface), dFdy(surface));
	float aa = max(length(grad), 0.65);
	float reflectance = dot(grad / aa, vec2(-0.57, -0.82));
	vec3 ink = vec3(0.19, 0.004, 0.043);
	vec3 red = mix(vec3(0.57, 0.0, 0.10), vec3(0.99, 0.065, 0.16), smoothstep(-0.5, 0.6, reflectance));
	float glint = smoothstep(0.58, 0.95, reflectance) * (1.0 - smoothstep(0.0, 1.8, abs(surface + 2.1)));
	vec3 color = mix(ink, red, 1.0 - smoothstep(-1.8, -0.3, surface));
	color = mix(color, vec3(1.0, 0.84, 0.81), glint);
	float opacity = (1.0 - smoothstep(-aa, aa, surface)) * smoothstep(0.0, 0.085, age);
	COLOR = vec4(color, opacity * (1.0 - smoothstep(0.78, 0.99, age))) * tint;
}
