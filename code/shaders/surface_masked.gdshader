// C22 masked twin of surface.gdshader (wear layers from the asset's baked masks: wear.gdshaderinc). Bound per asset by the import hook.
shader_type spatial;
#define MASKS
#define OBJ_TRIPLANAR
#include "res://core/matlib/surface.gdshaderinc"
