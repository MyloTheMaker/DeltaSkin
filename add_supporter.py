#!/usr/bin/env python3
"""
add_supporter.py - add a Ko-fi supporter to DeltaItems as a cameo.

Drop in their skin texture + a few details, and this copies the skin into skins/
and adds (or updates) their entry in cameos.json. The mod reads cameos.json live on
server start, so no rebuild is needed - just push the repo.

Run it with flags, or with no flags to be prompted step by step:

    python3 add_supporter.py --skin ~/Downloads/jane.png --name "Jane Doe" \
        --soul BRAVERY --inspect "* A real one." --display both --role shopkeeper \
        --offers "deltaitems:knight_sword:250:0"

    python3 add_supporter.py            # interactive

Flags:
    --skin REF         the supporter's skin: a local .png path, a direct image URL,
                       or a Minecraft username (skin pulled from Mojang). 64x64 expected.
    --name NAME        their display name
    --soul SOUL        one of DETERMINATION BRAVERY JUSTICE KINDNESS PATIENCE INTEGRITY PERSEVERANCE
                       (omit to let the mod pick one at random)
    --inspect TEXT     the line shown when a player sneak-right-clicks them
    --display MODE     npc = walks around | statue = only on Donor Statue pedestals | both (default)
    --role ROLE        none (default) | shopkeeper (Dark Dollars) | villager (emeralds)
    --offers LIST      comma-separated  mod:item:buy:sell  (sell 0 = can't be sold back)
    --dev              mark as a rare, tougher "dev" variant
    --commit           git add/commit/push the change for you
"""
import argparse, base64, json, os, re, shutil, struct, subprocess, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SKINS_DIR = os.path.join(HERE, "skins")
CAMEOS = os.path.join(HERE, "cameos.json")
SOULS = ["DETERMINATION", "BRAVERY", "JUSTICE", "KINDNESS", "PATIENCE", "INTEGRITY", "PERSEVERANCE"]
DISPLAYS = ["npc", "statue", "both"]
ROLES = ["none", "shopkeeper", "villager"]


def _get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": "DeltaItems-add-supporter"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read() if binary else r.read().decode("utf-8")


def mojang_skin_url(username):
    """Look up a player's current skin URL from Mojang, or None if the name has no custom skin."""
    prof = json.loads(_get(f"https://api.mojang.com/users/profiles/minecraft/{username}"))
    uuid = prof["id"]
    data = json.loads(_get(f"https://sessionserver.mojang.com/session/minecraft/profile/{uuid}"))
    for p in data.get("properties", []):
        if p.get("name") == "textures":
            tex = json.loads(base64.b64decode(p["value"]))
            return tex.get("textures", {}).get("SKIN", {}).get("url")
    return None


def resolve_skin(value):
    """Turn a skin reference into a local .png path. Accepts a local path, a direct image URL,
    or a Minecraft username (skin pulled from Mojang). Returns (path, is_temp)."""
    if value.startswith(("http://", "https://")):
        tmp = os.path.join(tempfile.mkdtemp(), "skin.png")
        open(tmp, "wb").write(_get(value, binary=True))
        return tmp, True
    if os.path.isfile(value):
        return value, False
    # Otherwise treat it as a Minecraft username.
    try:
        url = mojang_skin_url(value)
    except Exception as e:
        sys.exit(f"ERROR: '{value}' isn't a file or URL, and the Minecraft lookup failed ({e}).")
    if not url:
        sys.exit(f"ERROR: Minecraft account '{value}' has no custom skin to pull.")
    tmp = os.path.join(tempfile.mkdtemp(), "skin.png")
    open(tmp, "wb").write(_get(url, binary=True))
    return tmp, True


