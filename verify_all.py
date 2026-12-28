# -*- coding: utf-8 -*-
"""Run every check of this package and compare with results/. Takes about four minutes, more on a busy computer.

  python verify_all.py                      checks that need no other files
  python verify_all.py <folder>             also reads the regulation again from the five files that
                                            data/sources.json lists. Keep that folder outside this
                                            package, because the checksums cover every file in it
"""
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = ["listed_parties", "control_list_shapes", "all_pairs", "part746", "mappings", "coarse_encodings", "independent_checks", "cross_domain_example", "shape_examples", "ontology_check", "competency_questions", "license_queries"]


def run(job):
    name, args = job
    a = time.time()
    p = subprocess.run([sys.executable, "-B", *args], cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return name, p.returncode, time.time() - a, p.stdout + p.stderr


if __name__ == "__main__":
    jobs = [(s, [f"evaluation/{s}.py"]) for s in STEPS] + [("checksums", ["make_checksums.py", "--check"])]
    if len(sys.argv) > 1:
        jobs.append(("readers", ["readers/check_readings.py", str(Path(sys.argv[1]).resolve())]))
    with ThreadPoolExecutor(3) as ex:
        out = list(ex.map(run, jobs))
    for name, code, sec, text in out:
        print(f"{'PASS' if code == 0 else 'FAIL'}  {name}  ({sec:.0f} s)")
        if code:
            print(text[-2000:])
    print("results/hermit.json is the stored result of a separate run and is not repeated here.")
    if len(sys.argv) == 1:
        print("The regulation was not read again (no folder given).")
    sys.exit(1 if any(code for _, code, _, _ in out) else 0)
