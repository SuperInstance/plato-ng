#!/usr/bin/env python3
"""
dungeon_bridge.py — PLATO-NG → gh-dungeons integration bridge.

Fetches room tiles from PLATO-NG and maps them to gh-dungeons
dungeon config format: tile lifecycle → dungeon difficulty,
tile content → monster registry, room structure → dungeon layout.

Outputs YAML-ready dungeon config for gh-dungeons consumption.

Lifecycle → Difficulty:
  Active    → 1x (standard encounter)
  Superseded → 2x (harder — legacy knowledge guarded fiercely)
  Retracted  → 0x (removed — no encounter, room is empty)

Usage:
  python3 dungeon_bridge.py                       # One-shot: all rooms
  python3 dungeon_bridge.py --room engine_room    # Single room
  python3 dungeon_bridge.py --watch               # Polling service
  python3 dungeon_bridge.py --yaml                # YAML output
"""

import json, os, sys, time, hashlib, ssl, urllib.request
from typing import Dict, List, Optional

# ── Config ─────────────────────────────────────────────────────────────────

PLATO_URL = os.environ.get("PLATO_URL", "https://localhost:8847")
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
POLL_INTERVAL = 30

# The 5 healths — one letter codes for monster key mapping
HEALTH_TYPES = ["S", "A", "D", "C", "H"]

# Monster type archetypes — mapped from tile content/domain
MONSTER_ARCHETYPES = {
    "bug":      {"name": "Tile Bug",    "color": "#44aa44", "glyph": "b", "hp": 5,  "atk": 2},
    "memory":   {"name": "Memory Leak", "color": "#4488ff", "glyph": "m", "hp": 8,  "atk": 3},
    "deadlock": {"name": "Deadlock",    "color": "#ff4444", "glyph": "d", "hp": 12, "atk": 5},
    "spam":     {"name": "Spam Mob",    "color": "#ffaa44", "glyph": "s", "hp": 3,  "atk": 1},
    "ghost":    {"name": "Ghost Tile",  "color": "#aabbcc", "glyph": "g", "hp": 10, "atk": 4},
    "boss":     {"name": "Constraint",  "color": "#ff44ff", "glyph": "B", "hp": 30, "atk": 10},
}

# ── PLATO-NG Client ───────────────────────────────────────────────────────

def plato_get(path: str) -> Optional[dict]:
    try:
        url = f"{PLATO_URL}{path}"
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        resp = urllib.request.urlopen(url, timeout=10, context=ctx)
        return json.loads(resp.read().decode())
    except Exception as e:
        return None

def list_rooms() -> List[str]:
    data = plato_get("/rooms")
    if not data:
        return []
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        rooms = data.get("rooms", data.get("room_names", []))
        if isinstance(rooms, dict):
            return list(rooms.keys())
        if isinstance(rooms, list):
            return rooms
    return []

def get_room_tiles(room_name: str) -> List[dict]:
    data = plato_get(f"/room/{room_name}/history")
    if not data:
        return []
    if isinstance(data, list):
        return data
    return data.get("tiles", data.get("results", []))

# ── Lifecycle Mapping ─────────────────────────────────────────────────────

def classify_tile_lifecycle(tile: dict) -> str:
    """Determine tile lifecycle status.

    Rules:
      - Retracted tiles: answer is empty/falsy, or has tag "retracted",
        or confidence < 0.2
      - Superseded tiles: tile has a "supersedes" field, or tag "superseded",
        or tag "deprecated"
      - Active tiles: everything else
    """
    answer = tile.get("answer", "")
    confidence = tile.get("confidence", 0.5)
    tags = tile.get("tags", [])
    if not isinstance(tags, list):
        tags = [str(tags)]

    # Check retraction
    if not answer or confidence is not None and confidence < 0.2:
        return "Retracted"
    if "retracted" in tags:
        return "Retracted"

    # Check supersession
    if tile.get("supersedes") is not None:
        return "Superseded"
    if "superseded" in tags or "deprecated" in tags:
        return "Superseded"

    return "Active"

LIFECYCLE_MULTIPLIER = {
    "Active":     1,   # 1x difficulty
    "Superseded": 2,   # 2x difficulty — legacy knowledge guarded fiercely
    "Retracted":  0,   # No encounter at all
}

# ── Tile → Monster ───────────────────────────────────────────────────────

