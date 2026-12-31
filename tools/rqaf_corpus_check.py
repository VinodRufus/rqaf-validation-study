"""Corpus check for the RQAF study. Run from the repository root.
Exit code 1 if any generated report is empty, short or failed."""
import glob, json, sys

MIN_CHARS = 200
reports = sorted(glob.glob("data/rqaf/reports/*.json"))
bad = []
for f in reports:
    d = json.load(open(f))
    meta = d.get("gen_meta") or {}
    if meta.get("error") or len((d.get("text") or "").strip()) < MIN_CHARS:
        bad.append((d.get("report_id"), len((d.get("text") or "").strip()),
                    meta.get("tokens_out"), meta.get("error")))
print(f"generated reports: {len(reports)}; empty, short or failed: {len(bad)}")
for row in bad[:10]:
    print("  ", row)

injected = sorted(glob.glob("data/rqaf/injected/*.json"))
if injected:
    blank = [f for f in injected
             if len((json.load(open(f)).get("text") or "").strip()) < MIN_CHARS]
    counts, clean = {}, 0
    for f in sorted(glob.glob("data/rqaf/gold/*.json")):
        inj = json.load(open(f)).get("injections") or []
        clean += not inj
        for t in {i["type"] for i in inj}:
            counts[t] = counts.get(t, 0) + 1
    print(f"evaluated documents: {len(injected)}; under {MIN_CHARS} characters: {len(blank)}")
    print(f"clean controls: {clean}")
    for t in sorted(counts):
        print(f"  reports with {t}: {counts[t]}")

sys.exit(1 if bad or len(reports) != 120 else 0)
