# Terrain Integration — MUD-to-3D via PLATO-NG

**Source repo:** `SuperInstance/terrain`
**Status:** Standalone MUD-to-Three.js compiler → PLATO-NG visualization layer
**Key files:** `terrain_core.py` (29KB), `terrain.html` (6KB), `rooms.mud` (8KB)

## What It Does

Converts text MUD room descriptions into Three.js 3D scenes. The pipeline:

1. Parse `rooms.mud` (text format) into `RoomDef` + `ObjectDef` data classes
2. Compile each room into a `CompiledScene` dict (Three.js-ready JSON)
3. Serve via HTTP on port 4072: `/scene/{room_name}`, `/rooms`, `/all`
4. Render in browser via Three.js (`terrain.html`)

The material inference engine maps description keywords to PBR properties:
- "metal", "steel" → metallic PBR
- "wood", "plank" → wood textures  
- "glow", "neon" → emissive materials

Currently reads from the static `rooms.mud` file shipped with the repo.

## Migration Plan

### Step 1: Swap Data Source from MUD File to PLATO-NG API

**Current:** `TerrainCore.__init__` loads `rooms.mud`:

```python
class TerrainCore:
    def __init__(self, mud_file: str = None, objects_file: str = None):
        self.rooms = []
        self.objects = {}
        self.room_map = {}
        if mud_file:
            self.load_mud(mud_file, objects_file)
```

**Target:** Add a PLATO-NG data source that fetches rooms from the API instead:

```python
class TerrainCore:
    def __init__(self, mud_file: str = None, objects_file: str = None, 
                 plato_url: str = None):
        self.rooms = []
        self.objects = {}
        self.room_map = {}
        self.plato_url = plato_url
        
        if mud_file:
            self.load_mud(mud_file, objects_file)
        elif plato_url:
            self.load_from_plato(plato_url)
    
    def load_from_plato(self, plato_url: str):
        """Fetch rooms from PLATO-NG and convert to RoomDefs."""
        import urllib.request, json, ssl
        
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        
        base = plato_url.rstrip("/")
        
        # Fetch room list
        resp = json.loads(
            urllib.request.urlopen(f"{base}/rooms", timeout=10, context=ctx).read()
        )
        room_names = resp.get("rooms", resp) if isinstance(resp, dict) else resp
        
        for name in room_names:
            try:
                room_data = json.loads(
                    urllib.request.urlopen(f"{base}/room/{name}", timeout=10, context=ctx).read()
                )
                # Convert PLATO room → RoomDef
                room = RoomDef(
                    name=room_data.get("name", name),
                    description=room_data.get("description", ""),
                    exits=room_data.get("exits", {}),
                    objects=[t.get("id") or f"tile_{t.get('x',0)}_{t.get('y',0)}" 
                             for t in room_data.get("tiles", [])],
                    occupants=room_data.get("agents", []),
                    theme=room_data.get("theme", "default"),
                )
                self.rooms.append(room)
                self.room_map[room.name] = room
                
                # Convert tiles → ObjectDef (props in the 3D scene)
                for tile in room_data.get("tiles", []):
                    obj_def = ObjectDef(
                        name=tile.get("id", f"tile_{tile.get('x',0)}"),
                        obj_type="prop",
                        shape="box",
                        color="#8899aa",
                        size="small",
                        description=tile.get("answer", "Knowledge tile"),
                    )
                    self.objects[obj_def.name] = obj_def
                    
            except Exception as e:
                print(f"  [terrain] Skipping room '{name}': {e}")
        
        print(f"Loaded {len(self.rooms)} rooms, {len(self.objects)} objects from PLATO-NG")
```

### Step 2: Add PLATO-NG URL Configuration to Server

Modify the HTTP server to accept a `--plato-url` flag:

```python
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] not in ('--server', 'server'):
        main()
    else:
        import http.server
        
        PORT = 4072
        MUD_FILE = os.path.join(os.path.dirname(__file__), "rooms.mud")
        PLATO_URL = os.environ.get("PLATO_URL", "https://localhost:8847")
        
        class TerrainCoreHandler(http.server.BaseHTTPRequestHandler):
            # Try PLATO-NG first, fall back to MUD file
            compiler = TerrainCore(
                plato_url=PLATO_URL,
                mud_file=MUD_FILE if os.path.exists(MUD_FILE) else None
            )
```

