"""C23 J1 metrics (lane metrics). Deterministic measurements on texture maps, swatch renders and assets.

Shared API (swarm/blackboard.md, implement exactly):
    material_stats(maps: dict[str, np.ndarray], tile_m: float, cls: str) -> dict
    image_stats(img: np.ndarray, m_per_px: float) -> dict
    compare(stats: dict, ref_stats: list[dict]) -> dict  # per-check {value, ref_p10, ref_p90, noise_floor, status, why}
Extras: dists_fn(a, b) (exact DISTS with torch, filter-bank stand-in without), swd_fn(a, b), dists_backend(),
noise_floors(ref_stats), worst(checks), table_md(checks), category(surface), thresholds (one table).
Submodules: `metrics.dists` (= dists_iqa: dists, texture_distance, feature_means, backend), `metrics.swd`
(= swd_patch: summary, distance, swd), `metrics.bands`, `metrics.stats` (hist_w1), `metrics.checks` (compare).
"""
from . import thresholds  # noqa: F401
from .categories import CATEGORIES, category  # noqa: F401
from .checks import compare, noise_floors, table_md, worst  # noqa: F401
from . import dists_iqa as dists  # noqa: F401  (module alias: metrics.dists.texture_distance etc.)
from . import swd_patch as swd  # noqa: F401  (module alias: metrics.swd.distance etc.)
from .dists_iqa import backend as dists_backend  # noqa: F401
from .dists_iqa import dists as dists_fn  # noqa: F401
from .stats import VERSION, hist_w1, image_stats, material_stats  # noqa: F401
from .swd_patch import swd as swd_fn  # noqa: F401
