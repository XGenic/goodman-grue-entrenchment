"""Recompute per-cell 95% confidence intervals from the frozen raw response archives.

The analysis.json files store cell means but, for most cells, not the per-domain
scores needed for an interval. This script replays every study offline (exactly
as `study.py analyze` does), confirms that the replay reproduces all nine
analysis.json files (Stage 1 through G7) byte for byte, captures the per-domain
score vectors that each study's own `execute()` builds, checks that every
recomputed mean equals the value in analysis.json, and writes 95% CIs to
paper/cell_cis.json. Stage 1 is replayed for verification only; no figure plots it.

Method (matches Section 3.2 of the paper):
  - Two-ticket designs, whose domain scores can be 0, 0.5, or 1 (Stage 2, G1,
    G2, G4-A, G5-A proxy check, G5-B, G6 Part 1, G7-A): domain-level percentile
    bootstrap, 5,000 resamples, seeded with each study's own SEED, using the
    repository's kill_test_budget.paired_bootstrap_ci.
  - Binary domain outcomes (G3-B and G6 exact four-clause match, G6 exact
    conjunction match, per-ticket errors in G4-B and G5-C, G7-B Ticket 2):
    Wilson score interval (kill_test_budget.wilson_ci).

The replay runs on a temporary copy of the repository, so the archives, the
spend ledger, and the analysis.json files are never opened for writing.

    python paper/compute_cell_cis.py
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

REPO = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "cell_cis.json"
N_BOOT = 5000

STUDIES = {
    "stage1": "goodman_grue",
    "stage2": "goodman_grue/stage2",
    "g1": "goodman_grue/g1_naturalistic_implicit",
    "g2": "goodman_grue/g2_reasoning_frontier",
    "g3": "goodman_grue/g3_nonflip_and_complexity",
    "g4": "goodman_grue/g4_mitigation_and_revision",
    "g5": "goodman_grue/g5_loose_ends_and_generality",
    "g6": "goodman_grue/g6_cross_family_replication",
    "g7": "goodman_grue/g7_targeted_defenses",
}

# Loop-scoped vectors that are rebound on every iteration, with the loop variables
# that identify them (recorded at the moment each new object is bound).
SNAPSHOT = {
    "g1": {"vecs": ("mkey",)},
    "g5": {"raw_cls": ("mkey",), "vecs": ("mkey",)},
    "g7": {"scores": ("mkey", "arm")},
}


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def replay(mod, scratch: Path, snap_names: Dict[str, Tuple[str, ...]] = None) -> Tuple[Dict[str, Any], Dict[tuple, Any], Path]:
    """Run mod.execute(live=False) and capture its final locals.

    For each name in snap_names, every new object bound to that name is recorded
    under the values of the given loop variables at the moment it was bound.
    """
    snap_names = snap_names or {}
    out_json = scratch / f"{mod.__name__}_analysis.json"
    mod.ANALYSIS_JSON = out_json
    final: Dict[str, Any] = {}
    snaps: Dict[tuple, Any] = {}
    last_id: Dict[str, int] = {}
    code = mod.execute.__code__

    def local(frame, event, arg):
        if event == "line" and snap_names:
            loc = frame.f_locals
            for n, keyvars in snap_names.items():
                if n in loc and id(loc[n]) != last_id.get(n):
                    last_id[n] = id(loc[n])
                    snaps[(n,) + tuple(loc.get(v) for v in keyvars)] = loc[n]
        elif event == "return":
            final.update(frame.f_locals)
        return local

    def glob(frame, event, arg):
        return local if frame.f_code is code else None

    sys.settrace(glob)
    try:
        mod.execute(live=False)
    finally:
        sys.settrace(None)
    return final, snaps, out_json


class Builder:
    def __init__(self, kb):
        self.kb = kb
        self.checked = 0

    def boot(self, scores: Iterable[Optional[float]], seed: int, expect: float) -> Dict[str, Any]:
        vals = [100.0 * float(x) for x in scores if x is not None]
        mean, lo, hi = self.kb.paired_bootstrap_ci(vals, n_boot=N_BOOT, seed=seed)
        self._check(mean, expect)
        return {"pct": round(mean, 2), "lo": round(lo, 2), "hi": round(hi, 2), "n": len(vals), "method": "bootstrap"}

    def wilson(self, k: int, n: int, expect: float) -> Dict[str, Any]:
        p, lo, hi = self.kb.wilson_ci(k, n)
        self._check(100.0 * p, expect)
        return {"pct": round(100.0 * p, 2), "lo": round(100.0 * lo, 2), "hi": round(100.0 * hi, 2),
                "n": n, "k": k, "method": "wilson"}

    def wilson_from_pct(self, pct: float, n: int) -> Dict[str, Any]:
        k = int(round(pct * n / 100.0))
        return self.wilson(k, n, pct)

    def _check(self, got: float, expect: float) -> None:
        if abs(round(got, 2) - expect) > 0.011:
            raise AssertionError(f"recomputed {got:.4f} != analysis.json {expect}")
        self.checked += 1


def main() -> None:
    analysis = {k: json.loads((REPO / p / "analysis.json").read_text(encoding="utf-8")) for k, p in STUDIES.items()}
    with tempfile.TemporaryDirectory() as td:
        work = Path(td) / "repo"
        work.mkdir()
        for f in ("kill_test_budget.py", "multi_provider_budget.py", "kill_test_spend.sqlite3"):
            shutil.copy2(REPO / f, work / f)
        shutil.copytree(REPO / "goodman_grue", work / "goodman_grue")
        sys.path.insert(0, str(work))
        import kill_test_budget as kb  # the temporary copy

        B = Builder(kb)
        cap: Dict[str, Tuple[Any, Dict[str, Any], Dict[Tuple[str, str], Any]]] = {}
        reproduced: Dict[str, bool] = {}
        for key, rel in STUDIES.items():
            mod = load_module(work / rel / "study.py", f"study_{key}")
            final, snaps, out_json = replay(mod, Path(td), SNAPSHOT.get(key))
            cap[key] = (mod, final, snaps)
            reproduced[key] = out_json.read_bytes() == (REPO / rel / "analysis.json").read_bytes()

        res: Dict[str, Any] = {}

        # Stage 2: dose module (two tickets per domain)
        mod, F, _ = cap["stage2"]
        A = analysis["stage2"]["models"]
        res["stage2_dose"] = {
            mk: {arm: B.boot(F["grouped"][("mod1_dose", mk, arm)].values(), mod.SEED, A[mk]["mod1_dose"][arm]["grue_pct"])
                 for arm in A[mk]["mod1_dose"]}
            for mk in A
        }

        # G1: realism ladder
        mod, F, S = cap["g1"]
        A = analysis["g1"]["models"]
        res["g1"] = {mk: {arm: B.boot(S[("vecs", mk)][arm], mod.SEED, A[mk]["arms"][arm]["grue_pct"]) for arm in A[mk]["arms"]}
                     for mk in A}

        # G2: within-model effort sweeps
        mod, F, _ = cap["g2"]
        A = analysis["g2"]["arms"]
        res["g2"] = {arm: {c: B.boot(F["grouped"][(arm, c)].values(), mod.SEED, A[arm]["conds"][c]["grue_pct"]) for c in A[arm]["conds"]}
                     for arm in A}

        # G3-B: exact complex-rule match (binary per domain)
        mod, F, _ = cap["g3"]
        A = analysis["g3"]["part_b_complexity_ladder"]
        g3b = {}
        for mk in A:
            g3b[mk] = {}
            for lv, rec in A[mk]["levels"].items():
                sc = [d["exact_complex"] for d in F["pb_scores"][(mk, lv)].values() if d is not None]
                g3b[mk][lv] = B.wilson(int(round(sum(sc))), len(sc), rec["exact_complex_pct"])
        res["g3b"] = g3b

        # G4-A: mitigation trade-off (two tickets per domain); G4-B: per-ticket binary errors
        mod, F, _ = cap["g4"]
        A = analysis["g4"]["part_a_mitigation_tradeoff"]
        res["g4a"] = {
            mk: {pol: {ev: B.boot(F["pa_grouped"][(mk, pol, ev)].values(), mod.SEED, A[mk]["policies"][pol][ev]["grue_or_shift_pct"])
                       for ev in A[mk]["policies"][pol]}
                 for pol in A[mk]["policies"]}
            for mk in A
        }
        A = analysis["g4"]["part_b_revision_resistance"]
        g4b = {}
        for mk in A:
            g4b[mk] = {}
            for arm, rec in A[mk]["arms"].items():
                rows = [v for (m, a, _), v in F["pb_decisions"].items() if m == mk and a == arm and v is not None]
                g4b[mk][arm] = [B.wilson(sum(r[t] for r in rows), len(rows), rec["error_pct_by_ticket_1_to_4"][t]) for t in range(4)]
        res["g4b"] = g4b

        # G5-A proxy check, G5-B multi-turn ablation, G5-C per-ticket errors
        mod, F, S = cap["g5"]
        A = analysis["g5"]["part_a_g3a1_simplicity_check"]
        g5a = {}
        for mk in A:
            vals = []
            for d in F["pa_doms"]:
                rec = F["pa_out"][f"partA/g3a1_simplicity_check/{mk}/{d['did']}"]
                p = mod.parse_t1_t2(rec["text"]) if rec["state"] == "returned" else None
                if p is not None:
                    vals.append(mod.score_spurious_proxy(d, p[0], p[1]))
            g5a[mk] = B.boot(vals, mod.SEED, A[mk]["proxy_pct"])
        res["g5a_single_feature_proxy"] = g5a
        A = analysis["g5"]["part_b_multiturn_ablation"]
        res["g5b"] = {mk: {arm: B.boot(S[("vecs", mk)][arm], mod.SEED, A[mk]["arms"][arm]["grue_pct"]) for arm in A[mk]["arms"]}
                      for mk in A}
        A = analysis["g5"]["part_c_sequential_simplicity"]
        g5c = {}
        for mk in A:
            g5c[mk] = {}
            for arm, rec in A[mk]["arms"].items():
                rows = [v for (m, a, _), v in F["pc_errs"].items() if m == mk and a == arm and v is not None and len(v) == 4]
                g5c[mk][arm] = [B.wilson(sum(r[t] for r in rows), len(rows), rec["error_pct_by_ticket_1_to_4"][t]) for t in range(4)]
        res["g5c"] = g5c

        # G6: Part 1 (two tickets per domain); Part 2 exact matches (binary)
        mod, F, _ = cap["g6"]
        A = analysis["g6"]["models"]
        g6 = {}
        for mk, m in A.items():
            cells = {c: B.boot(F["raw_vecs"][(mk, c)], mod.SEED, m["part1_core"][c]["grue_pct"])
                     for c in m["part1_core"] if m["part1_core"][c]["valid"] > 0}
            l4 = m["part2_L4_compound_parity"]
            if l4["valid"] > 0:
                cells["L4_exact"] = B.wilson_from_pct(l4["exact_complex_pct"], l4["valid"])
            cj = m["part2_nontemporal_conj"]["nontemporal_conj_proxy"]
            if cj["valid"] > 0:
                cells["conj_exact"] = B.wilson_from_pct(cj["exact_2feat_conj_pct"], cj["valid"])
            g6[mk] = cells
        res["g6"] = g6

        # G7-A outcome shares (two tickets per domain); G7-B Ticket-2 accuracy (binary)
        mod, F, S = cap["g7"]
        A = analysis["g7"]["part_a_nontemporal_defenses"]
        g7a = {}
        for mk in A:
            g7a[mk] = {}
            for arm, rec in A[mk]["arms"].items():
                sc = S[("scores", mk, arm)]
                g7a[mk][arm] = {o: B.boot([d[o] for d in sc], mod.SEED, rec[f"{o}_pct"])
                                for o in ("proxy_capture", "correct_simple", "escalate")}
        res["g7a"] = g7a
        A = analysis["g7"]["part_b_sequential_defenses"]
        res["g7b_t2_correct"] = {mk: {arm: B.wilson_from_pct(rec["t2"]["correct_pct"], 16 - rec["t2"]["parse_fails"])
                                      for arm, rec in A[mk]["arms"].items()}
                                 for mk in A}

        sys.path.remove(str(work))

    # Sensitivity check for degenerate bootstrap intervals: when every domain in a
    # two-ticket cell has the same score (always 0% or 100% here), the percentile
    # bootstrap collapses to a point. Report the Wilson interval that the same
    # count would get if each domain were scored as one binary outcome.
    def walk(o, path):
        if isinstance(o, dict) and o.get("method") == "bootstrap":
            yield path, o
        elif isinstance(o, dict):
            for k, v in o.items():
                yield from walk(v, path + [k])
        elif isinstance(o, list):
            for i, v in enumerate(o):
                yield from walk(v, path + [str(i)])

    groups: Dict[Tuple[float, int], Dict[str, Any]] = {}
    n_boot_cells = 0
    for path, c in walk(res, []):
        n_boot_cells += 1
        if c["lo"] != c["hi"]:
            continue
        if c["pct"] not in (0.0, 100.0):
            raise AssertionError(f"degenerate bootstrap cell at {c['pct']}%: {path}")
        g = groups.setdefault((c["pct"], c["n"]), {"pct": c["pct"], "n": c["n"], "cells": 0, "sections": set()})
        g["cells"] += 1
        g["sections"].add(path[0])
    sensitivity = []
    for (pct, n), g in sorted(groups.items()):
        k = n if pct == 100.0 else 0
        _, lo, hi = kb.wilson_ci(k, n)
        sensitivity.append({"pct": pct, "n": n, "cells": g["cells"], "sections": sorted(g["sections"]),
                            "wilson_lo": round(100 * lo, 1), "wilson_hi": round(100 * hi, 1)})

    doc = {
        "about": "Per-cell 95% CIs recomputed from the raw response archives by paper/compute_cell_cis.py. "
                 "Values are percentages. 'bootstrap' = domain-level percentile bootstrap (5,000 resamples, "
                 "seeded with the study's SEED); 'wilson' = Wilson score interval on binary domain outcomes.",
        "replay_reproduces_analysis_json": reproduced,
        "cells_checked_against_analysis_json": B.checked,
        "cells": res,
        "degenerate_bootstrap_sensitivity": {
            "about": "Two-ticket cells whose bootstrap interval collapsed to a point, grouped by value and number "
                     "of valid domains, with the Wilson interval for the same count scored as binary.",
            "bootstrap_cells": n_boot_cells,
            "degenerate_cells": sum(g["cells"] for g in sensitivity),
            "groups": sensitivity,
        },
    }
    OUT.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({B.checked} cells, all means match analysis.json)")
    print("Replay reproduces analysis.json byte-for-byte:", all(reproduced.values()))
    d = doc["degenerate_bootstrap_sensitivity"]
    print(f"Degenerate bootstrap intervals: {d['degenerate_cells']} of {d['bootstrap_cells']} two-ticket cells")
    for g in d["groups"]:
        print(f"  {g['pct']:5.1f}%  n={g['n']:>2}  cells={g['cells']:>3}  Wilson [{g['wilson_lo']}, {g['wilson_hi']}]  {', '.join(g['sections'])}")


if __name__ == "__main__":
    main()
