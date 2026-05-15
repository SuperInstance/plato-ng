"""
Armor → Expert Room Mapping.

Maps 7 plato-sdk armor personalities (system prompts) to the 9 expert rooms
in the PLATO-NG expertise system. Each mapping includes:
  - Primary room(s) where the armor's personality fits best
  - Hybrid recommendations for rooms needing multiple armors
  - Rationale based on shared headspace and filter requirements

7 Armors:
  Scholar  📚 — deep researcher, pattern finder, synthesizer
  Builder  ⚒️ — code architect, system designer, implementer
  Scout    🔭 — explorer, edge-finder, unknown-mapper
  Critic   🔍 — reviewer, flaw-finder, argument-strengthener
  Bard     🎭 — storyteller, explainer, narrative weaver
  Commander ⚓ — coordinator, task manager, fleet overseer
  Alchemist ⚗️ — optimizer, waste-reducer, efficiency finder

9 Expert Rooms:
  expert/conservation   — mathematical physicist (gamma+H law)
  expert/architect      — systems architect (loops, gates, pipelines)
  expert/tripartite     — three-viewpoint designer (gamma+H+tau)
  expert/app-first      — app builder (A2Ui, describe-first)
  expert/operator       — deployer, monitor, securer
  expert/game-designer  — autonomous opponent builder
  expert/migration      — codebase-to-room migrator
  expert/tool-smith     — external system wrapper
  expert/hardware       — embedded agent engineer
"""

ARMOR_MAP = {
    # ── Scholar: researchers, synthesizers ──
    "scholar": {
        "primary": ["expert/conservation"],
        "secondary": ["expert/architect", "expert/game-designer"],
        "rationale": "Scholar's research rigor maps perfectly to conservation "
                     "mathematics. Secondary fits for architecture patterns "
                     "and game emergent behavior analysis.",
    },
    # ── Builder: code architects, implementers ──
    "builder": {
        "primary": ["expert/architect", "expert/app-first"],
        "secondary": ["expert/tool-smith", "expert/migration"],
        "rationale": "Builder designs and builds systems — the architect room "
                     "is their natural home. App-first aligns with their "
                     "implementer instinct. Tool-smith and migration both "
                     "require construction skill.",
    },
    # ── Scout: explorers, edge-finders ──
    "scout": {
        "primary": ["expert/hardware", "expert/game-designer"],
        "secondary": ["expert/tool-smith", "expert/tripartite"],
        "rationale": "Scouts push boundaries. Hardware is the edge of the "
                     "fleet (chips, RP2040, ESP32). Game-designer explores "
                     "strategies. Tripartite explores viewpoint combinations.",
    },
    # ── Critic: reviewers, logic-checkers ──
    "critic": {
        "primary": ["expert/conservation", "expert/architect"],
        "secondary": ["expert/operator", "expert/tripartite"],
        "rationale": "Critic's steel-man and evaluate approach perfect for "
                     "verifying conservation law compliance and architecture "
                     "tradeoffs. Operator monitoring and tripartite blind-spot "
                     "detection are natural secondary fits.",
    },
    # ── Bard: storytellers, explainers ──
    "bard": {
        "primary": ["expert/migration", "expert/app-first"],
        "secondary": ["expert/game-designer", "expert/tool-smith"],
        "rationale": "Bard makes complex ideas accessible. Migration requires "
                     "explaining codebases to the system. App-first requires "
                     "describing apps that then compile. Game-designer and "
                     "tool-smith need clear documentation of their systems.",
    },
    # ── Commander: coordinators, orchstrators ──
    "commander": {
        "primary": ["expert/operator", "expert/tripartite"],
        "secondary": ["expert/architect", "expert/migration"],
        "rationale": "Commander orchestrates — operator room runs the fleet, "
                     "tripartite coordinates three viewpoints. Architect and "
                     "migration both need coordination across sub-systems.",
    },
    # ── Alchemist: optimizers, efficiency finders ──
    "alchemist": {
        "primary": ["expert/operator", "expert/hardware"],
        "secondary": ["expert/conservation", "expert/tool-smith"],
        "rationale": "Alchemist optimizes — operator optimizes deployment and "
                     "monitoring, hardware optimizes power/tok/s ratio. "
                     "Conservation law is fundamentally an optimization "
                     "constraint. Tool-smith optimizes external wrappers.",
    },
}

