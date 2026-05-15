# researchers/program.md — Autonomous Research Program for AutoResearch Room

This program defines the research agenda for the autonomous research PLATO room.
The agent reads this file at startup and follows the NEVER STOP loop.
You (the human) edit this file to change research direction.

## Research Target

Currently: `core/gate_pipeline.py`

The target file should be a Python module in plato-ng that:
1. Has a measurable metric (γ+H via conservation law)
2. Can be modified without breaking imports
3. Is part of the PLATO room pipeline

## Current Research Agenda

Experiment suggestions (ordered by priority):

1. **Baseline**: Run gate_pipeline.py as-is, measure γ+H
2. **Tolerance tuning**: Adjust the 3σ window — does wider tolerance improve
   detection rate without increasing false positives?
3. **Anomaly enrichment**: Add a 5th anomaly type — does it improve classification?
4. **Batch optimization**: Can we check tiles in batches faster than individual checks?
5. **Conservative pruning**: Remove anomaly types, re-measure — does the gate still catch
   forged metadata? What about entropy cliffs?

## Evaluation

Each experiment runs for 5 minutes (configurable via TIME_BUDGET).
Metric: γ+H conservation check. Lower = better conservation.

| Change | Expected γ+H | Keep if |
|--------|-------------|---------|
| Architectural improvement | Lower | γ+H decreases >0.01 |
| Bug/no-op | Same | Reset |
| Regression | Higher | γ+H increases >0.01 = discard |

## NEVER STOP

The loop runs until the human interrupts you. If you run out of ideas,
read the wheel archaeology docs in /tmp/plato-ng-repo/docs/wheel/ for inspiration.
Every repo has forgotten gold waiting to be re-integrated.
