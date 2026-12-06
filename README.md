<p align="center"><img src="assets/banner.png" alt="ScriVerus" width="720"></p>

# ScriVerus

**An open research prototype that checks notes written by AI medical scribes against the consultation transcript.**
*ScriVerus* comes from Latin *scriba* (scribe) + *verus* (true).

> **Status:** research prototype, not a medical device. Tested only on public datasets. No real patient data and no clinician review.
> **The verifier itself is not published.** This repository contains the evaluation: the AI-scribe notes generated for this study,
> the verifier's output on the final test, the blind labels, the reference annotations and the scripts that recompute every number below.

## The problem
AI scribes listen to the consultation and write the clinical note. The clinician is supposed to review it before signing, but
errors are easy to miss: something **omitted**, something **invented** (an exam that was never done, "no known allergies" when nobody
asked) or something **changed** (a symptom reversed, a wrong dose, the wrong side).

## What ScriVerus does
It reads the transcript next to the AI-written note and returns a short report:
- **Alarms:** few, only clear and important problems;
- **Review list:** the rest, for a quick look.

Every flag comes with the **exact quote** from the transcript or the note, so it can be confirmed or dismissed in seconds.
It is independent of the scribe vendor and is designed to run on a local open-weight model.

Example from the final test data:

| AI-scribe note | Transcript | Flag |
|---|---|---|
| "Denies chest pain." | "Only when I climb the stairs." | ⚠ Changed: contradicts the transcript |

## Final test (run once, criteria fixed in advance)
35 AI-scribe notes generated from ACI-Bench transcripts not used during development; system frozen before the run.
Each alarm was labeled **blind** by two independent AI reviewers (LLM-based, not clinicians); disagreements were resolved by a third.

| Criterion (fixed before the test) | Result | Met? |
|---|---|---|
| Alarms that are real and clinically relevant ≥ 70% | **68%** (21/31; Wilson 95% CI 50–81%) | ✗ |
| Lower bound of that interval ≥ 55% | 50% | ✗ |
| False alarms ≤ 0.1 per note | **0.03** (1 in 35 notes) | ✓ |
| Relevant errors found (alarms + review list) ≥ 60%, vs. two reference annotations made before the run | **80%** (12/15) and **70%** (19/27) | ✓ |

Agreement between the two blind reviewers: kappa 0.85 (2 disagreements out of 31).
Precision fell just short of the target (68% vs. 70%). Half of the alarms judged not relevant concern one ambiguous case – an
allergy status written in the note but never discussed – which the blind reviewers judged inconsistently. **The study was stopped
at this stage:** the next steps require what a public-data project cannot provide – real clinical data, review by practicing
clinicians and a larger test set.

Recompute everything with:
```
python scripts/score_final_test.py
```

## What is in this repository
```
data/scribe_notes/                 105 AI-scribe notes generated for this study (dev 20, validation 50, final test 35)
data/scribe_notes_manifest.json    set and style of each note
results/final_test/
  system_output.jsonl              verifier output per note (alarms and review list, with quotes)
  blind_alarm_items.jsonl          the 31 alarms as shown to the blind reviewers
  key.json                         alarm id -> note, channel
  labels_A.json, labels_B.json     blind reviewer labels
  labels_C_adjudicator.json        adjudication of disagreements
  labels_final_adjudicated.json    final labels
  reference_R1.json, _R2.json      independent reference annotations of errors in the 35 notes
  labeling_guide.md                labeling guide used by the reviewers
scripts/
  download_aci_bench.py            downloads the ACI-Bench transcripts
  generate_scribe_notes.py         regenerates AI-scribe notes with the same frozen settings
  score_final_test.py              recomputes the final-test numbers
```
The same data is also on Hugging Face, with a data viewer: https://huggingface.co/datasets/DomitorAI/scriverus-eval

Transcripts are not copied here: download them from the source with `scripts/download_aci_bench.py`.
Label values: REAL-RELEVANT, REAL-MINOR, PEDANTIC (technically true, no clinical effect), FALSE, UNVERIFIABLE.

## Setup used
- **Model:** Qwen3.8-27B (open-weight), run locally. Same model family for the scribe and the verifier (see limitations).
- **Data:** public datasets only (see `ATTRIBUTION.md`).
- **Process:** separate development, validation and final-test sets; criteria fixed before the final test; final test run once.

## Others working on this
| Who | What they do | What they check / report | ScriVerus, compared |
|---|---|---|---|
| Composo – Fox et al., NeurIPS 2026 (OmissionBench) | Research: LLM judges for omissions | Best reported: **36.9%** of omissions detected, with **6.2%** of clean notes flagged | **59%** of critical omissions found (alarms + review list), with ~5–7% of clean notes flagged – on a 40-consultation development subset of OmissionBench* |
| VeriFact – Stanford (NEJM AI) | Research: checks note statements against the medical record | ~93% agreement with clinicians; **does not detect omissions** | Also looks for omissions and for invented exams |
| Abridge – Linked Evidence | Feature inside a commercial scribe | Shows the source of what is **written**; does not look for what is missing; no public numbers | Vendor-independent; looks for omissions too |
| Amplif.AI | Review by humans | – | Automatic, on every note |
| GraydeAI | 22-criterion evaluation rubric | Evaluation tool, not a per-note check | A check on every note |

\* Not directly comparable: different models (ScriVerus: one 27B open-weight model; OmissionBench judges: commercial models), a
development subset (not the full benchmark) and the definition used by ScriVerus (critical omissions). These development numbers
cannot be recomputed from this repository; only the final test can.

## What ScriVerus adds
- **Omitted + invented + changed, on every note.** Among publicly described tools, no other automatic tool checks all three.
- **Every flag has an exact quote**, so checking it takes seconds.
- **Few false alarms:** 0.03 per note on the final test.
- **Independent of the scribe vendor.**
- **Designed to run locally on an open-weight model**, so patient data does not have to leave the server.
- **Transparent evaluation:** criteria fixed in advance, blind labeling, failures reported, final-test data published.

## Limitations
- Public, simulated consultations only. **No access to real clinical data.**
- **No clinician has validated the results.** The reviewers are LLMs.
- AI-scribe notes were generated by the same model family as the verifier; commercial scribes were not tested.
- Public transcripts are clean; speech-recognition errors from practice were not tested.
- Small samples (31 alarms on the final test) and wide confidence intervals.
- **Not a medical device.** It does not replace the clinician's review.

## License and attribution
- Scripts: Apache License 2.0 (see `LICENSE` and `NOTICE`). If you redistribute or adapt them, keep the `NOTICE` and mark your changes.
- Generated notes, labels, references and verifier output: CC BY 4.0. Credit "ScriVerus by DomitorAI" with a link to this
  repository and indicate any changes. They are derived from ACI-Bench (CC BY 4.0); see `ATTRIBUTION.md`.

## How to cite
Use the "Cite this repository" button on GitHub (from `CITATION.cff`), or:
> DomitorAI (2026). *ScriVerus: an open research prototype for checking AI-scribe clinical notes against the consultation
> transcript – evaluation data and scripts.* https://github.com/DomitorAI/scriverus

## About and collaboration
ScriVerus is independent research by DomitorAI. The verifier itself is not published.
Taking it further – testing on real clinical data with clinician review – needs a setting an independent project does not have.
**I am open to joining a research group, health system or AI-scribe team that works with real clinical data:**
DomitorAI@outlook.com.

Pull requests are disabled. Feedback is welcome through Issues.