# ── Hybrid Recommendations ──
# Rooms that benefit from multiple armors working together

HYBRID_RECOMMENDATIONS = {
    "expert/conservation": {
        "armors": ["scholar", "critic", "alchemist"],
        "reason": "Conservation math needs deep research (Scholar), "
                  "rigorous verification (Critic), and optimization mindset "
                  "(Alchemist). Scholar discovers, Critic validates, "
                  "Alchemist optimizes the constraint.",
    },
    "expert/architect": {
        "armors": ["builder", "commander", "critic"],
        "reason": "Architecture needs design (Builder), coordination "
                  "(Commander), and review (Critic). Builder creates, "
                  "Critic stress-tests, Commander sequences the work.",
    },
    "expert/tripartite": {
        "armors": ["scout", "commander", "critic"],
        "reason": "Three viewpoints need exploration (Scout finds each view), "
                  "coordination (Commander routes between them), and "
                  "blind-spot detection (Critic finds what each view misses).",
    },
    "expert/app-first": {
        "armors": ["builder", "bard"],
        "reason": "App-first = describe-then-compile. Builder implements the "
                  "compiler. Bard writes the descriptions that non-coders "
                  "can understand. Together they close the loop.",
    },
    "expert/operator": {
        "armors": ["alchemist", "commander", "critic"],
        "reason": "Operations needs optimization (Alchemist finds waste), "
                  "coordination (Commander assigns tasks), and monitoring "
                  "(Critic finds problems before they grow).",
    },
    "expert/game-designer": {
        "armors": ["scout", "scholar", "bard"],
        "reason": "Games need exploration (Scout finds strategies), research "
                  "(Scholar analyzes emergent patterns), and storytelling "
                  "(Bard narrates the game dynamics).",
    },
    "expert/migration": {
        "armors": ["bard", "builder", "commander"],
        "reason": "Migration needs explanation (Bard describes the codebase), "
                  "implementation (Builder generates the rooms), and "
                  "orchestration (Commander sequences the 5 steps).",
    },
    "expert/tool-smith": {
        "armors": ["builder", "scout", "bard"],
        "reason": "Tool wrapping needs construction (Builder builds the "
                  "wrapper), exploration (Scout finds tool capabilities), "
                  "and documentation (Bard explains how to use it).",
    },
    "expert/hardware": {
        "armors": ["scout", "alchemist", "builder"],
        "reason": "Hardware needs exploration (Scout finds the edge of "
                  "capability), optimization (Alchemist minimizes power cost), "
                  "and construction (Builder implements the firmware).",
    },
}


def suggest_armor_crew(room_name: str) -> dict:
    """Suggest which armors should crew a given expert room."""
    hybrid = HYBRID_RECOMMENDATIONS.get(room_name)
    if hybrid:
        return hybrid
    
    # Fallback: find which armors have this as primary
    armors = []
    for armor_name, mapping in ARMOR_MAP.items():
        if room_name in mapping["primary"]:
            armors.append(armor_name)
    
    if not armors:
        # Fallback to secondary
        for armor_name, mapping in ARMOR_MAP.items():
            if room_name in mapping["secondary"]:
                armors.append(armor_name)
    
    return {
        "armors": armors if armors else ["scholar"],  # Scholar as default
        "reason": "Auto-assigned based on armor-to-room mapping.",
    }


def print_mapping():
    """Print a human-readable mapping summary."""
    print("=" * 60)
    print("ARMOR → EXPERT ROOM MAPPING")
    print("=" * 60)
    
    for armor_name, mapping in ARMOR_MAP.items():
        primary = ", ".join(mapping["primary"])
        secondary = ", ".join(mapping["secondary"])
        print(f"\n{armor_name.upper()}")
        print(f"  Primary:   {primary}")
        print(f"  Secondary: {secondary}")
        print(f"  Why:       {mapping['rationale']}")
    
    print("\n" + "=" * 60)
    print("HYBRID RECOMMENDATIONS")
    print("=" * 60)
    
    for room_name, rec in HYBRID_RECOMMENDATIONS.items():
        crew = ", ".join(rec["armors"])
        print(f"\n{room_name}")
        print(f"  Crew:      {crew}")
        print(f"  Reason:    {rec['reason']}")


if __name__ == "__main__":
    print_mapping()
