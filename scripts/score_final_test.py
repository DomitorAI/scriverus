"""Recompute the final-test numbers from the published files (results/final_test/).
- precision of alarms: share of REAL-RELEVANT labels after adjudication, with Wilson 95% interval;
- false alarms per note (35 notes);
- agreement between blind labelers A and B (Cohen's kappa on relevant / not relevant);
- recall: share of RELEVANT errors in the reference annotations (R1, R2) covered by an alarm or a review-list item
  (automatic match on word overlap between the reference quote and the item's quotes/description).
   python scripts/score_final_test.py"""
import json, math, os, re
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "final_test")
L = lambda n: json.load(open(os.path.join(F, n), encoding="utf-8"))
A, B, ADJ = L("labels_A.json"), L("labels_B.json"), L("labels_final_adjudicated.json"); NOTES = 35
rel = lambda x: x == "REAL-RELEVANT"; ks = sorted(ADJ); n = len(ks)
def wilson(x, n, z=1.96):
    p = x / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h
x = sum(rel(ADJ[k]) for k in ks); lo, hi = wilson(x, n); n_false = sum(ADJ[k] == "FALSE" for k in ks)
print(f"alarms {n} on {NOTES} notes | relevant {x}/{n} = {100*x/n:.0f}% (Wilson 95% {100*lo:.0f}-{100*hi:.0f}%) | false {n_false} = {n_false/NOTES:.2f}/note")
a1 = sum(rel(A[k]) for k in ks); b1 = sum(rel(B[k]) for k in ks)
po = sum(rel(A[k]) == rel(B[k]) for k in ks) / n; pe = (a1/n)*(b1/n) + (1-a1/n)*(1-b1/n)
print(f"labelers A/B: agreement {100*po:.0f}% | kappa {(po-pe)/(1-pe):.2f}")
toks = lambda s: {w for w in re.sub(r"[^a-z0-9 ]", " ", (s or "").lower()).split() if len(w) > 2}
out = {json.loads(l)["note_id"]: json.loads(l) for l in open(os.path.join(F, "system_output.jsonl"), encoding="utf-8")}
def cover(q, items):
    t = toks(q)
    return any(t and len(t & (toks(i["note_quote"]) | toks(i["transcript_quote"]) | toks(i["issue"]))) >= max(min(2, len(t)), 0.5 * len(t)) for i in items)
for rn in ("R1", "R2"):
    ref = L(f"reference_{rn}.json"); tot = al = both = 0
    for cid, errs in ref.items():
        r = out.get(cid, {"alarms": [], "review_list": []})
        for e in errs:
            if e["severity"] != "RELEVANT": continue
            tot += 1; a = cover(e["quote"], r["alarms"]); al += a; both += a or cover(e["quote"], r["review_list"])
    print(f"recall {rn}: relevant errors {tot} | in alarms {al} ({100*al/max(1,tot):.0f}%) | in alarms or review list {both} ({100*both/max(1,tot):.0f}%)")
