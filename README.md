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

# Supporters

Ko-fi supporters get added to the mod as **cameos** — named humans with their own skin, soul, and
line. A cameo can walk the world as a "special" human, stand frozen on a **Donor Statue** pedestal,
or both. They're defined in `cameos.json` here and loaded live on server start, so **no rebuild is
needed** — just add the entry and push.

## Easiest way: run it from the browser (GitHub Actions)

No terminal needed. In this repo on GitHub:

1. Open the **Actions** tab.
2. Pick **Add supporter** in the left sidebar.
3. Click **Run workflow**, fill in the form (name, skin, soul, etc.), and run it.

For **Skin**, enter a **Minecraft username** (their skin is pulled from Mojang), a **direct PNG
URL**, or the **path of a skin already in this repo**. The workflow fetches the skin, updates
`cameos.json`, and commits the change — live on the next server start.

> First time only: if the commit step fails with a permissions error, go to **Settings → Actions →
> General → Workflow permissions** and set **Read and write permissions**.

## Or locally: `add_supporter.py`

Drop in their skin and answer a couple of prompts; the script copies the skin into `skins/` and
adds (or updates) their `cameos.json` entry for you.

```bash
# interactive — just follow the prompts
python3 add_supporter.py

# or all at once
python3 add_supporter.py --skin ~/Downloads/jane.png --name "Jane Doe" \
    --soul BRAVERY --inspect "* A real one." --display both \
    --role shopkeeper --offers "deltaitems:knight_sword:250:0" --commit
```

Flags: `--skin` `--name` `--soul` `--inspect` `--display {npc|statue|both}` `--role {none|shopkeeper|villager}`
`--offers "mod:item:buy:sell,..."` `--dev` `--commit`. It re-uses the name to **update** an existing
supporter, validates the skin is a 64×64 PNG, and (with `--commit`) stages, commits, and pushes.

## cameos.json format

Each entry in the array:

- `name` (required) — the NPC's name.
- `skin` — path in this repo (default `skins/<Name>.png`, `_` for spaces).
- `display` — `npc` (walks around), `statue` (only appears on Donor Statue pedestals), or `both` (default).
- `soul` — one of DETERMINATION, BRAVERY, JUSTICE, KINDNESS, PATIENCE, INTEGRITY, PERSEVERANCE (tints the name).
- `inspect` — the line shown when a player sneak-right-clicks them.
- `role` — `shopkeeper` (Dark Dollars) or `villager` (emeralds); omit for a plain cameo. Statues never trade.
- `offers` — `[{ "item": "mod:id", "buy": N, "sell": M }]` (0 disables that side). Omit to auto-generate.
- `dev` — true for a rare, tougher variant.

`npc`/`both` cameos appear as the "special" humans (and via `/human special`). `statue`/`both` cameos
are the ones a placed **Donor Statue** pedestal picks from; the pedestal's tier (Stone → Starsteel)
sets the statue's material and glow. See `cameos.json` in this repo for a worked example.
