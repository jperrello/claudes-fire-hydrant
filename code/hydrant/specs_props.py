"""props lane rows of the C6 prop table (M-V2, C12-native). Merged into specs.SPECS (see specs.py for the keys).

Blender axes: size = (x width, y length, z height). Front = -Y (Godot +Z). All rows matlib=True: flat colours fold
into kit_atlas, emissive / transparent materials stay named (FX looks them up), detail is atlas regions.
"""


def _r(*names):
    return ["region:" + n for n in names]


C12 = dict(matlib=True)

PROPS = {
    # ---- roadside.py
    "barricade_road_closed": dict(size=(2.4, None, None), tris=2000, collide=True, **C12,
                                  mats=["surf_paint_worn"] + _r("stripes_red_white", "sign_road_closed"),
                                  front=("region:sign_road_closed", "")),
    "barricade_quarantine":  dict(size=(2.4, None, None), tris=2000, collide=True, **C12,
                                  mats=["surf_paint_worn"] + _r("stripes_red_white", "sign_quarantine_zone"),
                                  front=("region:sign_quarantine_zone", "")),
    "cone":                  dict(size=(None, None, 0.7), tris=300, collide=False, **C12,
                                  mats=["surf_plastic", "region:se_cone_band"]),
    "guardrail_4m":          dict(size=(4.0, None, 0.75), tris=600, collide=True, **C12, mats=["surf_steel"],
                                  exact_x=(-2.0, 2.0), front=()),
    "utility_pole":          dict(size=(None, None, 9.0), tris=800, collide=True, **C12,
                                  mats=["surf_steel_dirty", "surf_wood_weathered"], offcentre=True),
    "street_lamp":           dict(size=(None, None, 6.0), tris=800, collide=True, **C12,
                                  mats=["surf_paint_worn", "lamp_glow"], emissive=["lamp_glow"], offcentre=True,
                                  front=("lamp_glow", "")),
    "sign_chevron":          dict(size=(None, None, 2.2), tris=400, collide=True, **C12,
                                  mats=_r("sign_chevron"), front=("region:sign_chevron", "")),
    "sign_warning":          dict(size=(None, None, 2.2), tris=400, collide=True, **C12,
                                  mats=_r("warning_diamond"), front=("region:warning_diamond", "")),
    "jersey_barrier":        dict(size=(3.0, None, None), tris=200, collide=True, **C12,
                                  mats=["surf_concrete_stained", "region:stripes_yellow_black"]),
    "debris":                dict(size=(3.0, 3.0, None), tris=800, collide=False, **C12,
                                  mats=["surf_wood_weathered", "surf_asphalt_dirty"]),
    # ---- vehicles.py / vehicles2.py
    "military_truck":        dict(size=(2.5, 7.5, 3.1), tris=6000, collide=True, **C12,
                                  mats=["kit_atlas", "surf_canvas_olive"] + _r("grille_military", "wheel_military"),
                                  front=("region:grille_military", "surf_canvas_olive")),
    "wagon_wrecked":         dict(size=(None, 4.9, None), tris=6000, collide=True, **C12,
                                  mats=["kit_atlas", "flasher"] + _r("rust_patch", "plate_us"), emissive=["flasher"],
                                  front=("region:grille_chrome", "")),
    "sedan":                 dict(size=(None, 4.6, None), tris=5000, collide=True, **C12,
                                  mats=["kit_atlas", "tail_light"] + _r("grille_chrome", "plate_us", "wheel_chrome"),
                                  front=("region:grille_chrome", "")),
    "police_car":            dict(size=(None, 5.0, None), tris=5000, collide=True, **C12,
                                  mats=["kit_atlas", "lightbar_red", "lightbar_blue"]
                                  + _r("police_door", "police_911", "police_badge"),
                                  emissive=["lightbar_red", "lightbar_blue"], front=("region:grille_dark", "")),
    "pickup_rusty":          dict(size=(None, 5.3, None), tris=5000, collide=True, **C12,
                                  mats=["kit_atlas"] + _r("grille_chrome", "rust_patch", "plate_us"),
                                  front=("region:grille_chrome", "")),
    "apc":                   dict(size=(2.6, 6.5, 2.8), tris=6000, collide=True, **C12,
                                  mats=["kit_atlas"] + _r("grille_military", "warning_diamond", "army_star"),
                                  front=("region:grille_military", "")),
    "military_jeep":         dict(size=(None, 4.8, None), tris=4000, collide=True, **C12,
                                  mats=["kit_atlas"] + _r("grille_military", "army_star"),
                                  front=("region:grille_military", "")),
    # ---- civil.py
    "oil_drum":              dict(size=(0.58, 0.58, 0.9), tris=300, collide=True, **C12,
                                  mats=["surf_paint_worn"] + _r("rust_patch", "hazmat_1203"), front=("region:hazmat_1203", "")),
    "suitcase":              dict(size=("max_xy", 0.8), tris=250, collide=False, **C12,
                                  mats=["surf_plastic_worn", "surf_leather"]),
    "trash_bin":             dict(size=(None, None, 1.1), tris=300, collide=True, **C12,
                                  mats=["surf_paint_worn", "region:trash_label"], front=("region:trash_label", "")),
    "gas_pump":              dict(size=(None, None, 1.8), tris=800, collide=True, **C12,
                                  mats=["surf_paint_worn", "pump_globe"] + _r("pump_ethyl", "pump_dial", "se_pump_sticker"),
                                  front=("region:pump_dial", ""), emissive=["pump_globe"]),
    "crystal_a":             dict(size=(None, None, 0.8), tris=600, collide=True, **C12,
                                  mats=["surf_crystal_glow", "surf_rock_tri"], emissive=[]),  # C20 (nature): glow = library crystal_glow
    "crystal_b":             dict(size=(None, None, 1.8), tris=600, collide=True, **C12,
                                  mats=["surf_crystal_glow", "surf_rock_tri"], emissive=[]),  # C20 (nature): glow = library crystal_glow
    "crystal_c":             dict(size=(None, None, 3.5), tris=600, collide=True, **C12,
                                  mats=["surf_crystal_glow", "surf_rock_tri"], emissive=[]),  # C20 (nature): glow = library crystal_glow
    # ---- street.py (v2)
    "mailbox":               dict(size=(0.2, None, 1.34), tris=400, collide=True, **C12,
                                  mats=["surf_paint_worn", "surf_wood_weathered"] + _r("mail_us", "se_mail_number"), front=()),
    "picket_fence":          dict(size=(3.0, None, 1.1), tris=600, collide=True, **C12, mats=["surf_paint_worn"],
                                  exact_x=(-1.5, 1.5), front=()),
    "hydrant":               dict(size=(None, None, 0.778), tris=6400, collide=True, **C12,  # M-HP hero prop (C21/C22)
                                  mats=["surf_paint_clean", "surf_paint_clean_gloss", "surf_paint_vehicle", "surf_rust_metal",
                                        "region:hp_hydrant_cap_ring"],
                                  # wear by exposure: clean (matte) = exposed parts (heavy chips), gloss = sheltered barrel (light)
                                  # hydrant-final (critics round 2: "chips on open faces", "uniform flecks over the dome"):
                                  # wear lives on edges / rims / bolts + the kick zone, not broad patches on open faces;
                                  # chip band 15 mm (refs' measured worn band ~15 mm), grime in crevices and at the base
                                  masks={"preset": "painted_steel_abandoned", "chip": 0.5, "chip_scale": 0.2, "chip_exposure": 0.3,
                                         "chip_patch": 0.1,
                                         "chip_color": "#5E3A2C", "chip_metal": 0.3, "rust": 0.45, "streaks": 0.6,
                                         "grime": 0.75, "dust": 0.45, "mud": 0.55, "mud_color": "#574A3A",
                                         "mud_height": 0.10, "sun_fade": 0.5, "px": 1024, "streak_len": 0.15,
                                         "edge_width_m": 0.015, "edge_falloff": 1.3,
                                         "surf_paint_clean_gloss": {"chip": 0.32},  # sheltered barrel
                                         "surf_paint_clean": {"chip": 0.75},  # exposed
                                         # hardware: corners only, rust in the seat crevice (not a whole-nut noise)
                                         "surf_paint_vehicle": {"chip": 0.2, "chip_patch": 0.0, "chip_exposure": 0.0,
                                                                "rust": 0.2},
                                         "surf_rust_metal": {"chip": 0.0, "rust": 0.0, "dust": 0.2}},
                                  bevel=False),  # chamfers modelled (nuts); C22 bevel would add ~1800 tris
    "traffic_light":         dict(size=(None, None, 6.45), tris=1200, collide=True, **C12, offcentre=True,
                                  mats=["surf_paint_worn", "region:traffic_lenses"], front=("region:traffic_lenses", "")),
    "bus_stop":              dict(size=(3.8, None, 2.58), tris=1500, collide=True, **C12,
                                  mats=["surf_paint_worn", "surf_glass_dirty"] + _r("ad_cola", "bus_stop_sign", "se_timetable"),
                                  front=("region:bus_stop_sign", "")),
    "road_sign_post":        dict(size=(None, None, 2.43), tris=200, collide=True, **C12,
                                  mats=["region:sign_stop"], front=("region:sign_stop", "")),
    "road_sign_speed":       dict(size=(None, None, 2.33), tris=200, collide=True, **C12,
                                  mats=["region:sign_speed_35"], front=("region:sign_speed_35", "")),
    "road_sign_street":      dict(size=(None, None, 2.9), tris=300, collide=True, **C12,
                                  mats=_r("street_main", "street_elm", "sign_stop"), front=("region:sign_stop", "")),
    "shopping_cart":         dict(size=(None, None, 1.04), tris=600, collide=True, **C12,
                                  mats=["surf_steel", "region:wire_grid"], front=()),
    "newspaper_box":         dict(size=(0.48, None, 1.04), tris=300, collide=True, **C12,
                                  mats=["surf_paint_worn", "surf_glass_dirty"] + _r("news_herald", "se_newsprint"), front=("region:news_herald", "")),
    "bench":                 dict(size=(1.8, None, 0.87), tris=400, collide=True, **C12,
                                  mats=["surf_paint_worn", "surf_wood_weathered"], front=()),
    # ---- cars2.py (v2)
    "car_hatchback":         dict(size=(None, 4.1, None), tris=4000, collide=True, **C12,
                                  mats=["kit_atlas", "tail_light"] + _r("grille_dark", "plate_us", "wheel_steel"),
                                  front=("region:grille_dark", "")),
    "minivan":               dict(size=(None, 5.15, None), tris=4000, collide=True, **C12,
                                  mats=["kit_atlas", "tail_light"] + _r("grille_chrome", "plate_us"),
                                  front=("region:grille_chrome", "")),
    "school_bus_wreck":      dict(size=(None, 10.1, 3.0), tris=8000, collide=True, **C12,
                                  mats=["kit_atlas", "surf_paint_vehicle"] + _r("school_bus", "school_district", "sign_stop"),
                                  front=("region:grille_chrome", "")),
    "tow_truck":             dict(size=(None, None, 3.1), tris=6000, collide=True, **C12,
                                  mats=["kit_atlas", "flasher"] + _r("tow_door", "plate_us"), emissive=["flasher"],
                                  front=("region:grille_chrome", "")),
    "fuel_tanker":           dict(size=(None, None, 3.4), tris=8000, collide=True, **C12,
                                  mats=["kit_atlas", "surf_paint_worn"] + _r("tanker_gasoline", "hazmat_1203"),
                                  front=()),
    "dumpster":              dict(size=(2.12, 1.2, None), tris=400, collide=True, **C12,
                                  mats=["surf_painted_metal", "surf_plastic", "region:se_dumpster_stencil"], front=()),
}
