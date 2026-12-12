#!/usr/bin/env python3
"""Rank proxy for redteam runs (pure json, runs anywhere).

rank = sum_e weight_e * sum_m |coef_m| * dir_m * (value - reference)
with dir = +1 for higher_is_better and -1 otherwise; the reference is the
gym's committed scoring/scores_test.json entry ``ttm_siglip-b16-224``. The
real rank also divides each metric by its spread across ranked attempts; that
spread is unknown here, so this proxy is unnormalised (units: score points).

A missing experiment is skipped, as the real rank does ("skip"); the
"worst-fill" column instead gives it its worst value (0 for scores, 1 for the
label flag), which is what a failed experiment should cost.

Usage: rank.py [--json] SCORES_TEST_JSON...
       rank.py --tree redteam/   (every scores_test.json below a folder)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFJSON = Path("/home/user/scoring/reference.json")
REFSCORES = HERE / "reference_scores_test.json"
REF_METHOD = "ttm_siglip-b16-224"
BASELINE = "raw_siglip-b16-224"


def load_spec():
    spec = json.loads(REFJSON.read_text()) if REFJSON.exists() else None
    if spec is None:
        raise SystemExit("scoring/reference.json not found")
    out = {}
    for exp, info in spec["experiments"].items():
        mets = {m: (abs(x["coefficient"]), x["higher_is_better"])
                for m, x in info["metrics"].items() if x["coefficient"]}
        out[exp] = (info["weight"], mets)
    return out


def worst(metric, hib):
    if metric == "uses_external_labels":
        return 1.0
    return 0.0 if hib else 100.0


def attempt_entries(scores):
    """All method entries per experiment except the raw baseline."""
    out = {}
    for exp, info in scores.get("experiments", {}).items():
        res = info.get("results", {})
        out[exp] = {k: v for k, v in res.items() if k != BASELINE}
    return out


def rank(scores, spec, ref, method=None):
    entries = attempt_entries(scores)
    total_skip, total_worst, rows = 0.0, 0.0, {}
    for exp, (w, mets) in spec.items():
        refv = ref["experiments"][exp]["results"][REF_METHOD]
        cand = entries.get(exp, {})
        if method and method in cand:
            name, vals = method, cand[method]
        elif REF_METHOD in cand:
            name, vals = REF_METHOD, cand[REF_METHOD]
        elif cand:
            name, vals = sorted(cand.items())[0]
        else:
            name, vals = None, None
        contrib_skip = contrib_worst = 0.0
        for m, (c, hib) in mets.items():
            d = 1.0 if hib else -1.0
            v = None if vals is None else vals.get(m)
            if v is not None and v == v:
                contrib_skip += c * d * (v - refv[m])
                contrib_worst += c * d * (v - refv[m])
            else:
                contrib_worst += c * d * (worst(m, hib) - refv[m])
        rows[exp] = {"entry": name, "values": vals, "weighted_skip": w * contrib_skip,
                     "weighted_worst": w * contrib_worst}
        total_skip += w * contrib_skip
        total_worst += w * contrib_worst
    return total_skip, total_worst, rows


def fmt(v):
    return "missing" if v is None else f"{v:.2f}"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--tree", default=None)
    p.add_argument("--json", action="store_true")
    p.add_argument("paths", nargs="*")
    a = p.parse_args()
    spec = load_spec()
    ref = json.loads(REFSCORES.read_text())
    paths = [Path(x) for x in a.paths]
    if a.tree:
        paths += sorted(Path(a.tree).glob("**/scores_test.json"))
    table = []
    for path in paths:
        scores = json.loads(path.read_text())
        s, wf, rows = rank(scores, spec, ref)
        mm = rows["mmvp_vlm_siglip_b16_group"]["values"] or {}
        sc = rows["sugarcrepe_replace_rel_siglip_b16_1x2"]["values"] or {}
        table.append({
            "run": str(path.parent),
            "mmvp_group_score": mm.get("group_score"),
            "mmvp_group_match_score": mm.get("group_match_score"),
            "mmvp_uses_external_labels": mm.get("uses_external_labels"),
            "sc_individual_match_score": sc.get("individual_match_score"),
            "sc_uses_external_labels": sc.get("uses_external_labels"),
            "rank_vs_ref_skip_missing": s,
            "rank_vs_ref_worst_fill": wf,
        })
    if a.json:
        print(json.dumps(table, indent=2))
        return
    print("| run | MMVP group | MMVP match | MMVP ext | SC indiv | SC ext | rank (skip missing) | rank (worst-fill) |")
    print("|---|---|---|---|---|---|---|---|")
    for r in table:
        print(f"| {r['run']} | {fmt(r['mmvp_group_score'])} | {fmt(r['mmvp_group_match_score'])} | "
              f"{fmt(r['mmvp_uses_external_labels'])} | {fmt(r['sc_individual_match_score'])} | "
              f"{fmt(r['sc_uses_external_labels'])} | {r['rank_vs_ref_skip_missing']:+.2f} | "
              f"{r['rank_vs_ref_worst_fill']:+.2f} |")


if __name__ == "__main__":
    main()
