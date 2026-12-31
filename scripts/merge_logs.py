"""Lay a run's saved files over the current checkout. Used by scripts/save.sh when a rebase fails.

CSV logs are merged row by row (main's rows first, then any of the run's rows main does not have).
Everything else under logs, state and docs is taken from the run, and so is the registry."""
import shutil
import sys
from pathlib import Path

keep = Path(sys.argv[1])
for src in sorted(p for d in ("logs", "state", "docs") for p in (keep / d).rglob("*") if p.is_file()):
    dst = Path(src.relative_to(keep))
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.suffix == ".csv" and dst.exists():
        mine, theirs = src.read_text().splitlines(), dst.read_text().splitlines()
        seen = set(theirs)
        dst.write_text("\n".join(theirs + [r for r in mine[1:] if r not in seen]) + "\n")
    else:
        shutil.copyfile(src, dst)
shutil.copyfile(keep / "registry.json", "bots/registry.json")
