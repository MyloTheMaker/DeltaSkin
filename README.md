# DeltaSkin

Skins for the **DeltaItems** human NPC system. The mod lists these folders via the GitHub API on
server start and loads each PNG from this repo's raw URL on demand.

## Folders

- **`skins/`** — named NPCs. The filename is the name shown in game, `_` becomes a space.
  - `Alphys.png` → "Alphys"
  - `Town_Guard.png` → "Town Guard"
- **`skins_generic/`** — generic bodies. The filename doesn't matter; the mod gives each a random
  name from its built-in list. Use any filenames.

## Format

Standard Minecraft **64×64** player skins. Wide and slim (Alex, 3px arms) are both fine — the mod
auto-detects which from the skin's arm pixels. Old 64×32 skins are not supported.

## Notes

- New/changed skins are picked up the next time a server starts.
- Keep this repo **public** so the mod can read it without credentials.
- "Dev" humans (a rare, tougher variant) prefer a skin from `skins/`.
