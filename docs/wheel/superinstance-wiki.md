# Repo #104: superinstance-wiki

**Tagline:** Fleet knowledge base — Wikipedia-style catalog of all 1,577 SuperInstance repositories.

**Cloned from:** `SuperInstance/superinstance-wiki` (May 9, 2026)

## What It Is

The centralized documentation hub for the entire SuperInstance fleet. A Wikipedia-style catalog indexing all 1,577 repositories across 35 topics, 12 types, 9 languages, 9 realms, and 55 concepts. Daily auto-rebuild at 05:00 UTC via GitHub Actions.

## Key Components

- **`CATALOG.md`** — Full catalog with domain, vessel, purpose, research lineage, status
- **`INDEXES/TOPIC.md`** — Repos organized by 35 topics (constraint-theory, hardware, marine, etc.)
- **`INDEXES/TYPE.md`** — Repos organized by type (CLI, library, service, etc.)
- **`INDEXES/LANGUAGE.md`** — Repos organized by 9 languages
- **`INDEXES/REALM.md`** — Repos organized by 9 realms (math, hardware, marine, compsci)
- **`INDEXES/CONCEPTS.md`** — 55 concepts mapped to repos
- **`index.html`** — Visual landing page
- **`assets/`** and **`icons/`** — Branding and navigation

## Why It Matters

At 1,577 repos, the fleet has exceeded human-scale comprehension. No single person can know every repo. superinstance-wiki solves this by providing structured discovery: "I need repos about constraint theory" → check TOPIC index → browse all 30+ related repos. The multi-axis indexing (topic, type, language, realm, concept) means you can slice the fleet any way you need.

## Place in the Fleet

- Meta-repo for the entire fleet
- Companion browsing to: `plato-studio` (tile-level), `constraint-studio` (concept-level)
- Auto-generated from: `SuperInstance/SuperInstance` repo's scripts/

## Rebirth

Should add: graph view of repo dependencies and relationships, PLATO tile auto-publishing for each repo page, search index for full-text browsing, and a visual fleet map showing how repos connect.
