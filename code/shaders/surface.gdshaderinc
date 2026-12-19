// Material library (C12) production surface shader body. Measured in godot/labs/material_lab.
// Each variant .gdshader defines its options, then includes this file:
//   TRIPLANAR  world-space 3-axis projection, no UVs (terrain, rock walls, cliff props)
//   WORLD_UV   world XZ projection (ground planes / road patches placed at runtime)
//   (neither)  mesh UV in metres (Blender box-projected UVs, see assetgen/matlib/bl.py)
//   PATCH      (with WORLD_UV) ragged, faded edges: a loose patch lying on another surface (MatLib.patch)
//   HEX        stochastic hex tiling of the base set (feature-less textures only: asphalt, dirt, gravel...)
//   OBJ_TRIPLANAR  (masked mesh-UV twins) object-space triplanar: = box projection on axis faces, blended on curved
//              ones (no brightness seam where box UVs switch axis on domes / rounded bodies); sticks to the object
//   MASKS      C22 wear layers from the asset's baked masks (UV2) - see wear.gdshaderinc (*_masked.gdshader)
// Layers: base set (albedo / ORM / normal) -> detail map (faded out by distance) -> macro variation ->
// dirt / wet / tint (material defaults, plus per-placement `instance uniform`s set by MatLib.vary()).
// Vertex colour is sRGB-encoded (baked AO / tint from the Blender kits) and multiplies albedo.
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm_tex : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
// data textures: never source_color (0.5-centred detail would be sRGB-decoded and darken everything)
uniform sampler2D detail_albedo : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D detail_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D macro_tex : hint_default_white, filter_linear_mipmap, repeat_enable;

uniform float tile_m = 4.0;               // metres per base tile
uniform float normal_strength = 1.0;
uniform float rough_mul = 1.0;
uniform float rough_mid = 0.5;             // M-JD: the base map's mean roughness (written by the build)
uniform float rough_spread = 1.0;          // M-JD: roughness variance around rough_mid (1 = scan, 0 = flat, >1 = more)
uniform float metal_mul = 1.0;
uniform vec3 tint : source_color = vec3(1.0);
uniform float albedo_mul = 1.0;            // brightness lift for very dark scans (tint can only darken)
uniform bool vertex_color_srgb = true;     // false for remapped legacy assets (their vertex colour is linear)
uniform float detail_tile_m = 0.6;
uniform float detail_strength = 0.6;
uniform float detail_normal_k = 0.2;         // share of the shared grit normal (M-HP: 1.0 read as one stucco bump on every material)
uniform vec2 detail_fade = vec2(6.0, 18.0); // full detail before x metres, none after y
uniform float macro_tile_m = 40.0;
uniform float macro_strength = 1.0;    // 0..1 large-scale brightness / roughness patches
uniform vec3 dirt_color : source_color = vec3(0.16, 0.13, 0.10);
uniform float dirt = 0.0;                  // 0..1 patchy dirt (material default)
uniform float wet = 0.0;                   // 0..1 darker + glossier
uniform float wear = 0.0;                  // 0..1 grime in cavities
uniform float fade = 0.0;                  // 0..1 sun-bleach: desaturate + lighten (C20 plastic_worn)
uniform float emission = 0.0;              // C20 crystal_glow: glow strength, colour = vertex colour x tint
uniform float emission_mask = 0.8;         // 0 = even glow, 1 = glow follows the texture's luminance

instance uniform vec4 inst_tint : source_color = vec4(1.0);
instance uniform float inst_dirt = 0.0;
instance uniform float inst_wet = 0.0;
instance uniform float inst_glow = 1.0;    // per-placement emission multiplier (pulse / dim a glowing crystal)
instance uniform float inst_wear = 0.0;    // per-placement extra cavity grime (MatLib.vary wear)
#ifdef MASKS
#include "res://core/matlib/wear.gdshaderinc"
#endif

varying vec3 wpos;
varying vec3 wnrm;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
#ifdef MASKS
	opos = VERTEX;
	onrm = NORMAL;
#endif
}

vec3 ml_srgb_to_linear(vec3 c) {
	return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}

struct MlTex {
	vec3 alb;
	vec3 orm;
	vec3 tn; // tangent-space normal, xy along the projection's (u, v)
};

#ifdef HEX
vec2 ml_hash2(vec2 p) {
	p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
	return fract(sin(p) * 43758.5453);
}

