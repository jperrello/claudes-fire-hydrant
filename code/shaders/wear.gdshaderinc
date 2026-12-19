// C22 wear layers (lane wear), included by surface.gdshaderinc / kit.gdshaderinc when MASKS is defined
// (core/matlib/*_masked.gdshader). Only assets exported with bl.convert(masks=...) get these shaders: the import
// hook gives each library material of such an asset a masked twin (assets/gen/matlib/masked/<asset>__<mat>.tres)
// that shares every scan texture and adds the asset's baked mask texture.
// Inputs:  mask_tex on UV2 (R ambient occlusion, G convex edge, B concave cavity, A downward rust-streak flow),
//          COLOR.a = height above the asset's ground / 2 m, wear_noise (RGBA breakup, object-space triplanar).
// Layers (order): grime in cavities -> rust bloom + streaks -> chips (primer, bare metal core) -> dust on up
// faces -> mud from the ground line -> baked AO. Amounts default 0 (off); per placement MatLib.vary() scales them
// (inst_masks = chip, grime, dust, rust multipliers; inst_mud; inst_wear_seed shifts the breakup).
// Mirrored node for node by assetgen/render/render_views.py (_wear) for the review / bench renders.

uniform sampler2D mask_tex : hint_default_white, filter_linear_mipmap, repeat_disable;
uniform sampler2D wear_noise : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float mask_ao = 0.0;
uniform float chip = 0.0;
uniform vec3 chip_color : source_color = vec3(0.353, 0.2, 0.141);
uniform vec3 chip_metal_color : source_color = vec3(0.56, 0.56, 0.565);
uniform float chip_metal = 0.5;
uniform float chip_scale = 0.35;
uniform float grime = 0.0;
uniform vec3 grime_color : source_color = vec3(0.23, 0.19, 0.15);
uniform float dust = 0.0;
uniform vec3 dust_color : source_color = vec3(0.64, 0.59, 0.51);
uniform float mud = 0.0;
uniform float mud_height = 0.25;
uniform vec3 mud_color : source_color = vec3(0.26, 0.22, 0.16);
uniform float rust = 0.0;
uniform vec3 rust_color : source_color = vec3(0.37, 0.17, 0.08);
uniform float streaks = 0.7;
uniform float chip_patch = 0.0;    // 0..1 broad paint-loss patches on exposed faces (follows the casting, not a ribbon)
uniform float chip_exposure = 0.0; // 0..1 chips follow exposure: tops (sky) + the kick zone 10-45 cm up, less on mid walls
uniform float decal_wear = 0.0;   // 0..1 atlas lettering / stencils (kit_cutout) worn away with the breakup
uniform float sun_fade = 0.0;      // 0..1 sun-bleached pigment: desaturate + chalk, by sky exposure (tops full)
uniform float sun_fade_side = 0.45; // share of the fade on vertical faces
uniform int wear_debug = 0;   // 1 AO, 2 edge, 3 cavity, 4 streak, 5 height (m / 2), 6 breakup: shown as albedo

instance uniform vec4 inst_masks = vec4(1.0);   // per-placement multipliers: chip, grime, dust, rust
instance uniform float inst_mud = 1.0;
instance uniform float inst_wear_seed = 0.0;

#ifndef WEAR_HAS_OPOS
varying vec3 opos;
varying vec3 onrm;
#endif

// per-part wear multiplier (bl.bake_masks wear_k): UV2.x carries an integer offset 2q (q 0 = 1.0, else k = (q-1)/4)
vec2 wear_uv2(vec2 uv2) {
	return vec2(uv2.x - 2.0 * floor(uv2.x * 0.5), uv2.y);
}

float wear_k(vec2 uv2) {
	float q = floor(uv2.x * 0.5 + 1e-4);
	return q < 0.5 ? 1.0 : (q - 1.0) * 0.25;
}

