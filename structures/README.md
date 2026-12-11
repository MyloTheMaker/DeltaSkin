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
