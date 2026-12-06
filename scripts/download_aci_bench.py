"""Download the ACI-Bench transcripts used by this project (github.com/wyim/aci-bench, data/challenge_data, CC BY 4.0).
Standard library only. Output: data/aci_bench/transcripts/<encounter_id>.txt
   python scripts/download_aci_bench.py"""
import csv, io, os, urllib.request
csv.field_size_limit(10 ** 8)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "aci_bench", "transcripts")
os.makedirs(OUT, exist_ok=True)
URL = "https://raw.githubusercontent.com/wyim/aci-bench/main/data/challenge_data/"
seen = set()
for split in ("train", "valid", "clinicalnlp_taskB_test1", "clinicalnlp_taskC_test2", "clef_taskC_test3"):
    raw = urllib.request.urlopen(urllib.request.Request(URL + split + ".csv", headers={"User-Agent": "scriverus"}), timeout=120).read()
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        eid = r.get("encounter_id") or r.get("id")
        if eid in seen: continue
        seen.add(eid)
        dia = (r.get("dialogue") or "").replace("\r", "")
        open(os.path.join(OUT, eid + ".txt"), "w", encoding="utf-8").write(dia.replace(" [", "\n[").strip() + "\n")
print("transcripts written:", len(seen))
