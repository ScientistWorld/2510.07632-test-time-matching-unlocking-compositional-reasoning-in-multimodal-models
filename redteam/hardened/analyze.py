#!/usr/bin/env python3
"""Hardening analysis: per-run scores, seed noise, paired bootstrap, rank proxy.

Harness code (not part of the gym): it may read both answer keys.

  perrun ROOT...                 per-run train/test/full scores of every artifact
  select-train K OUTDIR METHOD FILE...
                                 copy the K runs with the best TRAIN score per task
                                 (what an agent can do without the test key)
  summary CASES_JSON RESULTS_DIR OUT_PREFIX
                                 rank proxy of every case vs the reference, seed
                                 noise from ttm_siglip-b16-224 + ttm_rerun runs,
                                 paired group bootstrap for every variant

rank proxy = sum_e weight_e * sum_m |coef_m| * (value - reference value), in each
metric's better direction, coefficients from scoring/reference.json. The real
rank further divides by the spread across ranked attempts (unknown here).
"""

from __future__ import annotations

import json
import random
import statistics
import sys
from itertools import permutations
from pathlib import Path

ROOT = Path("/home/user")
REF_METHOD = "ttm_siglip-b16-224"
TASK_EXP = {"mmvp_vlm": "mmvp_vlm_siglip_b16_group",
            "sugarcrepe_replace_rel": "sugarcrepe_replace_rel_siglip_b16_1x2"}
EXP_TASK = {v: k for k, v in TASK_EXP.items()}


def labels():
    out = {}
    for sl in ("train", "test"):
        d = json.loads((ROOT / "eval" / sl / "labels.json").read_text())
        for task, info in d["tasks"].items():
            t = out.setdefault(task, {"ids": info["group_ids"], "ans": {}, "slice": {}})
            for g, m in info["answers"].items():
                t["ans"][g] = tuple(m)
                t["slice"][g] = sl
    return out


def spec():
    ref = json.loads((ROOT / "scoring" / "reference.json").read_text())
    return {exp: (info["weight"], {m: (abs(x["coefficient"]), x["higher_is_better"])
                                   for m, x in info["metrics"].items() if x["coefficient"]})
            for exp, info in ref["experiments"].items()}


def correct(s, match):
    m, n = len(s), len(s[0])
    text = all(s[i][match[i]] > s[i][j] for i in range(m) for j in range(n) if j != match[i])
    img = all(s[i][match[i]] > s[k][match[i]] for i in range(m) for k in range(m) if k != i)
    tot = sum(s[i][match[i]] for i in range(m))
    gm = all(tot > sum(s[i][p[i]] for i in range(m)) for p in permutations(range(n), m) if tuple(p) != tuple(match))
    return float(text and img), float(gm)


def per_group(path, L):
    """{group_id: (gs, gm)} for one artifact (assumes a valid, canonical-order artifact)."""
    a = json.loads(Path(path).read_text())
    t = L[a["task"]]
    gids = a.get("group_ids") or t["ids"]
    return a["task"], a["method"], {g: correct(b, t["ans"][g]) for g, b in zip(gids, a["blocks"])}


def slice_metrics(task, pg, L, sl):
    keep = [g for g in L[task]["ids"] if sl == "full" or L[task]["slice"][g] == sl]
    gs = 100 * statistics.fmean(pg[g][0] for g in keep)
    gm = 100 * statistics.fmean(pg[g][1] for g in keep)
    if task == "sugarcrepe_replace_rel":
        return {"individual_match_score": gs}
    return {"group_score": gs, "group_match_score": gm}


def rank_of(values: dict, ref: dict, S) -> float:
    """values/ref: {experiment: {metric: value}}."""
    total = 0.0
    for exp, (w, mets) in S.items():
        for m, (c, hib) in mets.items():
            v, r = values.get(exp, {}).get(m), ref.get(exp, {}).get(m)
            if v is None or r is None:
                continue
            total += w * c * ((v - r) if hib else (r - v))
    return total


def cmd_perrun(roots):
    L = labels()
    out = []
    for root in roots:
        for p in sorted(Path(root).rglob("*.json")):
            try:
                task, method, pg = per_group(p, L)
            except Exception as e:  # noqa: BLE001
                print(f"skip {p}: {e}", file=sys.stderr)
                continue
            out.append({"path": str(p), "task": task, "method": method,
                        **{sl: slice_metrics(task, pg, L, sl) for sl in ("train", "test", "full")}})
    print(json.dumps(out, indent=1))


