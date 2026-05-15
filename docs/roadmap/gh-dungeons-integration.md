# gh-dungeons Integration — PLATO Rooms as Roguelike Levels

**Source repo:** `SuperInstance/gh-dungeons`
**Status:** Already has PLATO bridge mode → Tune lifecycle mapping + difficulty scaling
**Key files:** `main.go`, `game/plato_source.go`, `game/dungeon.go`, `game/entity.go`, `game/monster.go`

## What It Already Has

gh-dungeons already connects to PLATO via `--plato-url`:

```bash
gh dungeons --plato-url http://localhost:8847 --plato-room oracle1
```

The PLATO bridge (`plato_source.go`):
1. Fetches `GET /rooms` → room name list
2. Fetches `GET /room/{name}` → room data with tiles
3. Converts tiles → `CodeFile` (room name = path, Q&A = lines)
4. Computes dungeon seed from room metadata

The existing mapping:

| PLATO Concept | Dungeon Equivalent |
|--------------|-------------------|
| Room | Dungeon Level |
| Tile | Monster / Item |
| Tile Question | Item Description |
| Tile Answer | Monster Name / Loot |
| Room Name | Level Seed |

## Migration Plan

### Step 1: Upgrade PLATO-NG API Endpoint (SSL Support)

The current bridge uses plain HTTP. PLATO-NG uses HTTPS with self-signed certs.

**In `plato_source.go`:**

```go
// Add insecure SSL transport for self-signed PLATO-NG certs
func insecureClient() *http.Client {
    tr := &http.Transport{
        TLSClientConfig: &tls.Config{InsecureSkipVerify: true},
    }
    return &http.Client{
        Timeout: 10 * time.Second,
        Transport: tr,
    }
}
```

Replace all `&http.Client{Timeout: ...}` with `insecureClient()`.

Also add `https://localhost:8847` as the default PLATO-NG URL:

```go
var DefaultPlatoURL = "https://localhost:8847"
```

### Step 2: Tile Lifecycle → Difficulty Scaling

The current bridge uses tile count for difficulty. Upgrade to use PLATO's tile lifecycle:

| Tile State | Dungeon Effect |
|-----------|---------------|
| Active tile | Monster appears, gives XP on defeat |
| Superseded tile | Trapped chest (1-3 damage) or puzzle |
| Retracted tile | Empty room / safe zone |

**In `plato_source.go`, add lifecycle-aware monster generation:**

```go
type TileLifecycle string
const (
    TileActive    TileLifecycle = "active"
    TileSuperseded TileLifecycle = "superseded" 
    TileRetracted  TileLifecycle = "retracted"
)

type PLATOTile struct {
    ID        string        `json:"id"`
    X         int           `json:"x"`
    Y         int           `json:"y"`
    Question  string        `json:"question"`
    Answer    string        `json:"answer"`
    Lifecycle TileLifecycle `json:"lifecycle,omitempty"`
}

// Map lifecycle to difficulty
func tileToDifficulty(tile PLATOTile) int {
    switch tile.Lifecycle {
    case TileSuperseded:
        return 2  // Superseded tiles spawn traps + tough enemies
    case TileActive:
        return 1  // Active tiles spawn standard enemies
    case TileRetracted:
        return 0  // Retracted tiles are empty
    default:
        return 1
    }
}
```

### Step 3: Room Tags → Dungeon Themes

Map PLATO room tags to dungeon visual themes:

```go
var tagThemes = map[string]string{
    "math":      "blue_labyrinth",      // Geometric patterns, blue lighting
    "systems":   "green_data_center",   // Server racks, green neon
    "games":     "amber_tavern",        // Warm-lit rooms with loot
    "ai":        "purple_void",         // Abstract space, floating platforms
    "knowledge": "library_stacks",      // Bookshelves as walls
}

func roomThemeFromTags(room PLATORoom) string {
    // Use first matching tag's theme
    for _, tile := range room.Tiles {
        for tag := range tileTags(tile) {
            if theme, ok := tagThemes[tag]; ok {
                return theme
            }
        }
    }
    return "default"
}
```

### Step 4: Add PLATO-NG Config File

Create `game/config.go` for persistent PLATO-NG connection settings:

