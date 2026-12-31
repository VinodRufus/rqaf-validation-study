# RQAF Validation Study

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23443782.svg)](https://doi.org/10.5281/zenodo.23443782)

Code, synthetic data, run logs, and results for the paper

> **A Robust Quality Assurance Framework for Validating Generative AI Outputs in Healthcare Quality Reporting**
> Vinod Rufus Motani and Bharathi Sesha Sai Varanasi

Everything here is synthetic. No real patient data, protected health information, or
institutional material was used at any stage.

## Status of the results (read this first)

The study was run in three versions. **Version 1, the basis of release 1.0.x, is withdrawn**: the
generation model spent its whole 900-token output limit on 81 of 120 reports and returned no text,
so most evaluated documents were blank or held only injected sentences. Versions 2 and 3 were run on
complete reports. Every run is kept here, including the ones that went badly.

| Run | What it was | RQAF | Self-check | Single-pass judge |
|---|---|---|---|---|
| Version 1 (withdrawn) | registered design; 81 of 120 reports empty | 0.650 | 0.558 | 0.558 |
| Version 2 | registered design, output limits raised | 0.600 | 0.875 | 0.775 |
| Version 2 repeat | same code and seed, newly generated text (unplanned) | 0.600 | 0.825 | 0.800 |
| Version 3 | corrected numeric rule, fresh corpus (seed 20261230) | 0.883 | 0.842 | 0.758 |

Values are disposition accuracy on 120 reports. In Version 2 RQAF rejected all 120 reports: its
numeric rule treated dates, reporting periods and digits in measure identifiers as measurements,
marked such claims Contradicted, and a contradiction is a veto. In Version 3 the difference between
RQAF and the single-pass judge is significant (exact McNemar, Holm p = 0.008); the difference
between RQAF and the self-check is not (p = 0.33). `DEVIATIONS.md` records each change and what had
been seen before it was made.

## Folders by version

| Version | Data | Run logs | Results |
|---|---|---|---|
| 3 (current) | `data/rqaf/{source,reports,injected,gold}` | `runs/rqaf` | `results/rqaf` |
| 2 repeat | `data/rqaf/*_v2r` | `runs/rqaf_v2r` | `results/rqaf_v2r` |
| 2 | `data/rqaf/*_v2` | `runs/rqaf_v2`, first pass in `runs/rqaf_v2a` | `results/rqaf_v2` |
| 1 (withdrawn) | `data/rqaf/*_v1` | `runs/rqaf_v1` | `results/rqaf_v1` |

The code in `src/rqaf` is the Version 3 code. Versions 2 and 2 repeat used the same code except
for the numeric rule in `validators.py`, the gold check in `inject_errors.py` and the seed; Version 1
additionally used output limits of 900 (generation and baselines) and 1,800 (claim extraction)
tokens. Release 1.0.1 holds the Version 1 code exactly.

## Tags

| Tag | Meaning |
|---|---|
| `prereg-rqaf-v1`, `gold-rqaf-v1`, `results-rqaf-v1` | Version 1 design, corpus and results (withdrawn) |
| `v1.0.0`, `v1.0.1` | public releases of Version 1 |
| `results-rqaf-v3`, `v2.0.0` | this release: all versions, Version 3 current |

The stage tags for Versions 2 and 3 exist in the author's private working repository, which also
holds unrelated studies; see the last entry of `DEVIATIONS.md`.

## Layout

- `config/prereg_rqaf.yaml` - study configuration (corpus design, injection mix, thresholds, models, metrics, statistics); Version 3 differs from the registered file only in the study name and the seed
- `prompts/` - the exact generation, claim-extraction and judge prompts (unchanged in every version)
- `src/rqaf/` - `make_source.py`, `generate_reports.py`, `inject_errors.py` (seeded, logged injection), `validators.py` (rule-based validators, claim judge, risk engine and disposition), `baselines.py` (LLM self-check, single-pass judge), `evaluate.py`, `report.py`
- `src/common/` - provider adapters (`runner.py`), statistics (`stats.py`), identifier/institution audit (`audit.py`)
- `tools/rqaf_corpus_check.py` - stops with an error if any generated report is empty, short or failed; run it before evaluation
- `tools/rqaf_stats.py`, `tools/rqaf_secondary_stats.py` - pre-registered and declared secondary statistics (offline; they read the unsuffixed folders)
- `tests/` - unit tests, including `test_rqaf_numeric_v3.py` for the corrected rule; `DEVIATIONS.md` - the change log

## Reproduce

```
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests/ -q
python src/common/audit.py                 # identifier and institution audit: must print 0 finding(s)
python tools/rqaf_corpus_check.py          # must print: generated reports: 120; empty, short or failed: 0
python tools/rqaf_stats.py                 # bootstrap CIs, exact McNemar with Holm, AUC CI  -> results/rqaf/*.csv
python tools/rqaf_secondary_stats.py       # class-level metrics, exact binomial CIs, semantic-critical ROC
python src/rqaf/report.py                  # detection table and the ROC figure
```

Every CSV result for Version 3 regenerates from the run logs. On Linux (including the GitHub
Actions check) the files are byte-identical. On macOS, `detection_exact_ci.csv` differs in the last
floating-point digit of some exact binomial bounds. `figures/fig_roc.png` re-renders with the same
content; the PNG bytes differ across matplotlib versions. To recompute an earlier version, copy its
folders over the unsuffixed ones in a scratch copy of the repository. Re-running
`src/rqaf/evaluate.py --system ...` needs API keys in `.env` (see `.env.example`) and produces new
model outputs.

## What the run logs do and do not contain

The logs hold the per-report outcome of each system (the parsed error types, the disposition,
the RQAF risk score, latency and whether the output parsed). The generated reports in
`data/rqaf/reports*` are the raw generation-model outputs. The evaluation script did not write
the raw text of the extracted claims or of the individual claim-judge responses, so those cannot
be inspected here.

## Limits

All data are synthetic. The seeded sentences for hallucinated claims, privacy leaks and
prompt-injection artifacts are fixed strings in `src/rqaf/inject_errors.py` and are the same in
every version. The corrected numeric rule was developed on Version 2 reports. Version 3 is a single
run on 120 reports. The score thresholds of 40 and 70 decided no outcome in any run.

## Licences

Code: MIT (`LICENSE`). Data, run logs and results: CC BY 4.0 (`LICENSE-DATA`). Cite with `CITATION.cff`.

## Archival release

This repository is archived on Zenodo. Concept DOI (always resolves to the latest version): https://doi.org/10.5281/zenodo.23443782. Version DOI for v1.0.1 (Version 1 only, withdrawn results): https://doi.org/10.5281/zenodo.23443783. Version DOI for v2.0.0 (all versions, Version 3 current): https://doi.org/10.5281/zenodo.25822114.
