# fleet-calibrator — Continuous Critical Angle Calibration Engine

**Repo #98 · Created 2026-05-15 · 5 files · Python**

## What It Does

This is the fleet's **continuous improvement engine**. It runs periodic probe suites against model APIs, measures accuracy, detects phase transitions, and emits calibration results as PLATO tiles. Designed to run autonomously — every 6 hours for fleet champions, on new model detection, or when accuracy anomalies trigger.

## Forgotten Gold

### 1. Hardcoded z.ai API Key
The primary security finding: `calibrator.py` line 63 contains a raw z.ai API key (`703f56774c324a76b8a283ce50b15744.tLKi6d9yeYza5Spg`). While other providers (DeepInfra, Groq) load keys from credential files in `~/.openclaw/workspace/.credentials/`, z.ai's key is hardcoded. **IMMEDIATE ACTION**: Extract to environment variable or .credentials file. This key is actively being used for calibrations.

### 2. Coefficient Familiarity Probes (F14 Finding)
`probes.py` contains the coefficient familiarity probe suite that was specifically designed to test seed-mini's coefficient blind spot (F14). The key insight: seed-mini scored 40/40 on coefficient probes regardless of coefficient structure — it has **no coefficient blind spot**. This is a critical capability difference between models.

### 3. Phase Transition Detection
The calibrator detects phase transitions by finding the **first failure in ordered sequences** (addition depth, multiplication depth). This is an archaeologically significant pattern: it shows earlier explorers (F1-F25) were mapping model capability boundaries by increasing difficulty until the model broke. The first-failure depth across domains is a single-number metric of model competence.

### 4. Status Classification System
Models are classified into four tiers based on accuracy:
- **CHAMPION** (≥85%) — deployable
- **CONTENDER** (≥70%) — promising, needs tuning
- **BACKUP** (≥50%) — usable with caution
- **UNRELIABLE** (<50%) — do not deploy

This creates a clear, programmatic deployment pipeline from calibration to production.

### 5. PLATO-Native Output
Every calibration run emits results as a tile directly to PLATO via `calibration-{model_name}` rooms. The system builds its own calibration history inside the fleet database — enabling longitudinal analysis of model drift over time.

## Call to Action

1. **Extract the hardcoded z.ai key** to environment variable `ZAI_KEY`. This is a security leak.
2. **Deploy as a cron service**: run `quick_calibrate` on all active fleet models every 6 hours.
3. **Build a dashboard** that tracks accuracy over time per model, detecting drift before it causes failures.
4. **Connect phase transition depth to routing decisions**: route simple tasks to lower-tier models, reserve champions for complex multi-step reasoning.
