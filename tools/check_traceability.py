"""Check that the manual test cases and the automated tests agree, and print the numbers.

    python tools/check_traceability.py

Exit code 1 when a test case points at an automated test that does not exist, or at a defect
report that does not exist."""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASE_RE = re.compile(r"^## (TC-[A-Z]+-\d+) ", re.MULTILINE)
REF_RE = re.compile(r"^- `([^`]+\.py)::([A-Za-z0-9_]+)`", re.MULTILINE)
DEFECT_RE = re.compile(r"\*\*Defect:\*\* \[([A-Z\-0-9a-z]+)\]")
STATUS_RE = re.compile(r"\*\*Status:\*\* ([^·\n]+)")


def main() -> int:
    problems: list[str] = []
    totals: Counter = Counter()
    per_module: dict[str, Counter] = {}

    for path in sorted((ROOT / "02-test-cases").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        blocks = re.split(r"(?m)^## ", text)[1:]
        counter: Counter = Counter()
        for block in blocks:
            case_id = block.split(" ", 1)[0]
            status = STATUS_RE.search(block).group(1).strip()
            counter["cases"] += 1
            totals["cases"] += 1
            if status.startswith("Automated"):
                counter["automated"] += 1
                totals["automated"] += 1
            if "known defect" in status:
                totals["known_defects"] += 1
            if status.startswith("Manual") or status.startswith("Observed"):
                counter["manual"] += 1
                totals["manual"] += 1
            for file, function in REF_RE.findall(block):
                target = ROOT / file
                if not target.exists():
                    problems.append(f"{case_id}: {file} does not exist")
                elif not re.search(rf"def {function}\b", target.read_text(encoding="utf-8")):
                    problems.append(f"{case_id}: {file} has no test named {function}")
            for defect in DEFECT_RE.findall(block):
                if not (ROOT / "03-bug-reports" / f"{defect}.md").exists():
                    problems.append(f"{case_id}: report {defect}.md does not exist")
            if status.startswith("Automated") and not REF_RE.search(block):
                problems.append(f"{case_id}: marked automated but lists no test")
        per_module[path.stem] = counter

    tests = Counter()
    for folder in ("api-tests", "security-tests", "ui-tests"):
        for file in (ROOT / folder).glob("test_*.py"):
            tests[folder] += len(re.findall(r"^def test_", file.read_text(encoding="utf-8"), re.MULTILINE))

    print("Test cases by module")
    for name, counter in per_module.items():
        print(f"  {name:10} cases {counter['cases']:3}  automated {counter['automated']:3}  manual {counter['manual']:3}")
    print(f"  {'TOTAL':10} cases {totals['cases']:3}  automated {totals['automated']:3}  manual {totals['manual']:3}")
    print("Automated test functions:", dict(tests), "total", sum(tests.values()))
    defects = len(list((ROOT / "03-bug-reports").glob("BUG-*.md")))
    print("Bug reports:", defects)
    for problem in problems:
        print("ERROR:", problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
