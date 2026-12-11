# Structures

Drop Minecraft **structure `.nbt` files** here (the files a Structure Block saves, or any
`.nbt` exported by WorldEdit/Litematica as a structure). They're loaded by the mod at runtime,
so you can add structures **without updating the mod**.

Add one the easy way: **Actions tab -> "Add structure" -> Run workflow**, give it a name and a
direct link to the `.nbt`. Or just upload the file here into `structures/` (Add file -> Upload files).

In game (as an operator):
- `/deltastructure list` - see what's available here.
- `/deltastructure place <name> [rotation]` - stamp it at your feet. rotation is 0 / 90 / 180 / 270.

Notes:
- The file name (without `.nbt`, lowercase, underscores for spaces) is the `<name>` you place.
- Structure files are normally gzip-compressed (as a Structure Block saves them).

## Automatic generation

Every `.nbt` you add here **generates in the world automatically** (in newly generated Overworld
chunks) - no mod update needed. You can still place any of them by hand with `/deltastructure place`.

To tune one, use the **"Tune structure generation"** workflow (or edit `structures.json` here):

```json
[
  { "name": "my_tower", "rarity": 350, "surface": true,
    "biomes": ["minecraft:plains","minecraft:forest"], "rotate": true },
  { "name": "secret_bunker", "enabled": false }
]
```

- `rarity` - roughly 1-in-N chunks (bigger = rarer; default 350)
- `surface` - snap to the surface (default true); set false and use `minY`/`maxY` for underground
- `biomes` - limit to these biome ids (omit = any)
- `rotate` - random rotation (default true)
- `enabled` - set false to keep it manual-only

Structures only appear in **newly generated** chunks, not places you've already explored.
