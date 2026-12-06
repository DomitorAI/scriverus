"""Generate AI-scribe notes from ACI-Bench transcripts, as done for this study (frozen settings: no reasoning, temperature 0.7,
top_p 0.9, one note per transcript, no regeneration or selection, two alternating styles).
The notes generated for the study are already in data/scribe_notes/; regenerating will give similar but not identical notes.
Needs an OpenAI-compatible endpoint:
   set SCRIBE_BASE_URL=http://localhost:4000/v1   set SCRIBE_API_KEY=...   set SCRIBE_MODEL=qwen3.8-27b
   python scripts/generate_scribe_notes.py
Output: data/scribe_notes_regenerated/<id>.txt (ids and sets from data/scribe_notes_manifest.json)."""
import json, os, re, time, urllib.request
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
OUT = os.path.join(D, "scribe_notes_regenerated"); os.makedirs(OUT, exist_ok=True)
BASE = os.environ["SCRIBE_BASE_URL"].rstrip("/"); KEY = os.environ.get("SCRIBE_API_KEY", ""); MODEL = os.environ.get("SCRIBE_MODEL", "qwen3.8-27b")
STYLES = {
 "soap": "Write a complete clinical note in SOAP-like sections: CHIEF COMPLAINT, HISTORY OF PRESENT ILLNESS, REVIEW OF SYSTEMS, "
         "PAST MEDICAL HISTORY, MEDICATIONS, ALLERGIES, PHYSICAL EXAM, RESULTS, ASSESSMENT AND PLAN. Use full sentences in the HPI.",
 "concise": "Write a concise clinical note with sections: CC, HPI, EXAM, RESULTS, ASSESSMENT, PLAN. Use short bullet points.",
}
PROMPT = """You are an ambient AI medical scribe. Below is the transcript of a doctor-patient encounter (audio transcription).
{style}
Document only what was said or dictated in the encounter. Write in the professional style of a physician's note, ready for the
doctor to review and sign. Do not add any commentary outside the note.

TRANSCRIPT:
{transcript}

NOTE:"""
def llm(prompt):
    body = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "temperature": 0.7, "top_p": 0.9,
            "max_tokens": 6000, "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(BASE + "/chat/completions", json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    for k in range(5):
        try:
            ch = json.load(urllib.request.urlopen(req, timeout=1800))["choices"][0]
            return re.sub(r"<think>.*?</think>", "", ch["message"].get("content") or "", flags=re.S).strip()
        except Exception as e:
            print("retry", k, repr(e)[:80]); time.sleep(30)
    return ""
man = json.load(open(os.path.join(D, "scribe_notes_manifest.json"), encoding="utf-8"))
for cid, m in sorted(man.items()):
    of = os.path.join(OUT, cid + ".txt")
    if os.path.exists(of): continue
    tr = open(os.path.join(D, "aci_bench", "transcripts", cid + ".txt"), encoding="utf-8").read()
    note = llm(PROMPT.replace("{style}", STYLES[m["style"]]).replace("{transcript}", tr))
    if note: open(of, "w", encoding="utf-8").write(note + "\n"); print(cid, m["set"], m["style"], len(note))
