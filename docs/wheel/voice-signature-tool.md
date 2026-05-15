# voice-signature-tool — Zero-Dep Voice Signature Analyzer

**Repo #89 | May 9, 2026 | Domain: other**

## What It Is

A zero-dependency, single-file HTML tool (index.html) that analyzes any text against 10 anchor points to produce a 10-character voice signature — and recommends which AI model matches that voice. Analyzes opening strategy, reader relationship, negative space use, time relationship, math role, paragraph length, sentence fragments, metaphor density, parenthetical frequency, and closing strategy. Runs entirely client-side. Compares against 14 stored signatures across 6 model families: DeepSeek v4-flash (Oracle1), DeepSeek v4-pro, GLM-5.1, Seed-2.0-mini, Kimi K2.5, and Hermes-405B.

## Archaeological Significance

The **front door** to the casting-call ecosystem. The casting-call monorepo (Python anchor analyzer, signature database, evaluation toolkit) is powerful but requires Python, dependencies, and a command line. This tool puts the same analysis in any browser with zero friction. Its embedding of 14 signatures makes it a portable fingerprint database — the first time the fleet's voice taxonomy has been deployed as a standalone artifact. The recommendation output (temperature, prompt prefix, known warnings) transforms classification into actionable guidance.

## Rebirth

Evolve from single-file tool to embedded web component. Package as a `<voice-signature>` custom element that can be dropped into any SuperInstance page. Add a "diff" mode comparing two texts. Source signature data live from the casting-call API instead of embedding 14 static signatures. Add signature history so users can track how their model's voice drifts across versions. Deploy as a GitHub Pages site with a proper URL so it's bookmarkable and shareable.
