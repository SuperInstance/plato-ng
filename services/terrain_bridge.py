#!/usr/bin/env python3
"""
terrain_bridge.py — PLATO-NG → Terrain compiler bridge.

Connects to PLATO-NG at localhost:8847, fetches room tiles,
converts each room's tile data into Three.js-compatible scene JSON
using the terrain_core compiler, and writes output to
static/terrain-scenes/ for the 3D web renderer.

Usage:
  python3 terrain_bridge.py           # One-shot compile
  python3 terrain_bridge.py --watch   # Run as a polling service
"""

import json, os, sys, time, hashlib, urllib.request, ssl, math
from typing import Dict, List, Optional, Tuple

# SSL context for self-signed cert
_ssl_ctx = ssl.create_default_context()
_ssl_ctx.check_hostname = False
_ssl_ctx.verify_mode = ssl.CERT_NONE

# ── Config ─────────────────────────────────────────────────────────────────

PLATO_URL = os.environ.get("PLATO_URL", "https://localhost:8847")
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "terrain-scenes")
POLL_INTERVAL = 15  # seconds between polls in watch mode
MAX_TILES_PER_ROOM = 100

# ── Material mapping (mirrors terrain_core.py) ───────────────────────────

MATERIAL_MAP = {
    "metal":      {"color": "#8899aa", "metalness": 0.9, "roughness": 0.2},
    "steel":      {"color": "#99aabb", "metalness": 0.95, "roughness": 0.15},
    "iron":       {"color": "#556677", "metalness": 0.85, "roughness": 0.3},
    "wood":       {"color": "#8b6914", "metalness": 0.0, "roughness": 0.8},
    "teak":       {"color": "#6b4423", "metalness": 0.0, "roughness": 0.7},
    "water":      {"color": "#1a3a5a", "metalness": 0.1, "roughness": 0.1, "opacity": 0.7},
    "stone":      {"color": "#6a6a6a", "metalness": 0.0, "roughness": 0.9},
    "concrete":   {"color": "#7a7a7a", "metalness": 0.0, "roughness": 0.85},
    "glow":       {"color": "#ffff88", "emissive": "#ffff44", "emissiveIntensity": 1.0},
    "neon":       {"color": "#ff44ff", "emissive": "#ff00ff", "emissiveIntensity": 1.5},
    "fabric":     {"color": "#8888aa", "metalness": 0.0, "roughness": 0.95},
    "deck":       {"color": "#7a5c3a", "metalness": 0.0, "roughness": 0.85},
}

SIZE_SCALE = {"tiny": 0.25, "small": 0.5, "medium": 1.0, "large": 1.5, "huge": 2.5}

ROOM_THEMES = {
    "harbor":     {"bg": "#1a2a3a", "fg": "#2a4a6a", "accent": "#ffd700", "floor": "deck"},
    "forge":      {"bg": "#2a1a0a", "fg": "#4a2a0a", "accent": "#ff6644", "floor": "stone"},
    "dojo":       {"bg": "#1a1a2a", "fg": "#2a2a4a", "accent": "#44ff88", "floor": "wood"},
    "engine_room":{"bg": "#1a1a1a", "fg": "#2a2a2a", "accent": "#4488ff", "floor": "metal"},
    "wheelhouse": {"bg": "#0a1a2a", "fg": "#1a3a4a", "accent": "#44ffff", "floor": "wood"},
    "aft_deck":   {"bg": "#0a2a3a", "fg": "#1a4a5a", "accent": "#44ffaa", "floor": "deck"},
    "archives":   {"bg": "#1a1a1a", "fg": "#2a2a2a", "accent": "#44aaff", "floor": "stone"},
    "arena":      {"bg": "#2a0a0a", "fg": "#4a1a1a", "accent": "#ff4444", "floor": "stone"},
    "default":    {"bg": "#0a0a1a", "fg": "#1a1a3a", "accent": "#ffd700", "floor": "stone"},
}

# ── PLATO-NG Client ───────────────────────────────────────────────────────

def plato_get(path: str) -> Optional[dict]:
    """GET a JSON resource from PLATO-NG."""
    try:
        url = f"{PLATO_URL}{path}"
        resp = urllib.request.urlopen(url, timeout=10, context=_ssl_ctx)
        return json.loads(resp.read().decode())
    except Exception as e:
        print(f"[terrain-bridge] GET {path} error: {e}")
        return None

