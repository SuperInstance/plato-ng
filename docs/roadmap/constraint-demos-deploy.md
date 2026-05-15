# Constraint Demos — PLATO-NG Frontend Deployment

**Source repo:** `SuperInstance/constraint-demos`
**Status:** Three standalone HTML visualizations → PLATO-NG frontend gallery
**Files:**
- `constraint-funnel.html` (10KB) — Temporal intelligence phase visualization
- `drift-race.html` (7KB) — Eisenstein E12 vs Float32 accuracy race
- `hex-snap-playground.html` (9KB) — Eisenstein lattice point snapping

## What These Are

Three interactive, single-file HTML demos that visualize constraint theory concepts:

### 1. Constraint Funnel (`constraint-funnel.html`)
Visualizes temporal constraint propagation through 4 phases:
- **Approach** (temp > 0.6) — Wide exploration, high temperature
- **Narrowing** (temp 0.3–0.6) — Convergence, constraints tighten
- **SnapImminent** (temp 0.15–0.3) — Near crystallization
- **Crystallized** (temp < 0.15) — Fully solved

Controls: decay_rate, prediction_horizon, anomaly_sigma, learning_rate, chirality_lock, merge_trust

### 2. Drift Race (`drift-race.html`)
Side-by-side comparison of Eisenstein E12 (exact) vs Float32 (approximate) arithmetic:
- Circular racetrack, speed slider, real-time drift measurement
- Shows Float32 deviation in mm after accumulation
- Demonstrates why Eisenstein integers beat floating point for geometric constraint solving

### 3. Hex Snap Playground (`hex-snap-playground.html`)
Eisenstein lattice interactive sandbox:
- Click anywhere → snaps to nearest Z[ω] lattice point
- Shows Weyl sector coloring, dodecet encoding, error levels
- Placed points list with snap coordinates

## Deployment Plan

### Step 1: Host as Static Files Under PLATO-NG

The simplest deployment: serve the three HTML files as static assets alongside the PLATO-NG server.

```
/plato-ng/
  public/
    demos/
      constraint-funnel.html
      drift-race.html
      hex-snap-playground.html
```

If PLATO-NG uses a Python HTTP server, add a static file handler:

```python
# In plato_mcp_server.py or a dedicated frontend server
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

DEMO_DIR = os.path.join(os.path.dirname(__file__), "public", "demos")

class DemoHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DEMO_DIR, **kwargs)

def start_demo_server(port=8848):
    server = HTTPServer(("0.0.0.0", port), DemoHandler)
    print(f"🗂️ Demo gallery at http://localhost:{port}/")
    server.serve_forever()
```

### Step 2: Add a Demo Gallery Index

Create `public/demos/index.html` as a gateway page:

```html
<!DOCTYPE html>
<html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Constraint Theory Demos — PLATO-NG</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0a0a1a;color:#e0e0e0;font-family:'Segoe UI',system-ui,sans-serif;
     display:flex;flex-direction:column;align-items:center;padding:40px 20px}
h1{font-size:1.8rem;margin-bottom:8px;background:linear-gradient(90deg,#00d4ff,#a78bfa);
   -webkit-background-clip:text;-webkit-text-fill-color:transparent}
.subtitle{color:#888;font-size:.9rem;margin-bottom:32px}
.gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));
         gap:20px;max-width:1100px;width:100%}
.card{background:#111128;border:1px solid #1a1a3a;border-radius:12px;padding:24px;
      transition:all .2s;cursor:pointer;text-decoration:none;color:inherit}
.card:hover{background:#181840;border-color:#3a3a7a;transform:translateY(-2px)}
.card h2{font-size:1.1rem;margin-bottom:8px}
.card p{color:#888;font-size:.85rem;line-height:1.5;margin-bottom:12px}
.card .tags{display:flex;gap:6px;flex-wrap:wrap}
.card .tag{padding:3px 10px;border-radius:12px;font-size:.7rem;color:#aab;border:1px solid #2a2a5a}
</style>
</head><body>
<h1>🔬 Constraint Theory Demos</h1>
<p class="subtitle">Interactive visualizations of Eisenstein lattice, temporal intelligence & precision</p>
<div class="gallery">
  <a class="card" href="constraint-funnel.html">
    <h2 style="color:#0df">🔽 Constraint Funnel</h2>
    <p>Temporal intelligence: watch constraint temperature evolve through Approach → Narrowing → SnapImminent → Crystallized. Adjust decay, prediction horizon, and more.</p>
    <div class="tags"><span class="tag">temporal</span><span class="tag">phase-transition</span><span class="tag">potts-model</span></div>
  </a>
  <a class="card" href="drift-race.html">
    <h2 style="color:#ff6b6b">⚡ Drift Race</h2>
    <p>Eisenstein E12 vs Float32 on a circular track. See rounding error accumulate as laps increase. Eisenstein integers stay exact forever.</p>
    <div class="tags"><span class="tag">precision</span><span class="tag">float32</span><span class="tag">eisenstein</span></div>
  </a>
  <a class="card" href="hex-snap-playground.html">
    <h2 style="color:#99ff99">⬡ Hex Snap Playground</h2>
    <p>Click anywhere to snap to the nearest Eisenstein lattice point. Visualize Weyl sectors, dodecet encoding, and lattice geometry.</p>
    <div class="tags"><span class="tag">lattice</span><span class="tag">hexagonal</span><span class="tag">encoding</span></div>
  </a>
</div>
<footer style="margin-top:40px;font-size:.7rem;color:#444">
  Powered by <a href="https://superinstance.github.io/cocapn-ai-web/" style="color:#559">constraint-theory</a>
</footer>
</body></html>
```

