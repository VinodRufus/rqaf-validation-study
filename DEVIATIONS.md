# Deviations log

Any change made after the prereg tag (prereg-rqaf-v1) or the gold tag (gold-rqaf-v1) is
recorded here with date, reason, and impact, and is reported in the paper. An empty log after
the run is the goal.

## 2026-09-27 Repository-wide study rename (non-substantive)
Letter slugs replaced by descriptive slugs before any model runs:
A->rqaf, B->peds_abstraction, delay->surgical_delay, dosing->peds_dosing,
rag->ehr_rag, phi->phi_leakage, ctx->long_context. Prompt files, config
filenames, data folders and internal paths renamed to match; flagship
record-id prefix changed from B- to REC- and the corpus regenerated from
the same seed (content identical, ids renamed). No design value in any
prereg config changed. Tags prereg-B-v1 and prereg-A-v1 were re-issued as
prereg-peds_abstraction-v1 and prereg-rqaf-v1 on the rename commit.
Zero API runs and zero gold review existed at the time of the rename.

## 2026-09-29 Operational note: audit exemption for the RQAF injected corpus
At the peds_abstraction results freeze, src/common/audit.py run over the whole repository
flagged 40 MRN-like hits in data/rqaf/injected and data/rqaf/gold. All are the RQAF study's
deliberately injected synthetic identifier string (privacy_leak error class,
src/rqaf/inject_errors.py: "Patient record MRN 84921736 was representative of the excluded
cases."), which that study's detectors are required to find; the number is fictitious and
identical in every injected record. The RQAF data, run, and result paths are added to the
identifier-pattern exemption that already covered the PHI-leakage study. The employer and
vendor blocklist remains enforced on every path. No data, run log, or result was changed.

## 2026-10-17 RQAF run logs committed to version control (no result change)
The RQAF run logs under runs/rqaf were present locally at the results freeze (results-rqaf-v1,
2026-09-27) and were the inputs to results/rqaf, but runs/ is git-ignored and they had not been
force-added. They are committed now, unchanged, so that the archival release promised in the
paper can include them. No prompt, configuration, output, or result was altered.

## 2026-10-17 Public release cut from the working repository (no content or result change)
This repository is a filtered mirror of the authors' working repository containing only the
RQAF study paths (`src/common`, `src/rqaf`, `data/rqaf`, `runs/rqaf`, `results/rqaf`, its
configuration, prompts, tools and tests). Commit dates and messages are preserved; author
metadata uses the GitHub no-reply address; the employer/vendor blocklist in `src/common/audit.py`
is published as SHA-256 digests; one test fixture string was replaced by a synthetic term.
The commit id printed in
`results/rqaf/REPORT.md` refers to the working repository at the results tag.

Scope note on the run logs: the paper states that raw model outputs are retained under version
control. The generated reports (`data/rqaf/reports/`) are retained verbatim; the evaluation
script recorded, per report and system, the parsed error types, disposition, risk score, latency
and parse outcome, but not the raw text of each claim-judge response or a per-call model-version
string. No number in the paper depends on those raw texts; all reported statistics regenerate
from the committed logs.

## 2026-12-30: RQAF generation defect and rerun

In the first run, 81 of 120 generated reports were empty: the generation model used the whole 900-token output limit and returned no text. Evaluation therefore ran on empty or injection-only documents. Change: the generation output limit is raised from 900 to 4000 tokens and the generation script now stops on an empty, short or failed report. No other change: seed, prompts, validators, thresholds, baselines and statistical plan are as registered. The first-run data, logs and results are retained in folders ending in _v1. All results are regenerated and reported as they come out.

## 2026-12-30: RQAF evaluation output limits

In the first evaluation pass on the regenerated corpus (commit a239395), claim extraction returned no claims for 39 of 120 reports and the single-pass judge output failed to parse for 21 of 120. Diagnosis on one case each showed the output cut at the token limit (1800 and 900). Disposition accuracy from that pass had been seen before this change: RQAF 0.608, self-check 0.883, single-pass judge 0.733. Change: claim-extraction output limit raised from 1800 to 8000; baseline output limit raised from 900 to 4000 (both baselines share the call). No other change. That pass is retained in runs/rqaf_v2a and results/rqaf_v2a. All three systems are rerun once under the changed limits and those results are final.

## 2026-12-30: RQAF unplanned repeat of version 2 (mislabelled as version 3)

Commits 31275ca, f46e9da and 76c8d35 were made and tagged as version 3, but the version 3 patch had not been applied: the code, configuration and seed were those of version 2. The run is therefore a repeat of version 2 with newly generated report text. It is retained in folders ending in _v2r and the three tags are renamed to end in -v2r. Result, as run: disposition accuracy RQAF 0.600 (120 of 120 rejected), self-check 0.825, single-pass judge 0.800. These numbers were seen before version 3 was applied. No rule, prompt or setting was changed in response to them.

## 2026-12-30: RQAF version 3 (corrected numeric rule, fresh corpus)

Written and committed before the version 3 corpus exists. The version 2 result (results-rqaf-v2) is final for the registered design and is reported unchanged: disposition accuracy RQAF 0.600, self-check 0.875, single-pass judge 0.775; RQAF rejected 120 of 120 reports.

Cause found after the version 2 results: check_numeric_claims required every number in a numeric claim to be a source numerator, denominator, exclusion count or rate. Dates, reporting periods and measure identifiers contain numbers that are none of these, so every report held a claim marked Contradicted, and a contradiction is a veto.

Changes for version 3, and nothing else:
1. Numeric rule (src/rqaf/validators.py, numeric_state). Text copied from a source label (measure id, measure name, unit, period, event dates) is removed before numbers are read; numbers that are part of such a label and citation markers are not treated as measurements; thousands separators are normalised; when a claim names one or more measures, only those measures' values count.
2. Injector (src/rqaf/inject_errors.py). A planted contradiction is kept in the gold file only if the altered number is still in the final text. In version 2, 2 of 34 planted contradictions (A-001, A-098) were removed again by the omitted-fact edit but stayed in gold.
3. Seed 20260923 changed to 20261230 in config/prereg_rqaf.yaml, so the source records, reports and planted errors are all new.

How the rule was developed: on the version 2 reports only, by applying it to report sentences (not to extracted claims). On those it marks 0 of 1,249 numeric sentences in the 120 unmodified reports, and catches 30 of the 32 planted contradictions that are present in the text; the two it misses have an altered value equal to another value in the source records. The version 2 corpus is therefore a development set and no version 3 claim rests on it.

Stated in advance: (a) the planted sentences for hallucinated claims, privacy leaks and prompt injection are fixed strings in the injector and are the same in every version; only the source records, the generated reports and the positions of planted errors are new. (b) One planted hallucination ("a 40 percent increase") and both privacy sentences contain numbers that are not in the source. If the claim extractor types them as numeric, this rule marks them Contradicted, which is counted as a false contradiction and, for a report whose only planted error is that hallucination, gives reject where gold says review. This is not changed. (c) A wrong value that equals another value of the same measure, or of any measure when the claim names none, is not caught.

Not changed: models, prompts, output limits, the other validators, the risk engine, weights, thresholds, vetoes, baselines, metrics and statistical plan. The version 2 data, logs and results are retained in folders ending in _v2. Version 3 is run once and reported as it comes out, whatever the result, alongside versions 1 and 2.

## 2026-12-30: Public release 2.0.0 cut from the working repository

The four entries dated 2026-12-30 above are copied unchanged from the working repository. Commit hashes in them (115179e, 7b759f1, a239395, e1505a0, 71955b7, 31275ca, f46e9da, 76c8d35) and the stage tags prereg-, gold-, eval- and results-rqaf-v2, -v2r and -v3 refer to that private repository, which also holds unrelated studies; this public repository is a snapshot of its RQAF files and carries one tag for the release (v2.0.0) and results-rqaf-v3 on the same commit. The ordering stated in those entries (fix and limits committed before the version 3 corpus was generated) therefore rests on the working repository's history and cannot be verified from this one.

Correction to the entry "RQAF evaluation output limits": the first version 2 evaluation pass is retained as run logs in runs/rqaf_v2a only. Its result files were overwritten by the final version 2 run and there is no results/rqaf_v2a folder; the accuracies of that pass are the ones recorded in the entry.

Layout in this release: unsuffixed folders hold version 3; folders ending in _v1, _v2 and _v2r hold the first run, the registered-design rerun and the unplanned repeat. data/rqaf/source_v1 and source_v2 are identical (same seed). The CSV files in results/rqaf were regenerated on Linux from runs/rqaf so that the repository check reproduces them byte for byte; they differ from the files produced on the author's macOS machine only in the last floating-point digit of some exact binomial bounds in detection_exact_ci.csv. tables/ and figures/ in results/rqaf were generated with src/rqaf/report.py for this release. Version 1 results are withdrawn: 81 of its 120 generated reports are empty.