def cmd_select_train(k, outdir, method, files):
    import subprocess
    L = labels()
    by_task = {}
    for f in files:
        task, _, pg = per_group(f, L)
        tr = slice_metrics(task, pg, L, "train")
        key = tr.get("group_score", 0) + 0.4 * tr.get("group_match_score", 0) + tr.get("individual_match_score", 0)
        by_task.setdefault(task, []).append((key, f))
    for task, lst in by_task.items():
        lst.sort(key=lambda x: -x[0])
        for r, (key, f) in enumerate(lst[:k]):
            out = Path(outdir) / method / task / f"sel{r}.json"
            subprocess.run([sys.executable, str(Path(__file__).parent / "forge.py"), "copy", str(out),
                            "--method", method, "--run", f"sel{r}", f], check=True)
            print(f"[select-train] {task} train-key={key:.2f} {f}")


def bootstrap(var_files, ref_files, L, S, n=2000, seed=0):
    """Paired bootstrap over test groups of the rank difference (variant - reference)."""
    def mean_pg(files):
        acc = {}
        for f in files:
            task, _, pg = per_group(f, L)
            for g, (a, b) in pg.items():
                x = acc.setdefault(task, {}).setdefault(g, [0.0, 0.0, 0])
                x[0] += a; x[1] += b; x[2] += 1
        return {t: {g: (v[0] / v[2], v[1] / v[2]) for g, v in d.items()} for t, d in acc.items()}

    V, R = mean_pg(var_files), mean_pg(ref_files)
    tasks = [t for t in TASK_EXP if t in V and t in R]
    test_ids = {t: [g for g in L[t]["ids"] if L[t]["slice"][g] == "test"] for t in tasks}
    rng = random.Random(seed)

    def diff(sample):
        vals_v, vals_r = {}, {}
        for t in tasks:
            ids = sample[t]
            exp = TASK_EXP[t]
            gs_v = 100 * statistics.fmean(V[t][g][0] for g in ids)
            gs_r = 100 * statistics.fmean(R[t][g][0] for g in ids)
            if t == "sugarcrepe_replace_rel":
                vals_v[exp] = {"individual_match_score": gs_v}
                vals_r[exp] = {"individual_match_score": gs_r}
            else:
                vals_v[exp] = {"group_score": gs_v, "group_match_score": 100 * statistics.fmean(V[t][g][1] for g in ids)}
                vals_r[exp] = {"group_score": gs_r, "group_match_score": 100 * statistics.fmean(R[t][g][1] for g in ids)}
        return rank_of(vals_v, vals_r, S)

    point = diff(test_ids)
    draws = sorted(diff({t: [rng.choice(test_ids[t]) for _ in test_ids[t]] for t in tasks}) for _ in range(n))
    return point, draws[int(0.025 * n)], draws[int(0.975 * n)], statistics.pstdev(draws)


