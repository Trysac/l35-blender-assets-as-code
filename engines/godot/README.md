# Trysac Low-Poly Sampler — Godot 4

1. Copy the `TrysacSampler/` folder into your project root (`res://TrysacSampler/`).
2. Godot imports every `Models/*.glb` automatically (one mesh, one material using
   `Textures/T_Palette_256.png` sampled *nearest*). Metres, Y up, pivot at the base of props and
   at the corner of modules (modules snap to a 2 m grid, 3 m per storey).
3. Open `Scenes/town.tscn`, `Scenes/forest.tscn` or `Scenes/camp.tscn`: the sample scenes are
   rebuilt from the same placement JSON (`Scenes/*.scene.json`) used for the Blender, Unity and
   Unreal versions, which in turn come from Seedworks (L34) layouts.
4. Recolour the whole pack by replacing `T_Palette_256.png` (alternative palettes in the source
   zip: `palette/autumn.json`, `palette/night.json`).

LODs are shipped for Unity/Unreal (FBX); Godot 4 generates its own mesh LODs on import.
Licence: models CC0 1.0 (`LICENSE-ASSETS`), code MIT (`LICENSE`).