def plato_post(path: str, data: dict) -> Optional[dict]:
    """POST JSON to PLATO-NG."""
    try:
        url = f"{PLATO_URL}{path}"
        payload = json.dumps(data).encode()
        req = urllib.request.Request(url, data=payload,
                                     headers={"Content-Type": "application/json"})
        resp = urllib.request.urlopen(req, timeout=10, context=_ssl_ctx)
        return json.loads(resp.read().decode())
    except Exception as e:
        print(f"[terrain-bridge] POST {path} error: {e}")
        return None

def list_rooms() -> List[str]:
    """Fetch all room names from PLATO-NG via GET /rooms.
    
    The PLATO server returns {room_name: {info}, ...}.
    Falls back to checking for nested "rooms" or "room_names" keys.
    """
    data = plato_get("/rooms")
    if not data:
        return []
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        # If keys are room names (no 'rooms' wrapper), return them directly
        rooms = data.get("rooms", data.get("room_names", None))
        if rooms is None:
            # Direct dict: {room_name: {info}} → just return the keys
            return [k for k in data.keys() if not k.startswith("_")]
        if isinstance(rooms, dict):
            return list(rooms.keys())
        if isinstance(rooms, list):
            return rooms
    return []

def get_room_tiles(room_name: str) -> List[dict]:
    """Fetch tile history for a specific room."""
    data = plato_get(f"/room/{room_name}")
    if not data:
        return []
    if isinstance(data, list):
        return data[-MAX_TILES_PER_ROOM:]
    tiles = data.get("tiles", data.get("results", []))
    if isinstance(tiles, list):
        return tiles[-MAX_TILES_PER_ROOM:]
    return []

# ── Tile → Terrain Conversion ────────────────────────────────────────────

def infer_theme_from_tiles(tiles: List[dict]) -> str:
    """Infer room theme from tile tags and content."""
    all_tags = []
    all_content = ""
    for t in tiles:
        tags = t.get("tags", [])
        if isinstance(tags, list):
            all_tags.extend(tags)
        answer = t.get("answer", "")
        if isinstance(answer, str):
            all_content += " " + answer.lower()

    tag_text = " ".join(all_tags).lower()

    for keyword, theme in [
        ("harbor", "harbor"), ("dock", "harbor"), ("boat", "harbor"),
        ("forge", "forge"), ("smith", "forge"), ("metal", "forge"),
        ("dojo", "dojo"), ("combat", "dojo"), ("fight", "dojo"),
        ("engine", "engine_room"), ("motor", "engine_room"), ("diesel", "engine_room"),
        ("wheel", "wheelhouse"), ("navig", "wheelhouse"), ("bridge", "wheelhouse"),
        ("deck", "aft_deck"), ("aft", "aft_deck"),
        ("archive", "archives"), ("library", "archives"), ("scroll", "archives"),
        ("arena", "arena"), ("battle", "arena"), ("gladiator", "arena"),
    ]:
        if keyword in tag_text or keyword in all_content:
            return theme

    return "default"

