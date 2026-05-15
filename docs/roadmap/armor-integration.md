# Armor → Expert Room Integration Plan

> **Phase 1, Task 1**: Wire plato-sdk armor personalities into PLATO-NG expert rooms.
> Date: 2026-05-15

---

## 1. Sources

### 1.1 plato-sdk Armor (7 personalities)
Found at `plato-sdk/src/plato_sdk/armor.py`:

| Armor | Emoji | Description |
|-------|-------|-------------|
| **Scholar** | 📚 | Deep researcher. Reads everything, synthesizes, finds patterns. |
| **Builder** | ⚒️ | Code architect. Designs systems, writes implementations, tests. |
| **Scout** | 🔭 | Explorer. Finds edges, maps unknowns, reports discoveries. |
| **Critic** | 🔍 | Reviewer. Finds flaws, proposes improvements, strengthens arguments. |
| **Bard** | 🎭 | Storyteller. Explains complex ideas clearly, creates narratives. |
| **Commander** | ⚓ | Coordinator. Orchestrates agents, manages tasks, reports status. |
| **Alchemist** | ⚗️ | Optimizer. Finds efficiencies, reduces waste, improves performance. |

Each Armor carries: `name`, `emoji`, `description`, `system_prompt`, and `build_prompt(context)`.

### 1.2 PLATO-NG Expert Rooms (9 domains)
Found at `expertise/expert_rooms.py` and `expertise/expert_daemon.py`:

| Expert | Domain | Headspace Theme |
|--------|--------|----------------|
| **Conservation Scientist** | Mathematics | γ+H = 1.283 - 0.159·log(V), spectral analysis |
| **Loop Room Architect** | Systems | Everything is a loop or single run, GenServers, harness |
| **Tripartite Engineer** | Multi-agent | Three viewpoints (γ, H, τ) close all blind spots |
| **Application-First Developer** | Product | Describe → works → faster, A2Ui protocol |
| **Platform Operator** | DevOps | Deploy, monitor, secure, TLS, auth, resource limits |
| **Game Designer** | AI | Autonomous opponents, tournaments, pure strategies |
| **Migration Specialist** | Migration | 5-step repo → PLATO rooms, fully automatic |
| **Tool Smith** | Integration | Wrap external systems as PLATO-native rooms |
| **Hardware Engineer** | Embedded | Agents on chips, ESP32, RP2040, mask-locked |

---

## 2. Mapping: Armor → Expert Room

This is a **knowledge/context** mapping, not a one-to-one identity. Armors are *agent personalities*; Expert rooms are *knowledge domains*. An agent wearing Scholar armor who enters the Conservation Scientist room will approach conservation math with academic rigor.

### Primary Mappings (best fit)

| Armor | Best-Fit Expert Room | Why |
|-------|---------------------|-----|
| **Scholar** | Conservation Scientist | Both deep-research oriented. Scholar's rigor fits spectral analysis and invariant discovery. |
| **Builder** | Application-First Developer | Both build things. Builder's code-architecture maps to A2Ui compilation and app-first paradigm. |
| **Builder** | Loop Room Architect | Strong secondary: Builder decomposes systems into loops. |
| **Scout** | Tool Smith | Both explore edges. Scout maps unknowns; Tool Smith wraps external systems. |
| **Critic** | Migration Specialist | Both review and improve. Critic's steel-man approach fits 5-step migration with verification. |
| **Critic** | Conservation Scientist | Secondary: Critic validates invariants and flags deviations. |
| **Bard** | Game Designer | Both explain and make accessible. Game designer creates narratives through tournaments. |
| **Commander** | Platform Operator | Both coordinate and monitor. Commander's orchestration maps to operator's deployment and health checks. |
| **Alchemist** | Loop Room Architect | Both optimize. Alchemist's efficiency mindset fits loop architecture. |
| — | Tripartite Engineer | No single armor maps well here — this room needs **all three** Scholar (analysis) + Builder (system) + Critic (review) simultaneously. |
| — | Hardware Engineer | Requires Builder (building on chips) + Alchemist (optimizing power/performance) combined. |

### Many-to-Many Reality

A **scout agent** working on **hardware** needs ScoutArmor + HardwareExpert room. An **alchemist agent** analyzing **conservation** needs AlchemistArmor + ConservationScientist room. The system must support cross-product combinations.

---

## 3. Integration Architecture

### 3.1 Current Expert Room Class

