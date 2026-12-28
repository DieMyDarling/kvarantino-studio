"""Entry point. Only the explicit draft and voice commands access the network."""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

from .common import ROOT, load
from .screen import monitor
from .story import prepare, require, validate
from .verify import verify


def main():
    p = argparse.ArgumentParser(prog="python -m studio")
    p.add_argument("action", choices=["check", "render", "proof", "verify", "draft", "voice"])
    p.add_argument("source", type=Path, help="Episode directory, or a text file for draft")
    p.add_argument("--name", help="Output directory name under out/ and .work/")
    p.add_argument("--language", choices=["ru", "id"], default="ru", help="Language for draft")
    args = p.parse_args()
    src = args.source.resolve()
    os.chdir(ROOT)
    key = args.name or src.stem
    require(
        re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", key),
        "Use --name with letters, digits, hyphens and underscores",
    )
    if args.action == "draft":
        from .provider import draft

        return draft(src, ROOT / "drafts" / key, args.language)
    if args.action == "verify":
        return verify(key)
    ep = validate(load(src / "story.json"))
    if args.action == "voice":
        from .provider import voice

        return voice(src, ep)
    if args.action == "check":
        print(f"{key} · {len(ep['turns'])} turns · script OK")
        return
    work = ROOT / ".work" / key
    if not __debug__:
        raise RuntimeError("Run Python without -O to keep validation active")
    if args.action == "render":
        (ROOT / "out" / key / "verified.json").unlink(missing_ok=True)
    prepare(src, ep, work)
    subprocess.run([sys.executable, "-B", "lib/mix.py", key], check=True)
    tm = load(work / "takes.json")
    require(9 <= tm["total"] <= 15 * 300, "Expected 0.6 to 300 seconds")
    monitor(ep, tm, work)
    proof = args.action == "proof"
    subprocess.run(["node", "lib/render.mjs", key] + (["--proof"] if proof else []), check=True)
    if not proof:
        verify(key)


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        OSError,
        KeyError,
        RuntimeError,
        subprocess.CalledProcessError,
    ) as e:
        sys.exit(str(e))