MlTex ml_base(vec2 uv) {
	// triangle grid (2 sqrt 3 per tile), 3 randomly offset + rotated samples, sharpened luminance-weighted blend
	vec2 g = uv * 3.4641016;
	vec2 sk = vec2(g.x - 0.57735027 * g.y, 1.15470054 * g.y);
	vec2 b = floor(sk);
	vec3 t = vec3(fract(sk), 0.0);
	t.z = 1.0 - t.x - t.y;
	vec3 w;
	vec2 vs[3];
	if (t.z > 0.0) {
		w = vec3(t.z, t.y, t.x);
		vs = vec2[3](b, b + vec2(0.0, 1.0), b + vec2(1.0, 0.0));
	} else {
		w = vec3(-t.z, 1.0 - t.y, 1.0 - t.x);
		vs = vec2[3](b + vec2(1.0), b + vec2(1.0, 0.0), b + vec2(0.0, 1.0));
	}
	vec2 dx = dFdx(uv), dy = dFdy(uv);
	MlTex o;
	o.alb = vec3(0.0); o.orm = vec3(0.0); o.tn = vec3(0.0);
	vec3 albs[3]; vec3 orms[3]; vec3 tns[3];
	vec3 ww;
	for (int i = 0; i < 3; i++) {
		vec2 h = ml_hash2(vs[i]);
		float a = h.x * 6.2831853;
		mat2 r = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
		vec2 suv = r * uv + h * 7.0;
		albs[i] = textureGrad(albedo_tex, suv, r * dx, r * dy).rgb;
		orms[i] = textureGrad(orm_tex, suv, r * dx, r * dy).rgb;
		vec3 n = textureGrad(normal_tex, suv, r * dx, r * dy).rgb * 2.0 - 1.0;
		n.xy = transpose(r) * n.xy;
		tns[i] = n;
		ww[i] = pow(w[i], 6.0) * (0.6 + dot(albs[i], vec3(0.3, 0.59, 0.11)));
	}
	ww /= (ww.x + ww.y + ww.z);
	for (int i = 0; i < 3; i++) {
		o.alb += albs[i] * ww[i];
		o.orm += orms[i] * ww[i];
		o.tn += tns[i] * ww[i];
	}
	return o;
}
#else
MlTex ml_base(vec2 uv) {
	MlTex o;
	o.alb = texture(albedo_tex, uv).rgb;
	o.orm = texture(orm_tex, uv).rgb;
	o.tn = texture(normal_tex, uv).rgb * 2.0 - 1.0;
	return o;
}
#endif

// ab = surface coordinates in metres along the projection's two axes (+V follows +b)
MlTex ml_project(vec2 ab, float detail_k) {
	MlTex o = ml_base(vec2(ab.x, -ab.y) / tile_m);
	if (detail_k > 0.001) {
		vec2 duv = vec2(ab.x, -ab.y) / detail_tile_m;
		o.alb *= mix(vec3(1.0), texture(detail_albedo, duv).rgb * 2.0, detail_k);
		vec3 dn = texture(detail_normal, duv).rgb * 2.0 - 1.0;
		o.tn = vec3(o.tn.xy + dn.xy * detail_k * detail_normal_k, o.tn.z); // whiteout-style add, damped
	}
	o.tn.xy *= normal_strength;
	return o;
}

