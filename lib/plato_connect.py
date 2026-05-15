"""Universal PLATO connectivity check.
Tests all possible PLATO endpoint combinations and returns the working config.

Usage:
    from plato_connect import get_plato_config
    url, key, ctx = get_plato_config()
    # now use url/key/ctx for all subsequent calls

Or quick test:
    python3 plato_connect.py
"""

import json, urllib.request, ssl, os
from typing import Optional

DEFAULT_KEY = "plato-audit-key-2026"

# Probe paths — try /status first (lightweight), fall back to /submit
PROBE_PATHS = ["/status", "/submit", "/room/_default/history"]


def _make_ssl_ctx(insecure: bool = True):
    """Create SSL context. insecure=True skips cert verification."""
    ctx = ssl.create_default_context()
    if insecure:
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    return ctx


def _try_config(url: str, key: str, use_tls: bool) -> Optional[tuple]:
    """Try one PLATO config. Returns (url, key, ctx) if it works, else None."""
    ctx = _make_ssl_ctx(insecure=True) if use_tls else None
    
    for path in PROBE_PATHS:
        try:
            headers = {"Content-Type": "application/json"}
            if key:
                headers["Authorization"] = f"Bearer {key}"
            req = urllib.request.Request(f"{url}{path}", headers=headers)
            kwargs = {"timeout": 5}
            if ctx:
                kwargs["context"] = ctx
            urllib.request.urlopen(req, **kwargs).read()
            return (url, key, ctx)
        except urllib.error.HTTPError as e:
            # 4xx means the endpoint EXISTS but auth/path is wrong — that's a valid config
            # 403/401 on /status or /submit is fine, server is reachable
            if e.code in (400, 401, 403, 404, 405):
                return (url, key, ctx)
        except Exception:
            continue
    
    return None


def get_plato_config(
    env_url: Optional[str] = None,
    env_key: Optional[str] = None,
) -> tuple:
    """
    Probe all plausible PLATO endpoints. Returns (url, api_key, ssl_context).

    Resolution order:
    1. Try HTTPS with TLS skip + Bearer auth
    2. Try HTTP without auth
    3. Try HTTPS with empty auth
    4. Fallback: best guess with env overrides
    """
    url = env_url or os.environ.get("PLATO_URL", "")
    key = env_key or os.environ.get("PLATO_API_KEY", "")

    candidates = [
        # 1. Explicit configs from env
        (url, key, url.startswith("https")) if url else None,
        # 2. HTTPS with TLS skip + Bearer auth
        ("https://localhost:8847", key or DEFAULT_KEY, True),
        ("https://localhost:8847", key or "", True),
        # 3. HTTP without auth
        ("http://localhost:8847", "", False),
        ("http://localhost:8847", key or DEFAULT_KEY, False),
        # 4. HTTPS without auth (some servers don't require it)
        ("https://localhost:8847", "", True),
        # 5. Try port 8835 (legacy)
        ("http://localhost:8835", "", False),
        ("https://localhost:8835", key or DEFAULT_KEY, True),
        # 6. Try Docker hostname
        ("http://plato:8847", "", False),
        ("https://plato:8847", key or DEFAULT_KEY, True),
    ]

    # Remove None entries
    candidates = [c for c in candidates if c is not None]
    # Deduplicate
    seen = set()
    unique = []
    for c in candidates:
        sig = (c[0], c[1])
        if sig not in seen:
            seen.add(sig)
            unique.append(c)
    candidates = unique

    for url, key, use_tls in candidates:
        result = _try_config(url, key, use_tls)
        if result:
            return result

    # Nothing worked — return env defaults anyway so callers get a sensible error
    ssl_ctx = _make_ssl_ctx(insecure=True) if url.startswith("https") else None
    return (url, key, ssl_ctx)


def print_report():
    """Print a human-readable PLATO connectivity report."""
    url, key, ctx = get_plato_config()
    tls = "Yes (insecure)" if ctx and getattr(ctx, "verify_mode", None) is not None else \
          "Yes (strict)" if ctx else "No"
    key_disp = key[:8] + "..." if len(key) > 8 else "(empty)"
    print(f"PLATO Connectivity Report")
    print(f"  Working URL: {url}")
    print(f"  API Key:     {key_disp}")
    print(f"  TLS:         {tls}")
    print()

    # Quick status check
    try:
        headers = {"Content-Type": "application/json"}
        if key:
            headers["Authorization"] = f"Bearer {key}"
        req = urllib.request.Request(f"{url}/status", headers=headers)
        resp = json.loads(urllib.request.urlopen(req, timeout=5, context=ctx).read())
        print(f"  Server:      {resp.get('status', '?')}")
        print(f"  Version:     {resp.get('version', '?')}")
        if "gate_stats" in resp:
            print(f"  Gate stats:  {resp['gate_stats']}")
    except Exception as e:
        print(f"  Status err:  {e}")

    return (url, key, ctx)


if __name__ == "__main__":
    url, key, ctx = print_report()