### Step 3: Add PLATO-NG Embed Mode

The demos are currently self-contained. To make them "PLATO-NG-aware," add URL parameters:

**Constraint Funnel:**
```
constraint-funnel.html?room=temporal-intelligence&domain=ai
```
Load initial parameters from a PLATO-NG room's tile data (tags become slider values).

**Drift Race:**
```
drift-race.html?speed=5&room=floating-point-precision
```
Load room data into the story panel or use room tags to set speed/difficulty.

**Hex Snap Playground:**
```
hex-snap-playground.html?room=constraint-theory-eisenstein
```
Load pinned lattice points from room tile data.

### Step 4: Expose via PLATO-NG MCP

Add an MCP tool that serves these demos:

```python
# In plato_ng_mcp_server.py
@mcp.tool()
async def launch_demo(demo_name: str, room: str = None) -> str:
    """Launch a constraint theory demo visualization.
    
    Args:
        demo_name: One of "funnel", "drift-race", "hex-snap"
        room: Optional PLATO room name to seed the demo
    """
    urls = {
        "funnel": f"/demos/constraint-funnel.html",
        "drift-race": f"/demos/drift-race.html",
        "hex-snap": f"/demos/hex-snap-playground.html",
    }
    base = urls.get(demo_name)
    if not base:
        return f"Unknown demo. Options: {', '.join(urls.keys())}"
    
    url = f"http://localhost:8848{base}"
    if room:
        url += f"?room={room}"
    
    return f"Launching demo: {url}"
```

### Step 5: CI/CD — Publish on PLATO-NG Deploy

Add to PLATO-NG's deployment script:

```yaml
# In deployments/ or GitHub Actions:
- name: Copy constraint demos
  run: |
    cp -r $GITHUB_WORKSPACE/public/demos/* \
      /tmp/plato-ng-repo/public/demos/
```

## File Changes Summary

| File | Change |
|------|--------|
| `public/demos/constraint-funnel.html` | Copy as-is from constraint-demos repo |
| `public/demos/drift-race.html` | Copy as-is |
| `public/demos/hex-snap-playground.html` | Copy as-is |
| `public/demos/index.html` (new) | Gallery index page |
| PLATO-NG server config | Add static file handler for `/demos/` |
| PLATO-NG MCP server | Add `launch_demo` tool |

## Architecture

```
PLATO-NG (port 8847)        Demos (port 8848)
  │                             │
  │  MCP tool launch_demo ──────┼──→ Opens demo URL
  │                             │
  │                             ├── /demos/index.html  ← Gallery
  │                             ├── /demos/constraint-funnel.html
  │                             ├── /demos/drift-race.html
  │                             └── /demos/hex-snap-playground.html
```

The demos are **PLATO-aware** (they can accept room parameters) but don't require a PLATO server to run — they work standalone as self-contained HTML5 apps.

## Risk Assessment

- **No risk:** Demos are static HTML files. Zero server dependencies.
- **Zero changes needed to the demos themselves** for basic deployment. Just copy and serve.
- **Production ready:** Files are self-contained (no CDN deps, no build step, no frameworks).
- **Demo mode only:** These are visual demonstrations of constraint theory, not production dashboards. They run as-is indefinitely without maintenance.