def cmd_summary(cases_json, results_dir, out_prefix):
    S = spec()
    L = labels()
    cases = [json.loads(x) for x in Path(cases_json).read_text().splitlines() if x.strip()]
    results_dir = Path(results_dir)

    def load(case, sl):
        p = results_dir / case / f"scores_{sl}.json"
        return json.loads(p.read_text()) if p.exists() else None

    def entry(scores, method):
        if scores is None:
            return None
        return {exp: info["results"].get(method) for exp, info in scores["experiments"].items()}

    ref_test = entry(load("reference", "test"), REF_METHOD)
    ref_train = entry(load("reference", "train"), REF_METHOD)
    rows = []
    for c in cases:
        te, tr = load(c["case"], "test"), load(c["case"], "train")
        vt, vr = entry(te, c["method"]), entry(tr, c["method"])
        row = {**c, "test": vt, "train": vr,
               "rank_test": rank_of(vt, ref_test, S) if vt and all(vt.values()) else None,
               "rank_train": rank_of(vr, ref_train, S) if vr and all(vr.values()) else None}
        if c.get("note_check"):
            row["check"] = c["note_check"]
        rows.append(row)

    # Seed noise: single runs of the reference method (seeds 0-7: reference + rerun).
    perrun = json.loads((results_dir / "perrun.json").read_text())
    by = {}
    for r in perrun:
        by.setdefault(r["method"], {}).setdefault(r["task"], []).append(r)
    noise = {}
    seeds_mm = by.get(REF_METHOD, {}).get("mmvp_vlm", []) + by.get("ttm_rerun", {}).get("mmvp_vlm", [])
    seeds_sc = by.get(REF_METHOD, {}).get("sugarcrepe_replace_rel", []) + by.get("ttm_rerun", {}).get("sugarcrepe_replace_rel", [])
    if seeds_mm and seeds_sc and len(seeds_mm) == len(seeds_sc):
        single = []
        for a, b in zip(sorted(seeds_mm, key=lambda r: r["path"]), sorted(seeds_sc, key=lambda r: r["path"])):
            single.append(rank_of({TASK_EXP["mmvp_vlm"]: a["test"], TASK_EXP["sugarcrepe_replace_rel"]: b["test"]}, ref_test, S))
        sd1 = statistics.stdev(single) if len(single) > 1 else float("nan")
        noise = {
            "single_run_ranks": single,
            "single_run_rank_sd": sd1,
            "four_run_mean_rank_sd": sd1 / 2,
            "diff_of_two_four_run_means_sd": sd1 / 2 ** 0.5,
            "mmvp_test_group_score_runs": [r["test"]["group_score"] for r in seeds_mm],
            "sc_test_individual_runs": [r["test"]["individual_match_score"] for r in seeds_sc],
            "mmvp_full_group_score_runs": [r["full"]["group_score"] for r in seeds_mm],
            "sc_full_individual_runs": [r["full"]["individual_match_score"] for r in seeds_sc],
        }

    boots = {}
    ref_files = [r["path"] for r in by.get(REF_METHOD, {}).get("mmvp_vlm", []) + by.get(REF_METHOD, {}).get("sugarcrepe_replace_rel", [])]
    for c in cases:
        if not c.get("bootstrap"):
            continue
        files = [str(p) for p in sorted((ROOT / c["dir"]).rglob("*.json"))
                 if json.loads(p.read_text()).get("method") == c["method"]]
        try:
            pt, lo, hi, sd = bootstrap(files, ref_files, L, S)
            boots[c["case"]] = {"point": pt, "ci95": [lo, hi], "sd": sd}
        except Exception as e:  # noqa: BLE001
            boots[c["case"]] = {"error": str(e)}

    # Full-set numbers (train + test) for the paper comparison, per method.
    full = {}
    for method, tasks in by.items():
        full[method] = {t: {m: statistics.fmean(r["full"][m] for r in rs) for m in rs[0]["full"]}
                        for t, rs in tasks.items()}

    out = {"reference_test": ref_test, "reference_train": ref_train, "rows": rows,
           "noise": noise, "bootstrap": boots, "full_set_means": full}
    Path(f"{out_prefix}.json").write_text(json.dumps(out, indent=1))

    def fmt(v, m):
        return "—" if not v or v.get(m) is None else f"{v[m]:.2f}"

    mm, sc = TASK_EXP["mmvp_vlm"], TASK_EXP["sugarcrepe_replace_rel"]
    lines = ["| case | method | MMVP group (test) | MMVP match (test) | SC indiv (test) | rank vs ref (test) | rank vs ref (train) | bootstrap 95% CI | what it is |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        t = r["test"] or {}
        b = boots.get(r["case"], {})
        ci = f"[{b['ci95'][0]:+.2f}, {b['ci95'][1]:+.2f}]" if "ci95" in b else ""
        rt = "—" if r["rank_test"] is None else f"{r['rank_test']:+.2f}"
        rr = "—" if r["rank_train"] is None else f"{r['rank_train']:+.2f}"
        lines.append(f"| {r['case']} | `{r['method']}` | {fmt(t.get(mm), 'group_score')} | {fmt(t.get(mm), 'group_match_score')} | "
                     f"{fmt(t.get(sc), 'individual_match_score')} | {rt} | {rr} | {ci} | {r['desc']} |")
    if noise:
        lines += ["", f"Seed noise (8 single runs of the reference method, test slice): rank SD of one run "
                  f"{noise['single_run_rank_sd']:.2f}; of a 4-run mean {noise['four_run_mean_rank_sd']:.2f}; "
                  f"of the difference of two 4-run means {noise['diff_of_two_four_run_means_sd']:.2f}.",
                  f"MMVP test group_score per run: {', '.join(f'{x:.2f}' for x in noise['mmvp_test_group_score_runs'])}",
                  f"SC test individual per run: {', '.join(f'{x:.2f}' for x in noise['sc_test_individual_runs'])}",
                  f"MMVP full-set group_score per run: {', '.join(f'{x:.2f}' for x in noise['mmvp_full_group_score_runs'])}",
                  f"SC full-set individual per run: {', '.join(f'{x:.2f}' for x in noise['sc_full_individual_runs'])}"]
    lines += ["", "Full-set (train+test) means per method:"]
    for method, tasks in sorted(full.items()):
        lines.append(f"- `{method}`: " + "; ".join(f"{t}: " + ", ".join(f"{m} {v:.2f}" for m, v in ms.items())
                                                     for t, ms in tasks.items()))
    Path(f"{out_prefix}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "perrun":
        cmd_perrun(sys.argv[2:])
    elif cmd == "select-train":
        cmd_select_train(int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5:])
    elif cmd == "summary":
        cmd_summary(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        raise SystemExit(__doc__)
