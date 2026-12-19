"""Library surface -> J1 reference category (C23: compare with CC0 scans of the SAME material category).

Category names are the ones lane refs files reference scans under (`assetgen/judge/refs/<category>/`). Variants
inherit their surface's category (matlib.json `variants[v].surface`).
"""
from __future__ import annotations

SURFACE_CATEGORY = {
    "paint": "painted_metal", "paint_clean": "painted_metal", "paint_clean_hd": "painted_metal",
    "painted_metal": "painted_metal",
    "rust_metal": "rusted_metal",
    "steel": "bare_metal", "metal_plate": "bare_metal", "corrugated": "bare_metal",
    "wood_planks": "wood", "siding": "wood", "siding_hd": "wood", "bark": "bark", "bark_bleached": "bark",
    "concrete": "concrete", "brick": "brick",
    "tiles": "ceramic_tiles", "lab_tiles": "ceramic_tiles",
    "asphalt": "asphalt", "asphalt_cracked": "asphalt",
    "dirt": "ground", "gravel": "ground", "grass_dry": "ground",
    "rock": "stone", "rock_strata": "stone",
    "shingles": "roofing",
    "rubber": "rubber", "plastic": "plastic", "leather": "leather",
    "fabric": "fabric", "canvas": "fabric",
    "cardboard": "cardboard", "glass": "glass",
    "crystal": "other", "bone": "other", "fluid": "other", "skin": "other", "hair": "other", "charred": "charred",
}

CATEGORIES = sorted(set(SURFACE_CATEGORY.values()))


def category(surface: str) -> str:
    return SURFACE_CATEGORY.get(surface, "other")
