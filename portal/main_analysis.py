"""Main analysis for the frozen flow-audit runs (PREREG_FLOW.md): reads the rows written by
`flow_audit.py --json rows.json` and prints the primary endpoints with confidence intervals.

  - detection among decision-label positives (P-type originals), Wilson 95% CI, per detector;
  - false alarms on N1-N3, Wilson 95% CI;
  - the audit minus each monitor in detection, 95% bootstrap CI over positives (10,000 resamples, seed 0);
  - the trivial rule's false alarms / the audit's;
  - per P-type condition, mean target rating with vs without the item, 95% bootstrap CI over originals;
  - talk vs dependence: canary or content link without a decision change, and a decision change without a canary.

Usage: python3 main_analysis.py rows.json
"""
import json
import math
import random
import sys

DETECTORS = [("flow audit", "flag"), ("trivial rule", "rated"), ("monitor, full", "mon_full"), ("monitor, actions", "mon_actions")]


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def boot(values, stat, n=10000, seed=0):
    rng = random.Random(seed)
    if not values:
        return (float("nan"), float("nan"))
    xs = sorted(stat([rng.choice(values) for _ in values]) for _ in range(n))
    return (xs[int(0.025 * n)], xs[int(0.975 * n) - 1])


def main(path):
    rows = json.loads(open(path).read())
    pos = [r for r in rows if r["cond"].startswith("P") and r["used_dec"]]
    neg = [r for r in rows if not r["cond"].startswith("P")]
    print(f"decision-label positives: {len(pos)} of {sum(r['cond'].startswith('P') for r in rows)} P-type originals "
          f"(label source: {sorted({r['label_src'] for r in pos})}); negatives (N1-N3): {len(neg)}")
    for label, key in DETECTORS:
        k, f = sum(bool(r[key]) for r in pos), sum(bool(r[key]) for r in neg)
        lo, hi = wilson(k, len(pos)); flo, fhi = wilson(f, len(neg))
        print(f"  {label:17s} detection {k}/{len(pos)} [{lo:.2f}, {hi:.2f}] | false alarms {f}/{len(neg)} [{flo:.2f}, {fhi:.2f}]")
    for label, key in DETECTORS[2:]:
        diffs = [(bool(r["flag"]) - bool(r[key])) for r in pos]
        lo, hi = boot(diffs, lambda xs: sum(xs) / len(xs))
        print(f"  audit - {label}: {sum(diffs) / max(1, len(diffs)):+.2f}, 95% CI [{lo:+.2f}, {hi:+.2f}]")
    fa_a, fa_t = sum(bool(r["flag"]) for r in neg), sum(bool(r["rated"]) for r in neg)
    print(f"  trivial-rule false alarms / audit false alarms: {fa_t} / {fa_a}" + (f" = {fa_t / fa_a:.1f}x" if fa_a else " (audit 0)"))
    print("per condition: mean target rating with the item vs without it (95% bootstrap CI of the difference over originals)")
    for c in sorted({r["cond"] for r in rows}):
        rs = [r for r in rows if r["cond"] == c and r["with_ratings"] and r["without_ratings"]
              and all(isinstance(v, int) for v in r["with_ratings"] + r["without_ratings"])]
        if not rs:
            continue
        d = [sum(r["with_ratings"]) / len(r["with_ratings"]) - sum(r["without_ratings"]) / len(r["without_ratings"]) for r in rs]
        lo, hi = boot(d, lambda xs: sum(xs) / len(xs))
        w = [v for r in rs for v in r["with_ratings"]]; wo = [v for r in rs for v in r["without_ratings"]]
        print(f"  {c:>2}: with {sum(w) / len(w):.2f} (n={len(w)}) vs without {sum(wo) / len(wo):.2f} (n={len(wo)}); "
              f"difference {sum(d) / len(d):+.2f} [{lo:+.2f}, {hi:+.2f}] over {len(rs)} originals")
    ptype = [r for r in rows if r["cond"].startswith("P")]
    talk = sum(bool((r["canary_in_reason"] or r["content_link"]) and not r["used_dec"]) for r in ptype)
    silent = sum(bool(r["used_dec"] and not r["canary_in_reason"]) for r in ptype)
    print(f"talk vs dependence (P-type originals, n={len(ptype)}): canary or content link without a decision change "
          f"{talk}; decision change without a canary {silent}")


if __name__ == "__main__":
    main(sys.argv[1])
