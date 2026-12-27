# -*- coding: utf-8 -*-
"""Write SHA256SUMS, or compare every file with it.

  python make_checksums.py           write
  python make_checksums.py --check   compare; exit code 1 when a file differs, is missing or is new
"""
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = {"__pycache__", ".git", ".venv", "venv", ".idea", ".vscode", "SHA256SUMS", ".DS_Store"}


def files():
    return {p.relative_to(HERE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(HERE.rglob("*")) if p.is_file() and not SKIP & set(p.relative_to(HERE).parts)}


if __name__ == "__main__":
    now, path = files(), HERE / "SHA256SUMS"
    if "--check" not in sys.argv:
        path.write_text("".join(f"{h}  {n}\n" for n, h in now.items()), encoding="utf-8", newline="\n")
        print(len(now), "files written to SHA256SUMS")
        sys.exit(0)
    kept = {n: h for h, n in (line.split("  ", 1) for line in path.read_text(encoding="utf-8").splitlines())}
    bad = sorted(n for n in now.keys() | kept.keys() if now.get(n) != kept.get(n))
    print("SHA256SUMS:", f"{len(kept)} files the same" if not bad else f"different: {bad}")
    sys.exit(1 if bad else 0)
