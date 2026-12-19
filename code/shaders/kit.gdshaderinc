// Material library (C12) prop shader body: `kit_atlas` (opaque) and `kit_cutout` (alpha scissor).
// One shared atlas for every prop: flat colours live in the sRGB-encoded vertex colour and the UV points at
// a white cell of the roughness x metallic grid; patterns / lettering / signs are atlas regions.
// A tiling grime map (object-space triplanar, so it sticks to moving props) adds wear in cavities;
// per-placement `inst_tint` / `inst_wear` come from MatLib.vary().
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D atlas_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D atlas_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D grime_tex : hint_default_white, filter_linear_mipmap, repeat_enable; // data: 1 clean
uniform float grime_tile_m = 1.5;
uniform float relief_strength = 1.0;   // atlas region relief (kit_orm alpha = 0.5 + height_px / 16): raised stencil paint, cast lettering
uniform float kit_grime = 0.25;   // (was `grime`: renamed for the C22 wear param of the same name)

instance uniform vec4 inst_tint : source_color = vec4(1.0);
instance uniform float inst_wear = 0.0;

varying vec3 opos;
varying vec3 onrm;
#ifdef MASKS
#define WEAR_HAS_OPOS
#include "res://core/matlib/wear.gdshaderinc"
varying vec3 kit_wnrm;
#endif

void vertex() {
	opos = VERTEX;
	onrm = NORMAL;
#ifdef MASKS
	kit_wnrm = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
#endif
}

void fragment() {
	vec4 a = texture(atlas_albedo, UV);
	vec3 orm = texture(atlas_orm, UV).rgb;
	// relief normal from the height texels around (flat 0.5 everywhere but regions with relief; fades out with the mips)
	vec2 ts = 1.0 / vec2(textureSize(atlas_orm, 0));
	float rhx = texture(atlas_orm, UV + vec2(ts.x, 0.0)).a - texture(atlas_orm, UV - vec2(ts.x, 0.0)).a;
	float rhy = texture(atlas_orm, UV + vec2(0.0, ts.y)).a - texture(atlas_orm, UV - vec2(0.0, ts.y)).a;
	NORMAL_MAP = normalize(vec3(-rhx * 8.0 * relief_strength, rhy * 8.0 * relief_strength, 1.0)) * 0.5 + 0.5;
	vec3 vc = mix(COLOR.rgb / 12.92, pow((COLOR.rgb + 0.055) / 1.055, vec3(2.4)), step(0.04045, COLOR.rgb));
	vec3 bw = pow(abs(onrm), vec3(4.0));
	bw /= (bw.x + bw.y + bw.z);
	vec3 p = opos / grime_tile_m;
	float g = texture(grime_tex, p.zy).r * bw.x + texture(grime_tex, p.xz).r * bw.y + texture(grime_tex, p.xy).r * bw.z;
	float gk = clamp(kit_grime + inst_wear * 0.7, 0.0, 1.0);
	vec3 alb = a.rgb * vc * inst_tint.rgb * mix(1.0, g, gk);
	float rough = mix(orm.g, 1.0, (1.0 - g) * gk * 0.5);
	float metal = orm.b;
	float ao = orm.r;
#ifdef MASKS
	ao *= wear_apply(alb, rough, metal, 1.0, normalize(kit_wnrm).y, UV2, COLOR.a);
#endif
	ALBEDO = alb;
	ROUGHNESS = rough;
	METALLIC = metal;
	AO = ao;
	AO_LIGHT_AFFECT = 0.3;
#ifdef CUTOUT
	// alpha is a signed distance field (assetgen/matlib/build.py _sdf_alpha, 0.5 = the shape's edge): crisp when
	// magnified, antialiased over one screen pixel, and on C22 masked assets eroded by the wear noise (`decal_wear`:
	// worn stencils) and by the chips (lettering chips with the paint under it).
	float sd = a.a;
#ifdef MASKS
	float er = wear_tri(opos / chip_scale + vec3(inst_wear_seed * 7.31, inst_wear_seed * 3.17, inst_wear_seed * 5.03),
		onrm).r;
	vec4 kmk = texture(mask_tex, wear_uv2(UV2));
	sd -= (decal_wear * 0.3 * smoothstep(0.3, 0.9, er) + chip * inst_masks.x * 0.6 * kmk.g * er) * wear_k(UV2);
#endif
	float w = clamp(fwidth(sd) * 0.7, 0.002, 0.25);
	ALPHA = smoothstep(0.5 - w, 0.5 + w, sd);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ALPHA_ANTIALIASING_EDGE = 0.4;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(atlas_albedo, 0));
#endif
}
