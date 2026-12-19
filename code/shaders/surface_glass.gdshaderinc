// Material library (C20) dirty glass: transparent, with a tiling grime / smudge / rain-run mask so windows,
// tank glass and screens are never a flat clear plane. Variant `glass_dirty` (assetgen/matlib/registry.py).
// Textures (texgen.surf_glass): albedo = grime colour; ORM R = grime coverage (0 clean .. 1 opaque dirt),
// G = roughness, B = streaks. Clear glass colour = vertex colour (sRGB) x tint; alpha = glass_alpha where clean.
//   (no define)  mesh UV in metres (Blender box UVs)     TRIPLANAR  object-space triplanar (no UVs; runtime)
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D detail_albedo : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D detail_normal : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D macro_tex : hint_default_white, filter_linear_mipmap, repeat_enable;

uniform float tile_m = 2.0;
uniform vec3 tint : source_color = vec3(1.0);
uniform float glass_alpha = 0.22;          // opacity of clean glass
uniform float dirt = 0.0;                  // extra grime (0..1) on top of the mask
uniform float wear = 0.0;                  // unused (shared param set)
uniform float rough_mul = 1.0;
uniform float normal_strength = 1.0;
uniform float albedo_mul = 1.0;
uniform float macro_strength = 1.0;
uniform float macro_tile_m = 12.0;
// M-HP (lane wear): glass reads as glass, not a tinted film
uniform float fresnel_k = 1.0;             // grazing-angle reflection: opacity rises to show the specular (0 = old flat look)
uniform float reflect = 1.0;              // specular strength of clean glass (0 = plain 4 % F0, 1 = reads the studio / sky)
uniform float thickness = 0.12;            // pane thickness look: path length through the glass tints it edge_tint at grazing angles
uniform vec3 edge_tint : source_color = vec3(0.62, 0.78, 0.72);

instance uniform vec4 inst_tint : source_color = vec4(1.0);
instance uniform float inst_dirt = 0.0;

varying vec3 opos;
varying vec3 onrm;

void vertex() {
	opos = VERTEX;
	onrm = NORMAL;
}

vec3 g_srgb_to_linear(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}

void fragment() {
#ifdef TRIPLANAR
	vec3 bw = pow(abs(onrm), vec3(4.0));
	bw /= (bw.x + bw.y + bw.z);
	vec3 p = opos / tile_m;
	vec2 uvx = vec2(p.z, -p.y), uvy = p.xz, uvz = vec2(p.x, -p.y);
	vec3 galb = texture(albedo_tex, uvx).rgb * bw.x + texture(albedo_tex, uvy).rgb * bw.y + texture(albedo_tex, uvz).rgb * bw.z;
	vec3 orm = texture(orm_tex, uvx).rgb * bw.x + texture(orm_tex, uvy).rgb * bw.y + texture(orm_tex, uvz).rgb * bw.z;
	float m = texture(macro_tex, opos.xz / macro_tile_m + opos.y / macro_tile_m).r;
#else
	vec2 uv = vec2(UV.x, UV.y) / tile_m;
	vec3 galb = texture(albedo_tex, uv).rgb;
	vec3 orm = texture(orm_tex, uv).rgb;
	vec3 tn = texture(normal_tex, uv).rgb * 2.0 - 1.0;
	tn.xy *= normal_strength;
	NORMAL_MAP = tn * 0.5 + 0.5;
	float m = texture(macro_tex, UV / macro_tile_m).r;
#endif
	float cover = clamp(orm.r * mix(1.0, mix(0.5, 1.4, m), macro_strength) + dirt + inst_dirt, 0.0, 1.0);
	vec3 clear = g_srgb_to_linear(COLOR.rgb) * tint * inst_tint.rgb;
	float ndv = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	float fr = pow(1.0 - ndv, 3.0) * fresnel_k;
	float thick = clamp((1.0 / max(ndv, 0.08) - 1.0) * thickness, 0.0, 1.0);
	clear *= mix(vec3(1.0), edge_tint, thick);
	ALBEDO = mix(clear * 0.6, galb * albedo_mul, cover);
	ALPHA = clamp(mix(glass_alpha, 0.92, cover) + (fr * 0.9 + thick * 0.3) * (1.0 - cover), 0.0, 1.0);
	ROUGHNESS = clamp(mix(0.04, orm.g, max(cover, orm.b * 0.6)) * rough_mul, 0.03, 1.0);
	METALLIC = 0.0;
	SPECULAR = mix(0.5, 1.0, reflect * 0.7 * (1.0 - cover));
}
