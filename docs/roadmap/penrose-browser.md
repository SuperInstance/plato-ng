# Penrose Browser — PLATO-NG Room Visualizer

**Source repo:** `SuperInstance/penrose-memory-palace-early-version`
**Status:** Archived prototype → PLATO-NG frontend
**File to port:** `index.html` (21,647 bytes, single-file HTML+CSS+JS)

## What It Does

Renders 20 PLATO knowledge tiles as aperiodic rhombi in a Penrose P3 tiling. Users can pan, zoom, search, click for detail panels, and see cross-reference connections drawn as lines between tile centers.

The visualization is built entirely client-side:
- Robinson Triangle deflation algorithm (6 iterations) generates ~10,000 rhombi
- 20 hardcoded `TILES` array provides id/name/domain/desc/tags/connections
- Connection edges drawn as cubic bezier curves between rhombus centers
- Search filters by name/tag/domain with highlight glow
- Tooltip + detail sidebar on click

## Migration Plan

### Step 1: Replace Hardcoded TILES with Live PLATO-NG Data

The current code has this at line ~150:

```javascript
const TILES = [
  {id: "constraint-theory-eisenstein", name: "Constraint Theory: Eisenstein Integers", ...},
  // ... 19 more hardcoded entries
];
```

**Replace with an async fetch from PLATO-NG:**

```javascript
let TILES = [];

async function loadPlatoTiles() {
  try {
    // Fetch room list from PLATO-NG (port 8847)
    const roomList = await fetch("https://localhost:8847/rooms")
      .then(r => r.json())
      .then(d => d.rooms || d || []);
    
    // Fetch each room's tile content
    const allTiles = [];
    for (const room of roomList.slice(0, 50)) {  // Limit to 50 rooms
      try {
        const roomData = await fetch(`https://localhost:8847/room/${room}`)
          .then(r => r.json());
        
        // Convert PLATO room/tile format → Penrose tile format
        allTiles.push({
          id: roomData.name || room,
          name: roomData.name || room,
          domain: roomData.domain || "knowledge",
          desc: roomData.description || roomData.tiles?.[0]?.answer || "",
          tags: roomData.tags || [],
          connections: roomData.connections || Object.keys(roomData.exits || {}),
        });
      } catch(e) { console.warn(`Skipping room ${room}:`, e); }
    }
    
    TILES = allTiles;
    assignTilePositions();  // Reassign Penrose indices
    drw();                  // Re-render
  } catch(e) {
    console.error("PLATO-NG unreachable:", e);
    TILES = FALLBACK_TILES;  // Show hardcoded demo tiles if server is down
  }
}
```

### Step 2: Add PLATO-NG URL Configuration

Add to the existing controls panel:

```html
<div class="plato-config" style="display:none">
  <input id="platoUrl" type="text" value="https://localhost:8847" placeholder="PLATO-NG URL">
  <button id="connectBtn">Connect</button>
</div>
```

Or use a URL parameter: `?plato=https://localhost:8847`

### Step 3: Tile ↔ Penrose Rhombus Assignment

Current: Uses golden-ratio modulo (`Math.floor(i * PHI) % RHO.length`) to spread 20 tiles across ~10k rhombi.

**New strategy:** 
- Fetch all rooms from PLATO-NG
- For N rooms, pick N rhombi using the same PHI-based spread
- If more rooms than rhombi (impossible at 6 iterations = ~10k), increase iterations

```javascript
function assignTilePositions() {
  const sorted = [...RHO]
    .map((r, i) => ({ idx: i, dist: r.cx*r.cx + r.cy*r.cy }))
    .sort((a, b) => a.dist - b.dist);
  
  for (let i = 0; i < TILES.length; i++) {
    const pos = Math.floor(i * PHI) % RHO.length;
    TILES[i].rIdx = sorted[pos].idx;
    TILES[i].color = DC[TILES[i].domain] || "#888888";
  }
}
```

### Step 4: Domain Color Mapping from PLATO-NG

Current: Maps hardcoded domains (math, systems, games, ai) to colors.

**New:** Infer domain from PLATO-NG room tags or metadata. Use a broader color palette:

```javascript
const DOMAIN_COLORS = [
  "#3b82f6", "#22c55e", "#f59e0b", "#a855f7",
  "#ef4444", "#06b6d4", "#f97316", "#84cc16",
];

function domainColor(room) {
  // Use tags or domain field from PLATO-NG
  const tag = room.tags?.[0] || "default";
  const idx = tag.split("").reduce((a, c) => a + c.charCodeAt(0), 0) % DOMAIN_COLORS.length;
  return DOMAIN_COLORS[idx];
}
```

### Step 5: Cross-Reference Connections from PLATO-NG Exits

Current: Uses hardcoded `connections` arrays.

**New:** Read `room.exits` from PLATO-NG (direction → room name mapping):

```javascript
async function buildConnectionGraph() {
  const drawn = new Set();
  const connectionLines = [];
  
  for (const tile of TILES) {
    const exits = tile.connections || [];  // Filled from roomData.connections or .exits
    for (const targetId of exits) {
      const key = [tile.id, targetId].sort().join("|");
      if (drawn.has(key)) continue;
      drawn.add(key);
      
      const target = TILES.find(t => t.id === targetId);
      if (!target) continue;
      
      connectionLines.push({
        from: tile.rIdx,
        to: target.rIdx,
        weight: 1,
      });
    }
  }
  
  return connectionLines;
}
```

### Step 6: Fallback Mode

If PLATO-NG is unreachable, show a demo mode with 20 hardcoded tiles from the original file:

```javascript
const FALLBACK_TILES = [
  {id: "constraint-theory-eisenstein", name: "Constraint Theory", domain: "math",
   desc: "Eisenstein integer constraint paradigm...",
   tags: ["constraint-sat"], connections: ["galois-foundations"]},
  // ... trimmed fallback set
];
```

### Step 7: Deploy as PLATO-NG Static Frontend

Add the ported file to the plato-ng repo:

```
/plato-ng/
  public/
    penrose-browser.html     ← Ported index.html
```

Serve via nginx/static server on port 8848, pointed at PLATO-NG API on 8847.

## File Changes Summary

| File | Change |
|------|--------|
| `index.html` → `penrose-browser.html` | Replace `const TILES = [...]` with `async loadPlatoTiles()` |
| `index.html` | Add PLATO-NG URL config (query param or input) |
| `index.html` | Add domain color inference from tags |
| `index.html` | Add connection graph builder from exits |
| `index.html` | Add fallback demo tileset |

## API Endpoints Used

- `GET /rooms` — list all rooms
- `GET /room/{name}` — get room details + tiles

Both already exist in the PLATO-NG ecosystem (verified via gh-dungeons and plato_client.py).

## Risk Assessment

- **Low risk:** All changes are in a single HTML file. The Penrose rendering algorithm is unchanged.
- **Graceful degradation:** Falls back to hardcoded demo tiles if PLATO-NG is offline.
- **Performance:** 50 room fetches × 1 request each = 50 HTTP requests on load. Consider batching or a `/all-rooms` endpoint for production.