def tile_to_monster(tile: dict, room_name: str, idx: int) -> Dict:
    """Convert a PLATO tile to a gh-dungeons monster entry."""
    lifecycle = classify_tile_lifecycle(tile)
    difficulty_mult = LIFECYCLE_MULTIPLIER.get(lifecycle, 1)

    question = tile.get("question", "???")
    domain = tile.get("domain", "unknown")
    answer = tile.get("answer", "")
    tags = tile.get("tags", [])
    if not isinstance(tags, list):
        tags = [str(tags)]

    # Pick archetype based on content
    combined = f"{question} {domain} {' '.join(tags)} {answer}".lower()
    archetype = MONSTER_ARCHETYPES["bug"]
    for keyword, arch in MONSTER_ARCHETYPES.items():
        if keyword in combined:
            archetype = arch
            break

    # Scale HP/AK by lifecycle multiplier and tile confidence
    confidence = tile.get("confidence", 0.5)
    hp_scaled = archetype["hp"] * difficulty_mult * (0.5 + confidence)
    atk_scaled = archetype["atk"] * difficulty_mult * (0.5 + confidence)

    # Generate unique monster ID
    monster_id = f"{room_name[:3]}_{domain[:4]}_{idx}"

    return {
        "id": monster_id,
        "name": archetype["name"],
        "color": archetype["color"],
        "glyph": "B" if lifecycle == "Superseded" else archetype["glyph"],
        "hp": int(hp_scaled),
        "atk": int(atk_scaled),
        "difficulty": difficulty_mult,
        "lifecycle": lifecycle,
        "room": room_name,
        "domain": domain,
        "description": f"A {archetype['name'].lower()} spawned from {domain}/{question[:30]}",
        "loot": [],  # could be filled from tile payload
    }

# ── Room → Dungeon Level ─────────────────────────────────────────────────