### Step 3: Update terrain.html Frontend Endpoints

The frontend (`terrain.html`) currently uses:

```javascript
// Current endpoint paths
fetch(`/api/scene/${roomName}`)     // → served by terrain.py's HTTP server
fetch('/api/room_list')              // → served by terrain.py's HTTP server
```

**Change to hit terrain_core.py's server on port 4072:**

```javascript
// After migration: direct terrain_core API
async function loadScene(roomName) {
  const r = await fetch(`http://localhost:4072/scene/${roomName}`).then(r => r.json());
  scene = r;
}

async function loadRooms() {
  const r = await fetch('http://localhost:4072/rooms').then(r => r.json());
  rooms = r.rooms || [];
}
```

### Step 4: Bridge Mode — PLATO-NG → Terrain API

For PLATO-NG integration, add a proxy endpoint to terrain_core:

```python
elif p == "/plato-rooms":
    """Fetch room list from PLATO-NG and compile all scenes."""
    scenes = {}
    for room_name in self.compiler.room_map:
        scene = self.compiler.compile(room_name)
        if scene:
            scenes[room_name] = scene
    self._json({"rooms": scenes})
```

And add a `/room/{name}` endpoint that returns PLATO-NG-compatible room data:

```python
elif p.startswith("/room/"):
    room_name = p.split("/room/")[1]
    room = self.compiler.get_room(room_name)
    if room:
        self._json({
            "name": room.name,
            "description": room.description,
            "exits": room.exits,
            "objects": room.objects,
            "agents": room.occupants,
        })
    else:
        self._json({"error": "room not found"}, 404)
```

### Step 5: File Restructuring (Optional)

Consider moving the terrain server into the PLATO-NG repo:

```
/plato-ng/
  services/
    terrain_server.py       ← terrain_core.py (PLATO-NG-enabled)
  public/
    terrain/                 ← terrain.html + Three.js assets
```

Or keep it standalone and add a proxy route in PLATO-NG's MCP server:

```python
# In plato_mcp_server.py or a dedicated router
@router.route("/api/terrain/scene/<room_name>")
def terrain_scene(room_name):
    resp = requests.get(f"http://localhost:4072/scene/{room_name}")
    return resp.json()
```

## Exact Endpoint Changes

| Current | After Migration |
|---------|----------------|
| Reads `rooms.mud` from disk | Reads rooms from `PLATO_URL/rooms` + `PLATO_URL/room/{name}` |
| Static 5-room demo set | Dynamic: any PLATO-NG room becomes a 3D scene |
| No exit-graph integration | Exits from PLATO-NG rooms mapped to 3D doorway positions |
| Object prototypes from `rooms.mud` | Object prototypes from PLATO tiles (question/answer → props) |
| Port 4072 | Port 4072 (same, just data source changes) |

## PLATO-NG Room → 3D Scene Mapping

| PLATO-NG Field | Terrain Scene Mapping |
|----------------|----------------------|
| `room.name` | Room label in HUD, filename for scene JSON |
| `room.description` | Material inference (keyword scan for metal/wood/stone) + story panel |
| `room.exits` | Doorway positions with directional glow |
| `room.tiles[].question` | Object name / label |
| `room.tiles[].answer` | Object description / story text |
| `room.tiles[].tags` | Object material hints |
| `room.agents` | NPC figures at table positions |

## Risk Assessment

- **Low risk:** Changes are isolated to `TerrainCore.__init__` and the server main block.
- **Backward compatible:** Falls back to MUD file if `plato_url` is None.
- **Performance:** Fetches all rooms on startup. For large PLATO-NG instances (>100 rooms), add lazy loading per room.
- **SSL:** PLATO-NG uses HTTPS with self-signed cert. The Python code must use `ssl.CERT_NONE` context.
