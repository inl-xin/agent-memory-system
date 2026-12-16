#!/usr/bin/env python3
"""Re-run the recall exam against any deployment and emit eval.json.

Usage: run_eval.py --recall-cmd "python3 recall.py" --cases cases.json [--out eval.json]
cases.json: [{"query": "...", "expect": ["m-001"], "forbidden": ["m-002"]}]
Positive probe: at least one expected ID in the top-k output.
Negative probe: no forbidden ID in the top-k output.
Blind probes use the same format in a separate file that is never merged
into the exam cases; rotate them monthly.
"""
import argparse, json, re, subprocess, time

ap = argparse.ArgumentParser()
ap.add_argument("--recall-cmd", required=True)
ap.add_argument("--cases", required=True)
ap.add_argument("--blind", default=None)
ap.add_argument("--topk", type=int, default=5)
ap.add_argument("--out", default="eval.json")
args = ap.parse_args()

def run(cases):
    rows, lat = [], []
    for c in cases:
        t0 = time.time()
        out = subprocess.run(args.recall_cmd.split() + [c["query"], str(args.topk)],
                             capture_output=True, text=True).stdout
        lat.append((time.time() - t0) * 1000)
        ids = re.findall(r"\[([A-Za-z]+-\d+)\]", out)
        rows.append({"query": c["query"], "returned": ids,
                     "positive_hit": any(e in ids for e in c.get("expect", [])) if c.get("expect") else None,
                     "negative_false_recall": any(f in ids for f in c.get("forbidden", [])) if c.get("forbidden") else None})
    return rows, round(sum(lat) / len(lat)) if lat else 0

cases = json.load(open(args.cases))
rows, avg_ms = run(cases)
pos = [r for r in rows if r["positive_hit"] is not None]
neg = [r for r in rows if r["negative_false_recall"] is not None]
result = {
    "recall_exam": {"positive_probes": len(pos), "positive_hits": sum(r["positive_hit"] for r in pos),
                    "negative_probes": len(neg), "negative_false_recalls": sum(r["negative_false_recall"] for r in neg)},
    "recall_latency_ms_avg": avg_ms,
    "detail": rows,
}
if args.blind:
    brows, _ = run(json.load(open(args.blind)))
    result["blind_probes"] = {"probes": len(brows), "hits": sum(r["positive_hit"] for r in brows), "detail": brows}
json.dump(result, open(args.out, "w"), ensure_ascii=False, indent=2)
print(json.dumps(result["recall_exam"]))