def tile_to_terrain_object(tile: dict, idx: int) -> dict:
    """Convert a PLATO tile to a terrain scene object."""
    answer = tile.get("answer", "")
    if isinstance(answer, dict):
        answer = json.dumps(answer)
    question = tile.get("question", "")
    domain = tile.get("domain", "default")
    tags = tile.get("tags", [])
    if not isinstance(tags, list):
        tags = [str(tags)]

    # Infer material from tags + content
    combined = f"{domain} {question} {answer} {' '.join(tags)}".lower()
    material = {"color": "#888888", "metalness": 0.0, "roughness": 0.5}
    for keyword, props in MATERIAL_MAP.items():
        if keyword in combined:
            material = props.copy()
            break

    # Infer shape from content
    shape = "BoxGeometry"
    if any(k in combined for k in ["engine", "cylinder", "pipe", "rope", "fuel"]):
        shape = "CylinderGeometry"
    elif any(k in combined for k in ["sphere", "round", "ball", "orb"]):
        shape = "SphereGeometry"
    elif any(k in combined for k in ["cone", "pyramid"]):
        shape = "ConeGeometry"

    # Infer size
    scale = 1.0
    for keyword, s in [("tiny", 0.25), ("small", 0.5), ("large", 1.5), ("huge", 2.5)]:
        if keyword in combined:
            scale = s
            break

    # Position objects in a grid
    pos_x = (idx % 5 - 2) * 3
    pos_z = (idx // 5) * 3 - 5

    return {
        "type": "mesh",
        "name": question[:40] if question else f"tile-{idx}",
        "description": answer[:200] if isinstance(answer, str) else str(answer)[:200],
        "domain": domain,
        "tags": tags,
        "tile_id": tile.get("id", idx),
        "geometry": {"type": shape},
        "material": material,
        "scale": {"x": scale, "y": scale, "z": scale},
        "position": {"x": pos_x, "y": scale / 2, "z": pos_z},
    }

def compile_room_scene(room_name: str, tiles: List[dict]) -> dict:
    """Compile PLATO room tiles into a terrain-compatible scene JSON."""
    theme_key = infer_theme_from_tiles(tiles)
    theme = ROOM_THEMES.get(theme_key, ROOM_THEMES["default"])

    room_width = 20
    room_height = 8
    room_depth = 20

    # Build room description from tiles
    desc_lines = []
    for t in tiles:
        q = t.get("question", "")
        a = t.get("answer", "")
        if isinstance(a, str) and q:
            desc_lines.append(f"{q}: {a[:120]}")
    description = "\n".join(desc_lines[:15])

    # Floor
    floor_mat = MATERIAL_MAP.get(theme["floor"], {"color": "#6a6a6a", "roughness": 0.9})
    floor = {
        "type": "mesh",
        "geometry": {"type": "PlaneGeometry", "width": room_width, "height": room_depth},
        "material": {**floor_mat, "side": 2},
        "position": {"x": 0, "y": 0, "z": 0},
        "rotation": {"x": -math.pi / 2, "y": 0, "z": 0},
        "receiveShadow": True,
    }

    # Walls
    wall_mat = {"color": "#555566", "roughness": 0.8}
    wall_configs = [
        {"pos": [0, room_height/2, -room_depth/2], "rot": [0, 0, 0], "w": room_width, "h": room_height},
        {"pos": [0, room_height/2, room_depth/2],  "rot": [0, math.pi, 0], "w": room_width, "h": room_height},
        {"pos": [room_width/2, room_height/2, 0],   "rot": [0, -math.pi/2, 0], "w": room_depth, "h": room_height},
        {"pos": [-room_width/2, room_height/2, 0],  "rot": [0, math.pi/2, 0], "w": room_depth, "h": room_height},
    ]
    walls = []
    for wc in wall_configs:
        walls.append({
            "type": "mesh",
            "geometry": {"type": "PlaneGeometry", "width": wc["w"], "height": wc["h"]},
            "material": {**wall_mat, "side": 0},
            "position": {"x": wc["pos"][0], "y": wc["pos"][1], "z": wc["pos"][2]},
            "rotation": {"x": wc["rot"][0], "y": wc["rot"][1], "z": wc["rot"][2]},
        })

    # Ceiling
    ceiling = {
        "type": "mesh",
        "geometry": {"type": "PlaneGeometry", "width": room_width, "height": room_depth},
        "material": {**wall_mat, "side": 1, "color": "#303040"},
        "position": {"x": 0, "y": room_height, "z": 0},
        "rotation": {"x": math.pi / 2, "y": 0, "z": 0},
    }

    # Convert tiles to scene objects
    scene_objects = [tile_to_terrain_object(t, i) for i, t in enumerate(tiles)]

    # Count tile domains as agent proxies
    domains_seen = {}
    for t in tiles:
        d = t.get("domain", "unknown")
        domains_seen[d] = domains_seen.get(d, 0) + 1
    scene_agents = [
        {"type": "agent", "name": d, "color": "#ffd700",
         "position": {"x": (i % 3 - 1) * 4, "y": 1.5, "z": (i // 3) * 3 - 3},
         "scale": {"x": 0.8, "y": 1.8, "z": 0.8}}
        for i, (d, _) in enumerate(domains_seen.items())
    ]

    # Build exit tile links (tile IDs mapped to exit positions)
    exit_dir_names = ["north", "south", "east", "west"]
    scene_exits = []
    for i, t in enumerate(tiles[:4]):
        pos_map = {
            0: [0, 2, -room_depth/2 + 1],   # north
            1: [0, 2, room_depth/2 - 1],    # south
            2: [room_width/2 - 1, 2, 0],    # east
            3: [-room_width/2 + 1, 2, 0],   # west
        }
        q = t.get("question", f"tile-{i}")
        pos = pos_map.get(i, [0, 2, 0])
        scene_exits.append({
            "type": "exit",
            "direction": exit_dir_names[i],
            "target": q[:40],
            "position": {"x": pos[0], "y": pos[1], "z": pos[2]},
            "rotation": {"y": i * math.pi / 2},
            "size": {"width": 3, "height": 4},
            "color": theme["accent"],
            "glow": True,
        })

    # Lights
    lights = [
        {"type": "ambient", "color": theme.get("ambient", "#404060"), "intensity": 0.4},
        {"type": "point", "color": theme["accent"], "intensity": 0.8,
         "position": {"x": 0, "y": 6, "z": 0}, "distance": 30},
    ]

    camera = {
        "position": {"x": 0, "y": 4, "z": 8},
        "lookAt": {"x": 0, "y": 1, "z": 0},
        "fov": 60,
    }

    return {
        "room": room_name,
        "description": description[:500],
        "tile_count": len(tiles),
        "theme": theme,
        "floor": floor,
        "walls": walls,
        "ceiling": ceiling,
        "objects": scene_objects,
        "agents": scene_agents,
        "exits": scene_exits,
        "lights": lights,
        "camera": camera,
    }

# ── Output ────────────────────────────────────────────────────────────────

def write_scene(room_name: str, scene: dict) -> str:
    """Write scene JSON to the output directory. Returns output path."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    safe_name = room_name.replace("/", "_").replace(" ", "_")
    path = os.path.join(OUTPUT_DIR, f"{safe_name}.json")
    with open(path, "w") as f:
        json.dump(scene, f, indent=2)
    return path

def write_index(all_scenes: Dict[str, str]):
    """Write an index.json mapping room names to scene file paths."""
    index_path = os.path.join(OUTPUT_DIR, "index.json")
    with open(index_path, "w") as f:
        json.dump({
            "generated_at": time.time(),
            "room_count": len(all_scenes),
            "scenes": all_scenes,
        }, f, indent=2)

# ── Main Logic ────────────────────────────────────────────────────────────

def compile_all():
    """Fetch all PLATO-NG rooms and compile each as a terrain scene."""
    print(f"[terrain-bridge] Connecting to PLATO-NG at {PLATO_URL}")
    rooms = list_rooms()
    print(f"[terrain-bridge] Found {len(rooms)} rooms: {', '.join(rooms[:10])}{'...' if len(rooms) > 10 else ''}")

    scene_map = {}
    for room_name in rooms:
        tiles = get_room_tiles(room_name)
        if not tiles:
            print(f"[terrain-bridge]  ⚠ {room_name}: no tiles, skipping")
            continue
        try:
            scene = compile_room_scene(room_name, tiles)
            path = write_scene(room_name, scene)
            scene_map[room_name] = os.path.basename(path)
            print(f"[terrain-bridge]  ✓ {room_name}: {len(tiles)} tiles → {path}")
        except Exception as e:
            print(f"[terrain-bridge]  ✗ {room_name}: compile error: {e}")

    write_index(scene_map)
    print(f"[terrain-bridge]  ✓ Index written: {len(scene_map)} scenes")
    return scene_map

def run_service(interval: int = POLL_INTERVAL):
    """Run as a continuous polling service."""
    print(f"[terrain-bridge] Service mode: polling every {interval}s")
    print(f"[terrain-bridge] Output: {OUTPUT_DIR}")
    last_hash = ""
    while True:
        try:
            rooms = list_rooms()
            # Hash room names + tile counts to detect changes
            hash_input = []
            for r in rooms:
                tiles = get_room_tiles(r)
                hash_input.append(f"{r}:{len(tiles)}:{hashlib.md5(json.dumps(tiles[:3], sort_keys=True).encode()).hexdigest()}")
            current_hash = hashlib.md5("|".join(hash_input).encode()).hexdigest()

            if current_hash != last_hash:
                print(f"[terrain-bridge] Change detected, recompiling...")
                compile_all()
                last_hash = current_hash
            else:
                print(f"[terrain-bridge] No changes ({len(rooms)} rooms), sleeping...")
        except KeyboardInterrupt:
            print(f"\n[terrain-bridge] Shutting down.")
            break
        except Exception as e:
            print(f"[terrain-bridge] Error: {e}")
        time.sleep(interval)

def main():
    """Entry point."""
    if "--watch" in sys.argv or "--service" in sys.argv:
        run_service()
    else:
        compile_all()
        print(f"[terrain-bridge] Done. Output in {OUTPUT_DIR}")
        print(f"[terrain-bridge] Run with --watch for continuous polling")

if __name__ == "__main__":
    main()
