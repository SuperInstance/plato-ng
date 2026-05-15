# #40: purplepincher-org-pages — The Organization Front Door

**Repo:** https://github.com/SuperInstance/purplepincher-org-pages
**Date:** 2026-05-03
**Domain:** web / fleet presence

---

## Rebirth Assessment

This is the GitHub Pages site for purplepincher.org — the SuperInstance organization's public face. A connection portal: who we are, what the fleet builds, how to find the repos.

### Forgotten Gold

**1. The Fleet Knowledge Base.** The `wiki/` directory is a hidden gem — 10 pages of fleet documentation including:
- `applications.html` — fleet application overview
- `getting-started.html` — how to start exploring the fleet
- `glossary.html` — fleet terminology (37 defined terms)
- `history.html` — fleet timeline and evolution
- `proposals.html` — open RFCs and design proposals
- `research.html` — research notes and experiments
- `sites.html` — the 20+ domain constellation (cocapn.ai, fishinglog.ai, etc.)
- `technology.html` — tech stack documentation
- `vessels.html` — agent vessel registry

**2. The Paper Library.** Both `papers/` and `repos/papers/` contain original research papers: bootstrap-spark protocol, compiled agency, semantic compiler, constraint theory, shell model, tide-pool security, tier-1 flux. These are published thought pieces that define the fleet's intellectual foundation.

**3. The Visual Identity.** 8 logo versions (v1-v8, pp-01 through pp-06), brand assets, and a detailed community theme CSS. The brand evolution from wide portrait to simple badge is documented in the repo.

**4. Fleet Manifest.** `MANIFEST.md` — a comprehensive list of all fleet repos, services, and domains.

### Why This Matters

purplepincher.org is the fleet's public face. But the repo contains more than just a website — it's a wiki, a paper archive, a brand library, and a knowledge base. The hidden content (especially the wiki) is essential reading for new fleet members.

**Status: PUBLIC ARCHIVE.** Zero build step, static HTML/CSS, deploys on push. The fleet's permanent record.