void fragment() {
	float detail_k = detail_strength * (1.0 - smoothstep(detail_fade.x, detail_fade.y, length(VERTEX)));
	vec3 alb;
	vec3 ormv;
#if defined(TRIPLANAR) || defined(OBJ_TRIPLANAR)
#ifdef OBJ_TRIPLANAR
	vec3 n = normalize(onrm);
	vec3 tp = opos;
#else
	vec3 n = normalize(wnrm);
	vec3 tp = wpos;
#endif
	vec3 bw = pow(abs(n), vec3(4.0));
	bw /= (bw.x + bw.y + bw.z);
	vec3 sg = sign(n);
	vec3 wn = n;
	alb = vec3(0.0);
	ormv = vec3(0.0);
	if (bw.x > 0.02) {
		MlTex t = ml_project(vec2(tp.z * sg.x, tp.y), detail_k);
		alb += t.alb * bw.x; ormv += t.orm * bw.x;
		wn += vec3(0.0, t.tn.y, t.tn.x * sg.x) * bw.x;
	}
	if (bw.y > 0.02) {
		MlTex t = ml_project(vec2(tp.x * sg.y, tp.z), detail_k);
		alb += t.alb * bw.y; ormv += t.orm * bw.y;
		wn += vec3(t.tn.x * sg.y, 0.0, t.tn.y) * bw.y;
	}
	if (bw.z > 0.02) {
		MlTex t = ml_project(vec2(-tp.x * sg.z, tp.y), detail_k);
		alb += t.alb * bw.z; ormv += t.orm * bw.z;
		wn += vec3(-t.tn.x * sg.z, t.tn.y, 0.0) * bw.z;
	}
	float bsum = (bw.x > 0.02 ? bw.x : 0.0) + (bw.y > 0.02 ? bw.y : 0.0) + (bw.z > 0.02 ? bw.z : 0.0);
	alb /= bsum;
	ormv /= bsum;
#ifdef OBJ_TRIPLANAR
	wn = (MODEL_MATRIX * vec4(wn, 0.0)).xyz;
#endif
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(wn), 0.0)).xyz);
	vec2 macro_uv = (abs(n.y) > 0.6 ? tp.xz : vec2(tp.x + tp.z, tp.y)) / macro_tile_m;
#elif defined(WORLD_UV)
	MlTex t = ml_project(vec2(wpos.x, wpos.z), detail_k);
	alb = t.alb;
	ormv = t.orm;
	vec3 wn = normalize(normalize(wnrm) + vec3(t.tn.x, 0.0, t.tn.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	vec2 macro_uv = wpos.xz / macro_tile_m;
#else
	// mesh UV in metres (V up); regular tangent-space normal mapping
	MlTex t = ml_project(vec2(UV.x, -UV.y), detail_k);
	alb = t.alb;
	ormv = t.orm;
	NORMAL_MAP = vec3(t.tn.xy, t.tn.z) * 0.5 + 0.5;
	vec2 macro_uv = UV / macro_tile_m + wpos.xz / (macro_tile_m * 4.0);
#endif
	float m = texture(macro_tex, macro_uv).r;
	alb *= mix(1.0, mix(0.72, 1.18, m), macro_strength);
	float base_lum = dot(alb, vec3(0.299, 0.587, 0.114));
	vec3 vcol = (vertex_color_srgb ? ml_srgb_to_linear(COLOR.rgb) : COLOR.rgb) * tint * inst_tint.rgb;
	alb *= vcol * albedo_mul;
	alb = mix(alb, vec3(dot(alb, vec3(0.299, 0.587, 0.114))) * 1.25 + 0.04, fade * 0.6);
	float rough = mix(rough_mid, ormv.g, rough_spread) * rough_mul * mix(1.0, mix(0.8, 1.08, m), macro_strength);
	float d = clamp(dirt + inst_dirt, 0.0, 1.0) * smoothstep(0.25, 0.75, m + 0.25);
	alb = mix(alb, dirt_color * (0.8 + 0.4 * m), d);
	rough = mix(rough, 0.95, d);
	alb *= 1.0 - clamp(wear + inst_wear, 0.0, 1.0) * (1.0 - ormv.r) * 0.8;
	float wt = clamp(wet + inst_wet, 0.0, 1.0);
	alb *= mix(1.0, 0.55, wt);
	rough = mix(rough, 0.08, wt * 0.9);
	float metal = clamp(ormv.b * metal_mul, 0.0, 1.0) * (1.0 - d);   // dirt is a dielectric layer (M-JD)
	float ao = ormv.r;
#ifdef MASKS
	ao *= wear_apply(alb, rough, metal, ormv.r, normalize(wnrm).y, UV2, COLOR.a);
#endif
	ALBEDO = alb;
	ROUGHNESS = clamp(rough, 0.04, 1.0);
	METALLIC = metal;
	AO = ao;
	AO_LIGHT_AFFECT = 0.3;
	if (emission > 0.0) {
		EMISSION = vcol * emission * inst_glow * mix(1.0, clamp(base_lum * 2.0 - 0.2, 0.0, 2.0), emission_mask);
	}
#ifdef PATCH
	// UV spans 0..1 over the patch plane: noisy edge falloff
	vec2 e = min(UV, 1.0 - UV);
	float edge = min(e.x, e.y) * 2.0 + (texture(macro_tex, wpos.xz * 0.35).r - 0.5) * 0.5;
	ALPHA = smoothstep(0.02, 0.3, edge);
#endif
}