// object-space triplanar RGBA breakup (|n|^4 weights)
vec4 wear_tri(vec3 p, vec3 n) {
	vec3 w = pow(abs(n), vec3(4.0));
	w /= (w.x + w.y + w.z);
	return texture(wear_noise, p.zy) * w.x + texture(wear_noise, p.xz) * w.y + texture(wear_noise, p.xy) * w.z;
}

// alb: linear albedo, rough / metal: final-ish values, scan_ao: the scan's ORM occlusion (its own pits / scuffs),
// up: world-space normal y. Returns the baked AO to multiply into AO.
float wear_apply(inout vec3 alb, inout float rough, inout float metal, float scan_ao, float up, vec2 uv2, float hgt_a) {
	float wk = wear_k(uv2);
	vec4 mk = texture(mask_tex, wear_uv2(uv2));
	float hgt = hgt_a * 2.0;
	vec3 p = opos / chip_scale + vec3(inst_wear_seed * 7.31, inst_wear_seed * 3.17, inst_wear_seed * 5.03);
	vec4 wn = wear_tri(p, onrm);
	float brk = clamp(wn.r * 0.85 + (1.0 - scan_ao) * 0.6, 0.0, 1.0);
	// 0 sun fade: weathered pigment (before dirt: grime / rust / mud sit on the faded paint)
	float sk = sun_fade * smoothstep(0.2, 0.85, mk.r) * mix(sun_fade_side, 1.0, smoothstep(0.0, 0.9, up))
		* (0.75 + 0.25 * wn.g);
	float lum = dot(alb, vec3(0.299, 0.587, 0.114));
	alb = mix(alb, mix(vec3(lum), alb, 0.35) * 1.18 + 0.025, sk);
	rough = mix(rough, min(rough * 1.15, 1.0), sk);
	// 1 grime: crevices + broad occlusion, soft breakup
	float occl = clamp(mk.b + (1.0 - mk.r) * 0.8, 0.0, 1.0);
	float gk = clamp(grime * inst_masks.y * wk, 0.0, 1.0) * smoothstep(0.1, 0.9, occl * (0.5 + 0.6 * wn.g + 0.4 * wn.r));
	alb = mix(alb, grime_color * (0.8 + 0.4 * wn.g), gk * 0.6);
	rough = mix(rough, 0.9, gk * 0.6);
	metal *= 1.0 - gk * 0.8;
	// 2 rust: bloom on edges / crevices + vertical streaks under them
	float rk = clamp(rust * inst_masks.w * wk, 0.0, 1.0);
	vec2 aw = abs(onrm.xz) + 1e-4;
	aw /= (aw.x + aw.y);
	vec2 sv = vec2(0.0, opos.y / (chip_scale * 6.0));
	float sl = texture(wear_noise, vec2(p.z, sv.y)).b * aw.x + texture(wear_noise, vec2(p.x, sv.y)).b * aw.y;
	float streak = mk.a * mix(0.55, 1.0, smoothstep(0.2, 0.7, sl)) * streaks * (0.6 + 0.4 * wn.g);   // lines modulate, sources place
	float bloom_v = (mk.g * 0.9 + mk.b * 0.6) * (0.3 + 1.1 * brk);
	float bloom = smoothstep(1.05 - rk * 0.75, 1.25 - rk * 0.75, bloom_v);
	float rm = clamp(max(bloom, streak * rk * 1.2), 0.0, 1.0);
	vec3 rc = rust_color * mix(0.65, 1.35, wn.g);
	alb = mix(alb, rc, rm);
	rough = mix(rough, 0.88, rm);
	metal = mix(metal, 0.05, rm);
	// 3 chips: convex edges x breakup above a threshold set by the amount; primer rim, bare metal core
	float expo = clamp(0.3 + 0.7 * max(smoothstep(0.2, 0.9, up) * mk.r, 1.0 - smoothstep(0.1, 0.45, hgt)), 0.0, 1.0);
	float ck = clamp(chip * inst_masks.x * wk * mix(1.0, expo * 1.4, chip_exposure), 0.0, 1.0);
	// fine octave (dominant-axis projection, 3.7x finer): the chip contour follows high-res noise, not the mask texels
	vec3 an = abs(onrm);
	vec2 hp = an.x > max(an.y, an.z) ? p.zy : (an.y > an.z ? p.xz : p.xy);
	float hf = texture(wear_noise, hp * 3.7).r;
	float eg = mk.g * mix(0.55, 1.5, wn.g);              // band width varies along the edge (no constant ribbon)
	float patch = chip_patch * expo * smoothstep(0.5, 0.85, wn.g * 0.75 + mk.g * 0.35) * (0.45 + 0.9 * brk);
	float cv = max(eg * (0.35 + 1.1 * brk), patch) + (hf - 0.5) * 0.22 * smoothstep(0.05, 0.3, max(eg, patch));
	float th = 1.0 - ck * 0.95;
	float on = step(0.001, ck);
	float aa = clamp(fwidth(cv), 0.006, 0.05);   // screen-space AA of the threshold (no stair steps, no shimmer)
	float primer = smoothstep(th - aa, th + aa + 0.02, cv) * on;
	float bare = smoothstep(th + 0.15 - aa, th + 0.17 + aa, cv) * chip_metal * on;
	float rim = (smoothstep(th - 0.07, th, cv) - primer) * on;   // lifted, dirty paint edge around each chip
	alb *= 1.0 - 0.45 * max(rim, 0.0);
	alb = mix(alb, chip_color * (0.85 + 0.3 * wn.g), primer);
	rough = mix(rough, 0.7, primer);
	metal = mix(metal, 0.0, primer);
	alb = mix(alb, mix(chip_metal_color, rc, rk * 0.6 * wn.g), bare);
	rough = mix(rough, mix(0.38, 0.8, rk * wn.g), bare);
	metal = mix(metal, 0.45 * (1.0 - rk * wn.g), bare);   // > 0.5 goes black with no reflections
	// 4 dust: up faces that see the sky, gathering a little in crevices
	float dk = clamp(dust * inst_masks.z * wk, 0.0, 1.0) * smoothstep(0.3, 0.95, up) * smoothstep(0.3, 0.85, mk.r)
		* clamp(0.35 + 0.45 * wn.r + 0.2 * wn.g + 0.5 * mk.b, 0.0, 1.0);
	alb = mix(alb, dust_color * (0.92 + 0.16 * wn.a), dk * 0.75);
	rough = mix(rough, 0.95, dk);
	metal *= 1.0 - dk;
	// 5 mud: ragged band from the ground line + splash specks above it
	float mk_ = clamp(mud * inst_mud, 0.0, 1.0);
	float line = mud_height * (0.5 + 1.0 * wn.g);
	float band = 1.0 - smoothstep(line * 0.7, line, hgt);
	float splash = (1.0 - smoothstep(line, line * 2.4, hgt)) * wn.a * step(0.5, wn.r);
	float mm = clamp(max(band, splash * 0.9) * mk_ * 1.4, 0.0, 1.0) * step(0.001, mk_);
	alb = mix(alb, mud_color * (0.8 + 0.4 * wn.r), mm);
	rough = mix(rough, 0.92, mm);
	metal *= 1.0 - mm;
	if (wear_debug > 0) {
		float v = wear_debug == 1 ? mk.r : wear_debug == 2 ? mk.g : wear_debug == 3 ? mk.b : wear_debug == 4 ? mk.a
			: wear_debug == 5 ? hgt_a : brk;
		alb = vec3(v * v);
		rough = 1.0;
		metal = 0.0;
		return 1.0;
	}
	// baked AO: ambient (returned) + a little direct darkening (AO_LIGHT_AFFECT is only 0.3)
	alb *= mix(1.0, 0.55 + 0.45 * mk.r, mask_ao * 0.6);
	return mix(1.0, mk.r, mask_ao);
}
