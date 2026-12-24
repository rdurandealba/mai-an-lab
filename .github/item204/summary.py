"""Lists every test in the JSON reports given, then the totals.

Fails when a report is missing or empty, or when a test named with
--must-run GROUP was skipped or did not run.
"""
import json
import os
import sys

args = sys.argv[1:]
must = None
if args[0] == "--must-run":
    must, args = args[1], args[2:]
total = {}
bad = []
for path in args:
    counts = {}
    suites, tests, prints, errors = {}, {}, {}, {}
    done = False
    lines = open(path, encoding="utf-8") if os.path.exists(path) else []
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if not isinstance(e, dict):
            continue
        kind = e.get("type")
        if kind == "suite":
            suites[e["suite"]["id"]] = os.path.basename(e["suite"]["path"] or "?")
        elif kind == "testStart":
            tests[e["test"]["id"]] = e["test"]
        elif kind == "print":
            prints[e["testID"]] = e["message"]
        elif kind == "error":
            errors.setdefault(e["testID"], str(e["error"]).splitlines()[:1])
        elif kind == "done":
            done = True
        elif kind == "testDone":
            t = tests[e["testID"]]
            failed = e["result"] != "success"
            if e.get("hidden") and not failed:
                continue
            what = "FAIL" if failed else "skip" if e.get("skipped") else "pass"
            counts[what] = counts.get(what, 0) + 1
            total[what] = total.get(what, 0) + 1
            why = ""
            if what == "skip":
                why = (t.get("metadata") or {}).get("skipReason") or prints.get(t["id"], "")
            elif failed:
                why = " ".join(errors.get(t["id"], []))
            print(f"{what}  {suites.get(t['suiteID'])}: {t['name']}{f'  [{why}]' if why else ''}")
            if must and t["name"].startswith(must):
                counts.setdefault("must", 0)
                counts["must"] += what == "pass"
                if what != "pass":
                    bad.append(f"{t['name']}: {what}")
    if not done:
        bad.append(f"{os.path.basename(path)}: no complete report")
    if must and not counts.get("must"):
        bad.append(f"no '{must}' test passed")
    elif must:
        print(f"'{must}' tests that ran and passed: {counts['must']}")
print("TOTAL", total)
sys.exit("\n".join(bad) if bad else 0)
