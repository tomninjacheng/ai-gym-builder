#!/usr/bin/env python3
"""Build dist/ai-gym-builder.zip, the file users upload to Claude.

The README's download link points at this zip on the latest GitHub release,
so attach it to every release.

Usage, from the repo root:
    python3 tools/build_zip.py

It holds the skill folder (SKILL.md, references/, assets/, scripts/, i18n/)
inside one top-level ai-gym-builder/ folder, which is what Claude's skill
upload expects. Caches, hidden files and any stray evals/ folder are left
out: users do not need them.
"""

import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skill", "ai-gym-builder")
ZIP_OUT = os.path.join(ROOT, "dist", "ai-gym-builder.zip")
KEEP = ("SKILL.md", "references/", "assets/", "scripts/", "i18n/")


def write_zip(out=None):
    out = out or ZIP_OUT
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for dirpath, dirnames, filenames in os.walk(SKILL):
            dirnames[:] = sorted(d for d in dirnames if d not in ("__pycache__", "evals") and not d.startswith("."))
            for fn in sorted(filenames):
                if fn.startswith(".") or fn.endswith(".pyc"):
                    continue
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, SKILL).replace(os.sep, "/")
                if rel.startswith(KEEP):
                    z.write(full, "ai-gym-builder/" + rel)
    return out


def main(argv=None):
    if argv if argv is not None else sys.argv[1:]:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    print("wrote %s" % os.path.relpath(write_zip(), ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