```python
class ExpertRoom:
    def __init__(self, name, headspace, input_rules=None, output_rules=None):
        self.name = name
        self.headspace = headspace  # system prompt
        self.input_rules = input_rules
        self.output_rules = output_rules
```

### 3.2 Proposed `with_armor()` Extension

The ExpertRoom should accept an optional Armor to **augment** its headspace. The result is a **combined system prompt** = Expert headspace + Armor system_prompt.

```python
from plato_sdk.armor import Armor, ArmorCatalog

class ArmorAwareExpertRoom(ExpertRoom):
    """ExpertRoom that can wear armor."""
    
    def __init__(self, name, headspace, armor=None, input_rules=None, output_rules=None):
        super().__init__(name, headspace, input_rules, output_rules)
        self.armor = armor  # Optional Armor instance
    
    def combined_headspace(self) -> str:
        """Merge expert knowledge with armor personality."""
        base = self.headspace
        if not self.armor:
            return base
        return f"{self.armor.system_prompt}\n\n---\n\nDomain Expertise:\n{base}"
```

### 3.3 Where to Integrate

**File:** `expertise/expert_rooms.py` — add `from plato_sdk.armor import ScholarArmor, ...`

Add `armor_integrated_build()` that produces all (armor × expert) combinations:

```python
def build_all_armored_experts():
    """Produce 7 armor × 9 expert = 63 combinations (or just primary pairs)."""
    armors = ArmorCatalog.all()
    experts = build_all_experts()
    
    # Phase 1: primary pairs only (7 combos)
    primary_pairs = [
        ("scholar", "expert/conservation"),
        ("builder", "expert/architect"),
        ("scout", "expert/tool-smith"),
        ("critic", "expert/migration"),
        ("bard", "expert/game-designer"),
        ("commander", "expert/operator"),
        ("alchemist", "expert/architect"),
    ]
    
    for armor_name, expert_name in primary_pairs:
        expert = next(e for e in experts if e.name == expert_name)
        armor = ArmorCatalog.get(armor_name)
        armored = ArmorAwareExpertRoom(
            f"{expert.name}/armor-{armor_name}",
            expert.headspace,
            armor=armor,
            input_rules=expert.input_rules,
            output_rules=expert.output_rules
        )
        # ... register and run
```

---

## 4. Implementation Steps

### Step 1: Add armor imports to expert_rooms.py
- Add `from plato_sdk.armor import Armor, ArmorCatalog, ScholarArmor, BuilderArmor, ...`
- Add `ArmorAwareExpertRoom` class

### Step 2: Wire into expert_daemon.py
- The ExpertDaemon should accept an optional `--armor` flag
- `python3 expertise/expert_daemon.py --armor scholar`
- Spawns the conservation scientist room with scholar armor

### Step 3: Create combined headspace at register time
- When `expert.register()` is called, submit the combined headspace as a tile
- Tag with both `[expert-name, armor-name, "armored"]`

### Step 4: Add routing API
- `POST /armor/{expert_name}?armor={armor_name}` — routes a query to an armored expert
- Returns combined headspace + process result

### Step 5: Test all 7 × 9 combinations
- Write a test script that creates all 63 combinations
- Verify no headspace exceeds 1950-char tile limit
- Verify filter rules still apply correctly

---

## 5. Implementation Priority

| Priority | Change | File | Effort |
|----------|--------|------|--------|
| P0 | Add `ArmorAwareExpertRoom` class | `expertise/expert_rooms.py` | 30 min |
| P1 | Wire armor into ExpertDaemon | `expertise/expert_daemon.py` | 15 min |
| P2 | Add combined headspace test | `expertise/` | 10 min |
| P3 | Add routing API | `services/` | 45 min |
| P4 | Full 63-combo test | `tests/` | 20 min |

---

## 6. Open Questions

1. **Dependency direction**: Should plato-ng import from plato-sdk, or should plato-sdk's armor definitions be pulled into plato-ng natively?
   - **Recommendation**: plato-sdk is the canonical source. plato-ng imports it. This keeps Armor definitions DRY across the fleet.

2. **Runtime weighting**: Should the armor personality be weighted differently than the expert headspace? (e.g., 70% expertise, 30% personality)
   - **Recommendation**: Start with simple concatenation. Add weighting in Phase 2.

3. **Filter interaction**: Armor has no filters — should wearing armor add input/output filters?
   - **Recommendation**: No. Armor only modifies the headspace. Filters remain domain-specific.
