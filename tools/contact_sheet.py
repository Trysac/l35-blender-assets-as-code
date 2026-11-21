"""Contact sheet of previews (run inside Blender: it bundles numpy and can read/write PNG).

blender -b --factory-startup -P tools/contact_sheet.py -- <previews-dir> <out.png> [cell=160] [cols=8] [filter]
"""

import sys
from pathlib import Path

import bpy  # type: ignore[import-not-found]
import numpy as np  # type: ignore[import-not-found]

argv = sys.argv[sys.argv.index("--") + 1 :]
src, out = Path(argv[0]).resolve(), Path(argv[1]).resolve()
cell = int(argv[2]) if len(argv) > 2 else 160
cols = int(argv[3]) if len(argv) > 3 else 8
flt = argv[4] if len(argv) > 4 else ""
files = sorted(p for p in src.glob("*.png") if flt in p.name and "_turn" not in p.name)
rows = (len(files) + cols - 1) // cols
sheet = np.ones((rows * cell, cols * cell, 4), dtype=np.float32)
for k, f in enumerate(files):
    img = bpy.data.images.load(str(f))
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    step = max(1, w // cell)
    small = px[::step, ::step][:cell, :cell]
    r, c = divmod(k, cols)
    y0 = (rows - 1 - r) * cell
    sheet[y0 : y0 + small.shape[0], c * cell : c * cell + small.shape[1]] = small
    bpy.data.images.remove(img)
res = bpy.data.images.new("sheet", cols * cell, rows * cell, alpha=True)
res.pixels = sheet.ravel()
res.filepath_raw = str(out)
res.file_format = "WEBP" if out.suffix == ".webp" else "PNG"
res.save()
print(f"contact sheet: {len(files)} previews -> {out}")
