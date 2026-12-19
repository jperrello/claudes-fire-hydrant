// Material library (C20) glowing tank fluid: transparent + emissive murky liquid with suspended flocs, cloud and
// bubbles drifting upward (two samples at different scales / speeds read as depth). Variant `fluid_glow`.
// Textures (texgen.surf_fluid): albedo = murk colour (neutral); ORM R = flocs, G = cloud, B = bubbles.
// Colour = vertex colour (sRGB) x tint; emission follows the cloud; alpha = fluid_alpha, denser in the murk.
//   (no define)  mesh UV in metres (Blender box UVs)     TRIPLANAR  object-space triplanar (no UVs; runtime)
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D detail_albedo : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D detail_normal : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D macro_tex : hint_default_white, filter_linear_mipmap, repeat_enable;

uniform float tile_m = 1.2;
uniform vec3 tint : source_color = vec3(1.0);
uniform float fluid_alpha = 0.55;          // opacity of the clear liquid between flocs
uniform float emission = 1.6;              // glow strength (colour = vertex colour x tint)
uniform float flow = 0.04;                 // upward drift, metres / second
uniform float albedo_mul = 1.0;
uniform float normal_strength = 1.0;
uniform float rough_mul = 1.0;
uniform float macro_strength = 1.0;
uniform float dirt = 0.0;
uniform float wear = 0.0;
// M-HP (lane wear): volume instead of a flat cloud
uniform float depth_m = 0.3;               // parallax depth of the two inner layers (metres behind the surface)
uniform float core_dark = 0.65;            // centre (view straight through) darker + clearer (specimen reads), rims denser + brighter

instance uniform vec4 inst_tint : source_color = vec4(1.0);
instance uniform float inst_glow = 1.0;

varying vec3 opos;
varying vec3 onrm;
varying vec3 ovdir;   // object-space direction from the surface to the camera

void vertex() {
	opos = VERTEX;
	onrm = NORMAL;
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	ovdir = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD - wp, 0.0)).xyz;
}

// inner layer `d` metres behind the surface along the view ray: side projection blended by the view axis
vec3 f_inner(vec3 vd, float d, float sc, float off, float rise) {
	vec3 q = (opos - vd * d) / tile_m * sc;
	float wz = abs(vd.z) / (abs(vd.x) + abs(vd.z) + 1e-4);
	vec2 up = vec2(off, off - rise);
	return texture(orm_tex, vec2(q.x, -q.y) + up).rgb * wz + texture(orm_tex, vec2(q.z, -q.y) + up).rgb * (1.0 - wz);
}

vec3 f_srgb_to_linear(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}


void fragment() {
	float t = TIME * flow / tile_m;
#ifdef TRIPLANAR
	vec3 bw = pow(abs(onrm), vec3(4.0));
	bw /= (bw.x + bw.y + bw.z);
	vec3 p = opos / tile_m;
	vec2 uvx = vec2(p.z, -p.y), uvy = p.xz, uvz = vec2(p.x, -p.y);
	vec2 up = vec2(0.0, t);
	vec3 o1 = texture(orm_tex, uvx + up).rgb * bw.x + texture(orm_tex, uvy + up * 0.3).rgb * bw.y + texture(orm_tex, uvz + up).rgb * bw.z;
	vec3 o2 = texture(orm_tex, uvx * 1.7 + up * 1.8 + 0.37).rgb * bw.x + texture(orm_tex, uvy * 1.7 + 0.37).rgb * bw.y + texture(orm_tex, uvz * 1.7 + up * 1.8 + 0.37).rgb * bw.z;
	vec3 murk = texture(albedo_tex, uvx + up).rgb * bw.x + texture(albedo_tex, uvy).rgb * bw.y + texture(albedo_tex, uvz + up).rgb * bw.z;
#else
	vec2 uv = UV / tile_m;
	vec2 up = vec2(0.0, -t);   // mesh UV: V up is -UV.y
	vec3 o1 = texture(orm_tex, uv + up).rgb;
	vec3 o2 = texture(orm_tex, uv * 1.7 + up * 1.8 + 0.37).rgb;
	vec3 murk = texture(albedo_tex, uv + up).rgb;
	vec3 tn = texture(normal_tex, uv + up).rgb * 2.0 - 1.0;
	tn.xy *= normal_strength;
	NORMAL_MAP = tn * 0.5 + 0.5;
#endif
	vec3 vd = normalize(ovdir);
	vec3 i1 = f_inner(vd, depth_m * 0.45, 1.3, 0.21, t * 0.7);
	vec3 i2 = f_inner(vd, depth_m, 0.8, 0.61, t * 0.45);
	float ndv = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	float core = ndv * ndv;                                   // view straight through the tank = longest path
	float flocs = max(o1.r, o2.r * 0.8);
	float deep = max(i1.r * 0.8, i2.r * 0.6);                 // flocs further in: dimmer, behind the surface ones
	float cloud = smoothstep(0.25, 0.85, mix(mix(o1.g, o2.g, 0.4), mix(i1.g, i2.g, 0.5), 0.55));
	float bubbles = max(o1.b, o2.b);
	vec3 col = f_srgb_to_linear(COLOR.rgb) * tint * inst_tint.rgb;
	float thick = mix(1.0, 1.0 - core_dark, core);            // absorption: the thick centre is darker
	ALBEDO = col * murk * albedo_mul * mix(0.3, 0.8, cloud) * thick + vec3(bubbles * 0.25);
	float rimg = (1.0 - ndv) * (1.0 - ndv);
	EMISSION = col * emission * inst_glow * (0.08 + 0.9 * cloud * cloud + 0.7 * flocs + 0.45 * deep) * thick
		* (1.0 - 0.5 * bubbles) * (1.0 + 0.8 * rimg * core_dark);
	ALPHA = clamp(mix(fluid_alpha * 0.75, 0.97, max(max(flocs * 0.8, deep * 0.5), cloud * cloud * 0.6))
		+ rimg * 0.35 - core * core_dark * 0.2 + bubbles * 0.2, 0.0, 1.0);
	ROUGHNESS = clamp(mix(0.05, 0.4, flocs) * rough_mul, 0.03, 1.0);
	METALLIC = 0.0;
	SPECULAR = 0.6;
}
