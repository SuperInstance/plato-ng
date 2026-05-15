# PLATO Connectivity Fix

## Problem

All daemons in the plato-ng fleet hardcode `PLATO_URL` as `http://localhost:8847` instead of
`https://localhost:8847`. The PLATO room server runs on HTTPS with a self-signed TLS cert and
Bearer token auth (key: `plato-audit-key-2026`).

This means every daemon that doesn't read from `PLATO_URL` env var attempts plain HTTP against
an HTTPS-only server, gets a connection error or silent rejection, and silently fails to submit
tiles.

## Fix: What Changed

### New module: `lib/plato_connect.py`

A universal connectivity checker that probes all plausible PLATO endpoints and returns the
working configuration tuple `(url, api_key, ssl_context)`. Resolution order:

1. Env overrides (`PLATO_URL`, `PLATO_API_KEY`)
2. HTTPS + TLS skip + Bearer auth (`https://localhost:8847`)
3. HTTP without auth
4. HTTPS without auth
5. Legacy ports and hostnames

### Files with hardcoded `http://` (MUST FIX)

| File | Line | Current Value | Fix |
|---|---|---|---|
| `services/aider_room.py` | 21 | `PLATO = "http://localhost:8847"` | env var or import |
| `services/aiderseed_room.py` | 20 | `PLATO = "http://localhost:8847"` | env var or import |
| `services/autoresearch_room.py` | 20 | `PLATO = os.environ.get("PLATO_URL", "http://localhost:8847")` | change default to `https://` or use `plato_connect` |
| `services/fleet_discussion_room.py` | 24 | `PLATO = os.environ.get("PLATO_URL", "http://localhost:8847")` | change default to `https://` or use `plato_connect` |
| `services/crush_room.py` | 22 | `PLATO = "http://localhost:8847"` | env var or import |
| `services/conservation_monitor.py` | 12 | `PLATO = "http://localhost:8847"` | env var or import |
| `services/dungeon_bridge.py` | 28 | `PLATO_URL = os.environ.get("PLATO_URL", "http://localhost:8847")` | change default to `https://` |
| `services/governance.py` | 54 | `PLATO = "http://localhost:8847"` | env var or import |
| `services/llm_council_room.py` | 15 | `PLATO = os.environ.get("PLATO_URL", "http://localhost:8847")` | change default to `https://` |
| `services/memory.py` | 270 | `PLATO = "http://localhost:8847/submit"` | env var or import |
| `services/migration_pipeline.py` | 15 | `PLATO = "http://localhost:8847"` | env var or import |
| `services/n8n_bridge.py` | 507 | `base_url: str = "http://localhost:8847"` | change default to `https://` |
| `services/openhands_room.py` | 28 | `PLATO = "http://localhost:8847"` | env var or import |
| `services/plato_mcp_server.py` | 13 | `PLATO = os.environ.get("PLATO_URL", "http://localhost:8847")` | change default to `https://` |
| `services/plato_mud_bridge.py` | 4 | `PLATO = "http://localhost:8847"` | env var or import |
| `services/plato_mud_server.py` | 143 | `urllib.request.Request("http://localhost:8847/submit"` | use config |
| `services/plato_redis.py` | 10 | `PLATO = "http://localhost:8847"` | env var or import |
| `services/pubsub.py` | 16 | `PLATO = "http://localhost:8847"` | env var or import |
| `services/terrain_bridge.py` | 20 | `PLATO_URL = os.environ.get("PLATO_URL", "http://localhost:8847")` | change default to `https://` |
| `services/tripartite/__init__.py` | 25 | `PLATO = "http://localhost:8847"` | env var or import |
| `services/tripartite/memory_bridge.py` | 29 | `PLATO = "http://localhost:8847"` | env var or import |

**Already correct (used as reference):**
- `lib/plato_client.py` — defaults to `https://localhost:8847`, TLS skip, Bearer auth
- `services/oracle1_checkin.py` — defaults to `https://localhost:8847`, TLS skip, Bearer auth

### Exceptions that skipped HTTPS auth (per-file)
Only `plato_client.py` and `oracle1_checkin.py` correctly use `context=_get_ctx()` (TLS skip).
All other files either don't set auth headers or don't pass SSL context.

### Recommended approach

**Short-term:** Change all `http://localhost:8847` defaults to `https://localhost:8847` and
add Bearer auth + TLS skip to every file that makes PLATO requests.

**Long-term:** Migrate all daemons to `from lib.plato_client import submit, read_room, status`
which is the single source of truth for tile operations. This eliminates duplication entirely
and guarantees correct TLS+auth handling everywhere.

### Verification

- HTTPS+TLS+auth confirmed working: `curl -sk https://localhost:8847/status -H "Authorization: Bearer plato-audit-key-2026"`
- `lib/plato_connect.py` probes all endpoints and returns working config
- Test tile submitted via `plato_client.submit()` on correct endpoint
