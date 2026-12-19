// C22 masked twin of surface_world_hex.gdshader (wear layers from the asset's baked masks: wear.gdshaderinc). Bound per asset by the import hook.
shader_type spatial;
#define MASKS
#define WORLD_UV
#define HEX
#include "res://core/matlib/surface.gdshaderinc"
