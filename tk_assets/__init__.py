"""tk_assets — the Trysac asset library (R5): deterministic PCG32, a pure-Python low-poly mesh
builder, the palette atlas, the generator contract and the checks. `tk_assets.blender` (imported
only inside Blender) converts meshes, builds LODs and collisions, exports and renders."""

from .mesh import Mesh, Xf
from .meta import AssetMeta, Context, Params, rng_field
from .rng import Pcg32

__all__ = ["Mesh", "Xf", "AssetMeta", "Context", "Params", "rng_field", "Pcg32"]
__version__ = "1.0.0"
GENERATOR_VERSION = "1.0.0"
