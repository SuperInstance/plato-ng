"""ACG Verifier — minimal verifier for Audited Context Generation protocol.

Verifies PLATO-NG tiles against the ACG dual-layer protocol:
  - Layer 1 (UGVP): Source validity — every claim traces to a source
  - Layer 2 (RSVP): Reasoning soundness — syntheses are logically valid

Protocol spec: docs/roadmap/acg-integration.md

Usage:
    verifier = ACGVerifier()
    passed, issues = verifier.verify_tile(tile)
    if passed:
        # tile is ACG-compliant
    else:
        log.warning(f"ACG issues: {issues}")
"""

import hashlib
import json
import re
from typing import Any, Dict, List, Optional, Set, Tuple


# === ACG Pattern Detection ===

# Claim marker: [C{N}:SHI_PREFIX:LOC]
# Example: [C1:8b1c4d9a:core/conservation.py:42]
CLAIM_PATTERN = re.compile(r'\[C(\d+):([a-f0-9]+):([^\]]+)\]')

# Reasoning marker: (R{M}:TYPE:DEP_IDS)
# Example: (R1:INFERENCE:C1,C2)
REASONING_PATTERN = re.compile(r'\(R(\d+):(CAUSAL|INFERENCE|SUMMARY|COMPARISON):((?:\w+)(?:,\w+)*)\)')

# SHA256 hex pattern
SHI_HEX_PATTERN = re.compile(r'^[a-f0-9]{8,64}$')

# Valid reasoning relationship types
VALID_RELATION_TYPES = {"CAUSAL", "INFERENCE", "SUMMARY", "COMPARISON"}


