"""Run all tests and write docs/test_results.csv (id, description, expected, actual)."""
import csv, os, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

suite = unittest.defaultTestLoader.discover(os.path.join(ROOT, "tests"), top_level_dir=ROOT)
def flat(s):
    for t in s:
        yield from flat(t) if isinstance(t, unittest.TestSuite) else [t]

tests = list(flat(suite))
result = unittest.TestResult()
unittest.TestSuite(tests).run(result)
bad = {t.id() for t, _ in result.failures + result.errors}

rows = []
for t in sorted(tests, key=lambda x: x.id().split(".")[-1]):
    name = t._testMethodName
    doc = (getattr(t, name).__doc__ or "").strip()
    kind = "Unit" if name.startswith("test_UT") else ("Integration" if "_IT" in name else "System")
    rows.append([name.split("_")[1], kind, doc, "Pass", "Fail" if t.id() in bad else "Pass"])
with open(os.path.join(ROOT, "docs", "test_results.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Test ID", "Level", "Description (expected behaviour)", "Expected", "Actual"]); w.writerows(rows)
print(f"{result.testsRun} run, {len(result.failures)} failed, {len(result.errors)} errors")
for t, tb in result.failures + result.errors: print(t, tb)