def png_size(path):
    """Return (w, h) from a PNG header, or None if it isn't a PNG we can read."""
    try:
        with open(path, "rb") as f:
            head = f.read(24)
        if head[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        return struct.unpack(">II", head[16:24])
    except Exception:
        return None


def ask(prompt, default=None, choices=None):
    while True:
        suffix = f" [{default}]" if default else ""
        if choices:
            suffix = f" ({'/'.join(choices)})" + suffix
        val = input(f"{prompt}{suffix}: ").strip()
        if not val and default is not None:
            return default
        if not val and default is None and not choices:
            return ""
        if choices and val and val.lower() not in [c.lower() for c in choices]:
            print(f"  -> please pick one of: {', '.join(choices)}")
            continue
        return val


def parse_offers(raw):
    offers = []
    for chunk in [c for c in raw.split(",") if c.strip()]:
        parts = chunk.split(":")
        # mod:item:buy:sell  -> item id is the first two parts joined by ':'
        if len(parts) < 4:
            print(f"  ! skipping bad offer '{chunk}' (need mod:item:buy:sell)")
            continue
        item = parts[0] + ":" + parts[1]
        try:
            buy, sell = int(parts[2]), int(parts[3])
        except ValueError:
            print(f"  ! skipping bad offer '{chunk}' (buy/sell must be numbers)")
            continue
        offers.append({"item": item, "buy": buy, "sell": sell})
    return offers


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--skin")
    ap.add_argument("--name")
    ap.add_argument("--soul")
    ap.add_argument("--inspect")
    ap.add_argument("--display", choices=DISPLAYS)
    ap.add_argument("--role", choices=ROLES)
    ap.add_argument("--offers", default="")
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--commit", action="store_true")
    a = ap.parse_args()

    interactive = not (a.skin and a.name)
    if interactive:
        print("== Add a DeltaItems supporter ==\n(press Enter to accept a [default])\n")
        a.skin = a.skin or ask("Skin (.png path, image URL, or Minecraft username)")
        a.name = a.name or ask("Display name")
        a.display = a.display or ask("Show them as", default="both", choices=DISPLAYS).lower()
        a.soul = a.soul if a.soul is not None else ask("Soul (blank = random)", default="")
        a.inspect = a.inspect if a.inspect is not None else ask("Inspect line (blank = random)", default="")
        a.role = a.role or ask("Role", default="none", choices=ROLES).lower()
        if a.role in ("shopkeeper", "villager"):
            a.offers = a.offers or ask("Offers (mod:item:buy:sell, comma-separated; blank = auto)", default="")
        if not a.dev:
            a.dev = ask("Dev variant?", default="no", choices=["yes", "no"]).lower() == "yes"
    a.display = (a.display or "both").lower()
    a.role = (a.role or "none").lower()

    # --- resolve + validate skin (local path, image URL, or Minecraft username) ---
    if not a.skin:
        sys.exit("ERROR: a skin is required (a file, an image URL, or a Minecraft username).")
    skin_src, _is_temp = resolve_skin(a.skin)
    size = png_size(skin_src)
    if size is None:
        sys.exit(f"ERROR: {a.skin} did not resolve to a readable PNG.")
    if size != (64, 64):
        print(f"  ! warning: skin is {size[0]}x{size[1]}, not 64x64. Modern skins should be 64x64; adding anyway.")

    if not a.name:
        sys.exit("ERROR: a name is required.")
    if a.soul and a.soul.upper() not in SOULS:
        sys.exit(f"ERROR: unknown soul '{a.soul}'. Pick one of: {', '.join(SOULS)}")

    # --- copy skin into skins/<Name>.png ---
    safe = re.sub(r"[^A-Za-z0-9_]", "", a.name.replace(" ", "_"))
    if not safe:
        sys.exit("ERROR: name has no usable letters/digits for a filename.")
    os.makedirs(SKINS_DIR, exist_ok=True)
    skin_rel = f"skins/{safe}.png"
    dest = os.path.join(HERE, skin_rel)
    shutil.copyfile(skin_src, dest)
    print(f"  + copied skin -> {skin_rel}")

    # --- build the cameo entry ---
    entry = {"name": a.name, "skin": skin_rel, "display": a.display}
    if a.soul:
        entry["soul"] = a.soul.upper()
    if a.inspect:
        entry["inspect"] = a.inspect
    if a.role in ("shopkeeper", "villager"):
        entry["role"] = a.role
        offers = parse_offers(a.offers) if a.offers else []
        if offers:
            entry["offers"] = offers
    if a.dev:
        entry["dev"] = True

    # --- load, replace-by-name, save cameos.json ---
    data = []
    if os.path.isfile(CAMEOS):
        try:
            data = json.load(open(CAMEOS))
            if not isinstance(data, list):
                sys.exit("ERROR: cameos.json is not a JSON array.")
        except json.JSONDecodeError as e:
            sys.exit(f"ERROR: cameos.json is invalid JSON ({e}).")
    before = len(data)
    data = [c for c in data if str(c.get("name", "")).lower() != a.name.lower()]
    replaced = len(data) != before
    data.append(entry)
    with open(CAMEOS, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    print(f"  {'~ updated' if replaced else '+ added'} cameo '{a.name}' ({a.display}) -> cameos.json ({len(data)} total)")

    # --- optional commit/push ---
    if a.commit:
        try:
            subprocess.run(["git", "-C", HERE, "add", skin_rel, "cameos.json"], check=True)
            subprocess.run(["git", "-C", HERE, "commit", "-m", f"Add supporter: {a.name}"], check=True)
            subprocess.run(["git", "-C", HERE, "push"], check=True)
            print("  + committed and pushed.")
        except subprocess.CalledProcessError as e:
            print(f"  ! git step failed ({e}); commit/push by hand.")
    else:
        print("\nDone. Commit & push when ready:")
        print(f'  git add {skin_rel} cameos.json && git commit -m "Add supporter: {a.name}" && git push')


if __name__ == "__main__":
    main()