class ACGVerifier:
    """Minimal ACG Protocol tile verifier.
    
    Checks:
      1. Source validity: each inline claim marker has a corresponding
         source entry in _meta.acg.claims or tile.claims.
      2. Claim consistency: claims don't contradict each other.
      3. Reasoning soundness: each reasoning relationship references
         valid, verified claims.
    """

    def __init__(self):
        self._stats = {"verified": 0, "failed": 0, "total": 0}

    # === Public API ===

    def verify_tile(self, tile: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Verify a single tile against the ACG protocol.
        
        Args:
            tile: PLATO-NG tile dict. May carry ACG markers in:
                  - tile["body"] as inline text markers
                  - tile["_meta"]["acg"] as structured ACG metadata
                  - tile["claims"] and tile["reasoning"] as structured arrays
                  - tile["var"] as the Veracity Audit Registry block
                  
        Returns:
            (pass: bool, issues: list[str])
            pass=True: tile is ACG-compliant
            pass=False: issues list contains one or more findings
        """
        self._stats["total"] += 1
        issues: List[str] = []

        # --- Extract ACG structures ---
        body = tile.get("body") or tile.get("answer") or ""
        meta = tile.get("_meta", {})
        acg_meta = meta.get("acg", {})

        inline_claims = self._extract_inline_claims(body)
        inline_reasoning = self._extract_inline_reasoning(body)

        structured_claims = tile.get("claims", [])
        structured_reasoning = tile.get("reasoning", [])
        var_block = tile.get("var", {})

        # --- Check 1: Source Validity (UGVP Layer) ---
        source_issues = self._check_source_validity(
            inline_claims, structured_claims, acg_meta, var_block
        )
        issues.extend(source_issues)

        # --- Check 2: Claim Consistency ---
        consistency_issues = self._check_claim_consistency(
            inline_claims, structured_claims, body
        )
        issues.extend(consistency_issues)

        # --- Check 3: Reasoning Soundness (RSVP Layer) ---
        reasoning_issues = self._check_reasoning_soundness(
            inline_reasoning, structured_reasoning, acg_meta, var_block,
            inline_claims, structured_claims
        )
        issues.extend(reasoning_issues)

        # --- Summary ---
        if issues:
            self._stats["failed"] += 1
            return (False, issues)
        else:
            self._stats["verified"] += 1
            return (True, [])

    def verify_tiles(self, tiles: List[Dict[str, Any]]) -> List[Tuple[bool, List[str]]]:
        """Verify a batch of tiles."""
        return [self.verify_tile(t) for t in tiles]

    def stats(self) -> Dict[str, int]:
        """Return verification statistics."""
        return dict(self._stats)

    # === Internal Methods ===

    def _extract_inline_claims(self, body: str) -> List[Dict[str, str]]:
        """Extract inline claim markers from body text.
        
        Pattern: [C{N}:SHI_PREFIX:LOC]
        """
        results = []
        for match in CLAIM_PATTERN.finditer(body):
            claim_num = match.group(1)
            shi_prefix = match.group(2)
            loc = match.group(3)
            results.append({
                "id": f"C{claim_num}",
                "shi_prefix": shi_prefix,
                "loc": loc,
                "full_match": match.group(0),
            })
        return results

    def _extract_inline_reasoning(self, body: str) -> List[Dict[str, Any]]:
        """Extract inline reasoning markers from body text.
        
        Pattern: (R{M}:TYPE:DEP_IDS)
        """
        results = []
        for match in REASONING_PATTERN.finditer(body):
            reasoning_num = match.group(1)
            rtype = match.group(2)
            dep_ids_raw = match.group(3)
            dep_ids = [x.strip() for x in dep_ids_raw.split(",")]
            results.append({
                "id": f"R{reasoning_num}",
                "type": rtype,
                "dep_ids": dep_ids,
                "full_match": match.group(0),
            })
        return results

    def _check_source_validity(
        self,
        inline_claims: List[Dict[str, str]],
        structured_claims: List[Dict[str, Any]],
        acg_meta: Dict[str, Any],
        var_block: Dict[str, Any],
    ) -> List[str]:
        """Check that all inline claims have corresponding source entries.
        
        A valid source has:
          - A claim ID (C{N})
          - A SHI prefix (first 8+ hex chars of SHA256)
          - A location string
        """
        issues: List[str] = []
        known_ids: Set[str] = set()

        # Collect known IDs from structured claims
        for sc in structured_claims:
            cid = sc.get("id", "")
            if cid:
                known_ids.add(cid)

        # Collect known IDs from ACG meta
        for cid in acg_meta.get("claims", []):
            known_ids.add(cid)

        # Collect known IDs from VAR block
        for src in var_block.get("sources", []):
            shi_prefix = src.get("shi", "")[:8]
            # If sources have their own id, collect it
            if "claim_id" in src:
                known_ids.add(src["claim_id"])

        # Check each inline claim
        for ic in inline_claims:
            cid = ic["id"]

            # Check SHI format
            if not SHI_HEX_PATTERN.match(ic["shi_prefix"]):
                issues.append(f"UGVP fail [{cid}]: SHI prefix '{ic['shi_prefix']}' "
                             f"is not a valid SHA256 hex prefix")

            # Check that claim is known in structured metadata
            if cid not in known_ids and not structured_claims:
                # Inline claim without structured metadata is suspicious
                # but not a hard fail if the sha prefix is valid
                issues.append(f"UGVP warning [{cid}]: inline claim without "
                             f"structured source entry — verify manually")

            # Check location is non-empty
            if not ic["loc"]:
                issues.append(f"UGVP fail [{cid}]: empty source location")

        # Check structured claims for required fields
        for sc in structured_claims:
            cid = sc.get("id", "")
            if not cid:
                issues.append("UGVP fail: structured claim missing 'id' field")
                continue
            shi = sc.get("shi", sc.get("shi_prefix", ""))
            if not SHI_HEX_PATTERN.match(shi[:8]):
                issues.append(f"UGVP fail [{cid}]: SHI missing or invalid")

        return issues

    def _check_claim_consistency(
        self,
        inline_claims: List[Dict[str, str]],
        structured_claims: List[Dict[str, Any]],
        body: str,
    ) -> List[str]:
        """Check that claims within a tile are not contradictory.
        
        This is a simple check: duplicate claim IDs, contradictory
        statements from the same source.
        """
        issues: List[str] = []

        # Check for duplicate claim IDs in inline markers
        seen_inline: Set[str] = set()
        for ic in inline_claims:
            if ic["id"] in seen_inline:
                issues.append(f"Consistency fail: duplicate inline claim {ic['id']}")
            seen_inline.add(ic["id"])

        # Check for duplicate structured claim IDs
        seen_structured: Set[str] = set()
        for sc in structured_claims:
            cid = sc.get("id", "")
            if cid:
                if cid in seen_structured:
                    issues.append(f"Consistency fail: duplicate structured claim {cid}")
                seen_structured.add(cid)

        # Check: if claim text contains "not" or "false", verify it's not
        # contradicting itself in the same body
        # (This is a heuristic — real contradiction detection needs NLP)
        negation_count = len(re.findall(r'\b(not|false|incorrect|wrong|impossible)\b',
                                        body, re.IGNORECASE))
        if negation_count > 3 and len(body) > 200:
            # High negation density may indicate contradiction
            issues.append(f"Consistency warning: {negation_count} negation terms "
                         f"in {len(body)} chars — may indicate internal contradictions")

        return issues

    def _check_reasoning_soundness(
        self,
        inline_reasoning: List[Dict[str, Any]],
        structured_reasoning: List[Dict[str, Any]],
        acg_meta: Dict[str, Any],
        var_block: Dict[str, Any],
        inline_claims: List[Dict[str, str]],
        structured_claims: List[Dict[str, Any]],
    ) -> List[str]:
        """Check that reasoning relationships are sound.
        
        Checks:
          - Relationship type is valid (CAUSAL, INFERENCE, SUMMARY, COMPARISON)
          - All dependency claims exist in the tile's claim set
          - The reasoning ID is unique
        """
        issues: List[str] = []
        all_claim_ids: Set[str] = set()

        # Collect all known claim IDs
        for ic in inline_claims:
            all_claim_ids.add(ic["id"])
        for sc in structured_claims:
            cid = sc.get("id", "")
            if cid:
                all_claim_ids.add(cid)
        for cid in acg_meta.get("claims", []):
            all_claim_ids.add(cid)

        # Check inline reasoning — inline markers should reference structured entries
        seen_inline_rids: Set[str] = set()
        for ir in inline_reasoning:
            rid = ir["id"]

            # Check uniqueness within inline markers
            if rid in seen_inline_rids:
                issues.append(f"RSVP fail [{rid}]: duplicate inline reasoning marker")
            seen_inline_rids.add(rid)

            # Check relationship type
            if ir["type"] not in VALID_RELATION_TYPES:
                issues.append(f"RSVP fail [{rid}]: invalid relationship type "
                             f"'{ir['type']}' — must be one of {VALID_RELATION_TYPES}")

            # Check that all dependency claims exist
            missing_deps = [d for d in ir["dep_ids"] if d not in all_claim_ids]
            if missing_deps:
                issues.append(f"RSVP fail [{rid}]: depends on unknown claims "
                             f"{missing_deps}")

        # Check structured reasoning
        seen_structured_rids: Set[str] = set()
        inline_rids = {r["id"] for r in inline_reasoning}
        for sr in structured_reasoning:
            rid = sr.get("id", "")
            if not rid:
                issues.append("RSVP fail: structured reasoning missing 'id' field")
                continue

            # Check uniqueness within structured reasoning
            if rid in seen_structured_rids:
                issues.append(f"RSVP fail [{rid}]: duplicate structured reasoning "
                             f"entry")
            seen_structured_rids.add(rid)

            # Check relationship type
            rtype = sr.get("type", "")
            if rtype not in VALID_RELATION_TYPES:
                issues.append(f"RSVP fail [{rid}]: invalid relationship type "
                             f"'{rtype}' — must be one of {VALID_RELATION_TYPES}")

            # Check dependencies
            deps = sr.get("dep_claims", sr.get("dep_ids", []))
            missing_deps = [d for d in deps if d not in all_claim_ids]
            if missing_deps:
                issues.append(f"RSVP fail [{rid}]: depends on unknown claims "
                             f"{missing_deps}")

            # Check logic model specified
            logic_model = sr.get("logic_model", "")
            if not logic_model:
                issues.append(f"RSVP warning [{rid}]: no logic_model specified "
                             f"— cannot validate reasoning chain")

        # Check VAR block for audit status
        for rsn in var_block.get("reasoning", []):
            rid = rsn.get("relation_id", "")
            audit_status = rsn.get("audit_status", "PENDING")
            if audit_status == "FAILED":
                issues.append(f"VAR fail [{rid}]: reasoning audit FAILED")

        return issues

    # === Utility ===

    @staticmethod
    def compute_shi(content: str) -> str:
        """Compute the SHA256 hash (source hash identifier) of content."""
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    @staticmethod
    def make_claim_marker(claim_id: str, shi_prefix: str, loc: str) -> str:
        """Generate an inline claim marker string.
        
        Example: [C1:8b1c4d9a:core/conservation.py:42]
        """
        return f"[{claim_id}:{shi_prefix[:12]}:{loc}]"

    @staticmethod
    def make_reasoning_marker(rid: str, rtype: str, dep_ids: List[str]) -> str:
        """Generate an inline reasoning marker string.
        
        Example: (R1:INFERENCE:C1,C2)
        """
        deps = ",".join(dep_ids)
        return f"({rid}:{rtype}:{deps})"


# === Standalone Verification ===
if __name__ == "__main__":
    verifier = ACGVerifier()

    # Example 1: Valid ACG-annotated tile (inline markers + structured claims matching)
    valid_tile = {
        "from": "agent-scout",
        "to": "agent-builder",
        "type": "report",
        "body": (
            "The conservation law predicts γ+H ≈ 1.03 at V=5 for topology coupling. "
            "[C1:8b1c4d9a:core/conservation.py:42] "
            "[C2:f3a9b1c2:docs/CONSERVATION-V2.md:section-2] "
            "(R1:INFERENCE:C1,C2)"
        ),
        "claims": [
            {"id": "C1", "shi": "8b1c4d9a20f3a9b1c2",
             "loc": "core/conservation.py:42"},
            {"id": "C2", "shi": "f3a9b1c28b1c4d9ae",
             "loc": "docs/CONSERVATION-V2.md:section-2"},
        ],
        "reasoning": [
            {"id": "R1", "type": "INFERENCE",
             "dep_ids": ["C1", "C2"],
             "logic_model": "algebraic_substitution",
             "synthesis": "γ+H ≈ 1.03 = (1.283 - 0.159*ln(5)) + 0.4"},
        ],
        "var": {
            "sources": [
                {"shi": "8b1c4d9a20f3a9b1c2", "verification_status": "VERIFIED"},
                {"shi": "f3a9b1c28b1c4d9ae", "verification_status": "VERIFIED"},
            ],
            "reasoning": [
                {"relation_id": "R1", "audit_status": "VERIFIED_LOGIC"},
            ],
        },
    }

    # Example 2: Invalid — bad SHI prefix
    no_shi_tile = {
        "body": (
            "Claim with bad SHI [C1:xyz:docs/file.txt] "
            "(R1:CAUSAL:C1)"
        ),
        "claims": [
            {"id": "C1", "shi": "xyz", "loc": "docs/file.txt"},
        ],
    }

    # Example 3: Invalid — bad reasoning type
    bad_reasoning_tile = {
        "body": "Claim here [C1:abc12345:docs/file.txt] (R1:INVALID_TYPE:C1)",
        "claims": [
            {"id": "C1", "shi": "abc12345deadbeef", "loc": "docs/file.txt"},
        ],
        "reasoning": [
            {"id": "R1", "type": "INVALID_TYPE", "dep_ids": ["C1"]},
        ],
    }

    examples = [
        ("Valid ACG tile", valid_tile),
        ("Bad SHI prefix", no_shi_tile),
        ("Invalid reasoning type", bad_reasoning_tile),
        ("Empty tile (no ACG markers)", {"body": "Hello world", "from": "test"}),
    ]

    print("=== ACG Verifier Examples ===\n")
    for label, tile in examples:
        passed, issues = verifier.verify_tile(tile)
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {label}: {status}")
        if issues:
            for issue in issues:
                print(f"    - {issue}")
        print()

    print(f"Stats: {json.dumps(verifier.stats(), indent=2)}")