def room_to_dungeon_level(room_name: str, tiles: List[dict]) -> Dict:
    """Convert a PLATO room to a gh-dungeons dungeon level."""
    # Count lifecycle stats
    lifecycle_counts = {"Active": 0, "Superseded": 0, "Retracted": 0}
    total_difficulty = 0

    monsters = []
    for i, tile in enumerate(tiles):
        lifecycle = classify_tile_lifecycle(tile)
        lifecycle_counts[lifecycle] = lifecycle_counts.get(lifecycle, 0) + 1
        mult = LIFECYCLE_MULTIPLIER.get(lifecycle, 1)
        total_difficulty += mult

        if lifecycle != "Retracted":
            monster = tile_to_monster(tile, room_name, i)
            monsters.append(monster)

    # Determine level based on total difficulty
    level = max(1, total_difficulty // 5)
    # Cap difficulty to reasonable dungeon levels
    level = min(level, 20)

    return {
        "level": level,
        "name": room_name.replace("_", " ").title(),
        "room_id": room_name,
        "description": f"A dungeon level generated from PLATO-NG room '{room_name}'",
        "width": 20,
        "height": 20,
        "monsters": monsters,
        "monster_count": len(monsters),
        "lifecycle_stats": lifecycle_counts,
        "total_difficulty": total_difficulty,
        "tile_count": len(tiles),
        "health_types": HEALTH_TYPES,
        "exits": {
            "north": None,  # Filled by dungeon compiler
            "south": None,
            "east": None,
            "west": None,
        },
    }

# ── Monster Registry (YAML-ready) ────────────────────────────────────────

def generate_yaml_dungeon_config(all_levels: Dict[str, Dict]) -> str:
    """Generate a gh-dungeons-compatible YAML dungeon config."""
    lines = ["# PLATO-NG → gh-dungeons dungeon config", "# Auto-generated by dungeon_bridge.py", ""]

    # Global monster registry
    all_monsters = []
    for room_name, level in all_levels.items():
        for m in level["monsters"]:
            if m not in all_monsters:
                all_monsters.append(m)

    lines.append("# ── Monster Registry ──")
    lines.append("monsters:")
    for m in all_monsters:
        lines.append(f"  {m['id']}:")
        lines.append(f"    name: \"{m['name']}\"")
        lines.append(f"    color: \"{m['color']}\"")
        lines.append(f"    glyph: \"{m['glyph']}\"")
        lines.append(f"    hp: {m['hp']}")
        lines.append(f"    atk: {m['atk']}")
        lines.append(f"    difficulty: {m['difficulty']}")
        lines.append(f"    lifecycle: \"{m['lifecycle']}\"")
        lines.append(f"    room: \"{m['room']}\"")
        lines.append(f"    domain: \"{m['domain']}\"")
        lines.append(f"    description: \"{m['description']}\"")

    lines.append("")
    lines.append("# ── Health Types ──")
    lines.append("health_types: [S, A, D, C, H]")

    # Dungeon levels
    lines.append("")
    lines.append("# ── Dungeon Levels ──")
    lines.append("levels:")
    for room_name, level in sorted(all_levels.items()):
        lines.append(f"  {room_name}:")
        lines.append(f"    name: \"{level['name']}\"")
        lines.append(f"    room_id: \"{level['room_id']}\"")
        lines.append(f"    level: {level['level']}")
        lines.append(f"    description: \"{level['description']}\"")
        lines.append(f"    width: {level['width']}")
        lines.append(f"    height: {level['height']}")
        lines.append(f"    monster_count: {level['monster_count']}")
        lines.append(f"    tile_count: {level['tile_count']}")
        lines.append(f"    total_difficulty: {level['total_difficulty']}")
        lines.append(f"    lifecycle_stats:")
        for lc, cnt in level["lifecycle_stats"].items():
            lines.append(f"      {lc}: {cnt}")
        if level["monsters"]:
            lines.append(f"    monsters:")
            for m in level["monsters"]:
                lines.append(f"      - {m['id']}")
        if level["exits"]:
            lines.append(f"    exits:")
            for dir_name, target in level["exits"].items():
                lines.append(f"      {dir_name}: \"{target}\"")

    lines.append("")
    lines.append("# ⚡ TIP: Feed this to gh-dungeons to generate the dungeon grid.")
    lines.append("#   cat dungeon-config.yaml | gh-dungeons generate")
    return "\n".join(lines)

# ── Output ────────────────────────────────────────────────────────────────

def write_dungeon_config(levels: Dict[str, Dict], fmt: str = "json"):
    """Write dungeon config to output directory."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if fmt == "yaml":
        yaml_content = generate_yaml_dungeon_config(levels)
        path = os.path.join(OUTPUT_DIR, "dungeon-config.yaml")
        with open(path, "w") as f:
            f.write(yaml_content)
        print(f"[dungeon-bridge] YAML config → {path}")
    else:
        # JSON output
        json_output = {
            "generated_at": time.time(),
            "generator": "plato-ng-dungeon-bridge",
            "room_count": len(levels),
            "total_monsters": sum(len(l["monsters"]) for l in levels.values()),
            "levels": levels,
        }
        path = os.path.join(OUTPUT_DIR, "dungeon-config.json")
        with open(path, "w") as f:
            json.dump(json_output, f, indent=2)
        print(f"[dungeon-bridge] JSON config → {path}")

    # Also write monster registry separately
    all_monsters = []
    seen_ids = set()
    for level in levels.values():
        for m in level["monsters"]:
            if m["id"] not in seen_ids:
                all_monsters.append(m)
                seen_ids.add(m["id"])

    registry_path = os.path.join(OUTPUT_DIR, "monster-registry.json")
    with open(registry_path, "w") as f:
        json.dump({
            "generated_at": time.time(),
            "monster_count": len(all_monsters),
            "monsters": all_monsters,
            "health_types": HEALTH_TYPES,
        }, f, indent=2)
    print(f"[dungeon-bridge] Monster registry → {registry_path}")

# ── Main Logic ────────────────────────────────────────────────────────────

def compile_all_rooms(target_room: str = None, fmt: str = "json"):
    """Fetch PLATO rooms and compile dungeon config for each."""
    rooms = list_rooms()
    if not rooms:
        print("[dungeon-bridge] No rooms found on PLATO-NG")
        return {}

    if target_room and target_room in rooms:
        rooms = [target_room]

    levels = {}
    for room_name in rooms:
        tiles = get_room_tiles(room_name)
        if not tiles:
            print(f"[dungeon-bridge]  ⚠ {room_name}: no tiles, skipping")
            continue
        try:
            level = room_to_dungeon_level(room_name, tiles)
            levels[room_name] = level
            lc = level["lifecycle_stats"]
            print(f"[dungeon-bridge]  ✓ {room_name}: {len(tiles)} tiles, "
                  f"{lc['Active']}A/{lc['Superseded']}S/{lc['Retracted']}R, "
                  f"level {level['level']}, {level['monster_count']} monsters")
        except Exception as e:
            print(f"[dungeon-bridge]  ✗ {room_name}: {e}")

    if levels:
        write_dungeon_config(levels, fmt)

    return levels

def run_service(fmt: str = "json"):
    """Run as a continuous polling service."""
    print(f"[dungeon-bridge] Service mode: polling every {POLL_INTERVAL}s")
    last_hash = ""
    while True:
        try:
            rooms = list_rooms()
            # Hash to detect changes
            hash_input = []
            for r in rooms:
                tiles = get_room_tiles(r)
                if tiles:
                    tag_hash = hashlib.md5(
                        json.dumps([t.get("tags", []) for t in tiles[:5]],
                                   sort_keys=True).encode()
                    ).hexdigest()
                    hash_input.append(f"{r}:{len(tiles)}:{tag_hash}")
            current_hash = hashlib.md5("|".join(hash_input).encode()).hexdigest()

            if current_hash != last_hash:
                print(f"[dungeon-bridge] Change detected")
                compile_all_rooms(fmt=fmt)
                last_hash = current_hash
            else:
                print(f"[dungeon-bridge] No changes ({len(rooms)} rooms)")
        except KeyboardInterrupt:
            print(f"\n[dungeon-bridge] Shutting down")
            break
        except Exception as e:
            print(f"[dungeon-bridge] Error: {e}")
        time.sleep(POLL_INTERVAL)

def main():
    """Entry point."""
    target_room = None
    fmt = "json"

    if "--room" in sys.argv:
        idx = sys.argv.index("--room")
        if idx + 1 < len(sys.argv):
            target_room = sys.argv[idx + 1]
    if "--yaml" in sys.argv:
        fmt = "yaml"
    if "--watch" in sys.argv or "--service" in sys.argv:
        run_service(fmt)
    else:
        levels = compile_all_rooms(target_room, fmt)
        if levels:
            print(f"[dungeon-bridge] Done. {len(levels)} dungeon levels generated.")
            print(f"[dungeon-bridge] Output in {OUTPUT_DIR}")
        else:
            print("[dungeon-bridge] No levels generated.")
            print("[dungeon-bridge] Is PLATO-NG running?")

if __name__ == "__main__":
    main()