```go
type PlatoNGConfig struct {
    URL        string `json:"url"`
    RoomFilter string `json:"room_filter,omitempty"` // Regex to filter rooms
    APIKey     string `json:"api_key,omitempty"`
    
    // Difficulty tuning
    DifficultyScale float64 `json:"difficulty_scale,omitempty"` // 0.5-3.0
    MaxLevels       int     `json:"max_levels,omitempty"`       // Override 5-level default
    
    // Lifecycle scoring
    ActiveWeight      float64 `json:"active_weight,omitempty"`     // default 1.0
    SupersededWeight  float64 `json:"superseded_weight,omitempty"` // default 2.0
    RetractedWeight   float64 `json:"retracted_weight,omitempty"`  // default 0.0
}

func LoadConfig(path string) (*PlatoNGConfig, error) {
    data, err := os.ReadFile(path)
    if err != nil {
        // Return defaults
        return &PlatoNGConfig{
            URL:              DefaultPlatoURL,
            DifficultyScale:  1.0,
            MaxLevels:        5,
            ActiveWeight:     1.0,
            SupersededWeight: 2.0,
            RetractedWeight:  0.0,
        }, nil
    }
    var cfg PlatoNGConfig
    err = json.Unmarshal(data, &cfg)
    if err != nil {
        return nil, err
    }
    return &cfg, nil
}
```

### Step 5: Integration as PLATO-NG Game Room

Register gh-dungeons as a PLATO-NG game room that:

1. **OBSERVE:** Watches a specific PLATO room for `!dungeon` commands
2. **THINK:** Parses command → room name / seed
3. **TOOL:** Generates dungeon level from the specified room
4. **LOOP:** Writes results (score, death, completion) back to PLATO

```python
# In plato-ng/services/game_rooms.py or similar:
# PLATO-NG-side launcher for gh-dungeons
import subprocess, shlex

def run_dungeon(room_name=None):
    cmd = ["gh", "dungeons", "--plato-url", "https://localhost:8847"]
    if room_name:
        cmd += ["--plato-room", room_name]
    # Launches in player's terminal via SSH or tmux
    return subprocess.run(cmd, capture_output=True, text=True).stdout
```

### Step 6: Difficulty Scaling Formula

Replace simple `len(room.Tiles)` with a lifecycle-aware formula:

```go
func ComputeDifficulty(room PLATORoom, config *PlatoNGConfig) int {
    score := 0
    for _, tile := range room.Tiles {
        switch tile.Lifecycle {
        case "active":
            score += int(config.ActiveWeight * 10)
        case "superseded":
            score += int(config.SupersededWeight * 15)
        case "retracted":
            score += int(config.RetractedWeight * 5)
        default:
            score += 10
        }
    }
    return int(float64(score) * config.DifficultyScale)
}

// Difficulty → enemies per floor mapping
func enemiesFromDifficulty(diff int) (bugs int, scopes int) {
    bugs = 3 + diff/20
    scopes = 1 + diff/50
    return
}
```

### Step 7: Result Reporting

After each dungeon run, report back to PLATO-NG:

```go
func ReportResult(client *http.Client, platoURL string, 
                  roomName string, score int, survived bool) {
    result := map[string]interface{}{
        "domain": "gh-dungeons",
        "question": fmt.Sprintf("dungeon:%s", roomName),
        "answer": fmt.Sprintf("Score: %d, Survived: %v", score, survived),
        "tags": []string{"game", "dungeon", "result"},
        "source": "gh-dungeons",
    }
    data, _ := json.Marshal(result)
    client.Post(platoURL+"/submit", "application/json", bytes.NewReader(data))
}
```

## File Changes Summary

| File | Change |
|------|--------|
| `game/plato_source.go` | Add `tls.Config{InsecureSkipVerify: true}` for PLATO-NG HTTPS |
| `game/plato_source.go` | Add `Lifecycle` field to `PLATOTile` struct |
| `game/plato_source.go` | Add `tileToDifficulty()` lifecycle-aware scoring |
| `game/config.go` (new) | `PlatoNGConfig` struct with URL, API key, difficulty tuning |
| `game/entity.go` | Add lifecycle-based monster spawning |
| `game/dungeon.go` | Add room tag → dungeon theme mapping |
| `main.go` | Add `--plato-config` flag for config file |
| PLATO-NG game room (new) | Runner/launcher to integrate with PLATO-NG commands |

## Risk Assessment

- **Very low risk:** gh-dungeons already works with PLATO. Changes are additive (config, lifecycle support).
- **HTTPS self-signed certs:** PLATO-NG uses self-signed SSL. The Go `net/http` client requires `InsecureSkipVerify`.
- **Backward compatible:** Existing `--plato-url http://...` continues to work. New features only activate when PLATO-NG returns `lifecycle` fields in tile data.
