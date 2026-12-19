// Material library (C12) sampling helpers for CUSTOM shaders (terrain, fx, anything that blends several library
// sets in one shader). Same tiling maths as surface.gdshaderinc, but every function takes the maps as sampler
// arguments, so one shader can sample rock, rock_strata, asphalt, dirt... side by side.
//   #include "res://core/matlib/sample.gdshaderinc"
// Bind the uniforms from the library with MatLib.surface_params("rock") (albedo / orm / normal textures, tile_m,
// tint, albedo_mul...) so the custom shader shows exactly the library's scans and tuning. Data maps (orm, normal,
// detail, macro) must NOT be source_color.
// Functions (all return MlsTex: alb = linear albedo, orm = AO / rough / metal, n = normal):
//   mls_plain(alb, orm, nrm, uv)                     regular tiling; n = tangent-space (xy along uv)
//   mls_hex(alb, orm, nrm, uv)                       stochastic hex tiling (feature-less sets only); n tangent-space
//   mls_triplanar(alb, orm, nrm, wpos, wnrm, tile_m, normal_strength, hex)
//                                                    world triplanar, n = WORLD normal (normalized); hex = bool
//   mls_view_normal(n_world, VIEW_MATRIX)            -> NORMAL
//   mls_ground(alb, orm, nrm, wpos_xz, wnrm, tile_m, normal_strength, hex)
//                                                    top-down world-XZ projection, n = WORLD normal

struct MlsTex {
	vec3 alb;
	vec3 orm;
	vec3 n;
};

vec2 mls_hash2(vec2 p) {
	p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
	return fract(sin(p) * 43758.5453);
}

MlsTex mls_plain(sampler2D alb, sampler2D orm, sampler2D nrm, vec2 uv) {
	MlsTex o;
	o.alb = texture(alb, uv).rgb;
	o.orm = texture(orm, uv).rgb;
	o.n = texture(nrm, uv).rgb * 2.0 - 1.0;
	return o;
}

MlsTex mls_hex(sampler2D alb, sampler2D orm, sampler2D nrm, vec2 uv) {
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
	vec3 albs[3]; vec3 orms[3]; vec3 ns[3];
	vec3 ww;
	for (int i = 0; i < 3; i++) {
		vec2 h = mls_hash2(vs[i]);
		float a = h.x * 6.2831853;
		mat2 r = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
		vec2 suv = r * uv + h * 7.0;
		albs[i] = textureGrad(alb, suv, r * dx, r * dy).rgb;
		orms[i] = textureGrad(orm, suv, r * dx, r * dy).rgb;
		vec3 n = textureGrad(nrm, suv, r * dx, r * dy).rgb * 2.0 - 1.0;
		n.xy = transpose(r) * n.xy;
		ns[i] = n;
		ww[i] = pow(w[i], 6.0) * (0.6 + dot(albs[i], vec3(0.3, 0.59, 0.11)));
	}
	ww /= (ww.x + ww.y + ww.z);
	MlsTex o;
	o.alb = albs[0] * ww.x + albs[1] * ww.y + albs[2] * ww.z;
	o.orm = orms[0] * ww.x + orms[1] * ww.y + orms[2] * ww.z;
	o.n = ns[0] * ww.x + ns[1] * ww.y + ns[2] * ww.z;
	return o;
}

MlsTex mls_sample(sampler2D alb, sampler2D orm, sampler2D nrm, vec2 uv, bool hex) {
	if (hex) {
		return mls_hex(alb, orm, nrm, uv);
	}
	return mls_plain(alb, orm, nrm, uv);
}

// world triplanar (same projections / signs as surface.gdshaderinc TRIPLANAR); projections < 2 % weight skipped
MlsTex mls_triplanar(sampler2D alb, sampler2D orm, sampler2D nrm, vec3 wpos, vec3 wnrm, float tile_m,
		float normal_strength, bool hex) {
	vec3 n = normalize(wnrm);
	vec3 bw = pow(abs(n), vec3(4.0));
	bw /= (bw.x + bw.y + bw.z);
	vec3 sg = sign(n);
	MlsTex o;
	o.alb = vec3(0.0);
	o.orm = vec3(0.0);
	vec3 wn = n;
	float bsum = 0.0;
	if (bw.x > 0.02) {
		MlsTex t = mls_sample(alb, orm, nrm, vec2(wpos.z * sg.x, -wpos.y) / tile_m, hex);
		t.n.xy *= normal_strength;
		o.alb += t.alb * bw.x; o.orm += t.orm * bw.x;
		wn += vec3(0.0, t.n.y, t.n.x * sg.x) * bw.x;
		bsum += bw.x;
	}
	if (bw.y > 0.02) {
		MlsTex t = mls_sample(alb, orm, nrm, vec2(wpos.x * sg.y, -wpos.z) / tile_m, hex);
		t.n.xy *= normal_strength;
		o.alb += t.alb * bw.y; o.orm += t.orm * bw.y;
		wn += vec3(t.n.x * sg.y, 0.0, t.n.y) * bw.y;
		bsum += bw.y;
	}
	if (bw.z > 0.02) {
		MlsTex t = mls_sample(alb, orm, nrm, vec2(-wpos.x * sg.z, -wpos.y) / tile_m, hex);
		t.n.xy *= normal_strength;
		o.alb += t.alb * bw.z; o.orm += t.orm * bw.z;
		wn += vec3(-t.n.x * sg.z, t.n.y, 0.0) * bw.z;
		bsum += bw.z;
	}
	o.alb /= bsum;
	o.orm /= bsum;
	o.n = normalize(wn);
	return o;
}

// top-down projection for floors / roads (cheaper than triplanar on near-flat ground)
MlsTex mls_ground(sampler2D alb, sampler2D orm, sampler2D nrm, vec2 wpos_xz, vec3 wnrm, float tile_m,
		float normal_strength, bool hex) {
	MlsTex t = mls_sample(alb, orm, nrm, vec2(wpos_xz.x, -wpos_xz.y) / tile_m, hex);
	t.n = normalize(normalize(wnrm) + vec3(t.n.x, 0.0, t.n.y) * normal_strength);
	return t;
}

vec3 mls_view_normal(vec3 n_world, mat4 view_matrix) {
	return normalize((view_matrix * vec4(n_world, 0.0)).xyz);
}
