"""Замеряем локальную сборку вместе с дочерними процессами Node и FFmpeg."""

import argparse
import json
import platform
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from statistics import median

import psutil

ROOT = Path(__file__).resolve().parents[1]


def measure(source: Path, key: str) -> dict:
    cmd = [sys.executable, "-m", "studio", "render", str(source), "--name", key]
    peak = 0
    cpu = {}
    start = time.perf_counter()
    with subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.DEVNULL) as run:
        parent = psutil.Process(run.pid)
        while run.poll() is None:
            rss = 0
            try:
                members = [parent, *parent.children(recursive=True)]
            except psutil.NoSuchProcess:
                break
            for proc in members:
                try:
                    rss += proc.memory_info().rss
                    times = proc.cpu_times()
                    cpu[proc.pid] = times.user + times.system
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            peak = max(peak, rss)
            time.sleep(0.1)
        if run.wait():
            raise RuntimeError("Render failed")
    elapsed = time.perf_counter() - start
    info = json.loads((ROOT / "out" / key / "verified.json").read_text("utf8"))
    # Опрос пропускает короткие процессы. Сумма RSS может учитывать общие страницы дважды.
    return {
        "seconds": round(elapsed, 2),
        "peak_rss_mib": round(peak / 2**20),
        "sampled_cpu_seconds": round(sum(cpu.values()), 2),
        "duration": info["duration"],
        "sha256": info["sha256"],
        "frames": info["frames"],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, nargs="?", default=Path("examples/ru"))
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("At least one run is required")
    # Уникальное имя не пересекается с пользовательским выпуском.
    dest = ROOT / "out"
    dest.mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="bench-", dir=dest))
    runs = [measure(args.source.resolve(), folder.name) for _ in range(args.runs)]
    report = {
        "python": platform.python_version(),
        "system": platform.system(),
        "cpu": platform.processor(),
        "logical_cpus": psutil.cpu_count(),
        "node": subprocess.check_output(["node", "-v"], text=True).strip(),
        "ffmpeg": subprocess.check_output(["ffmpeg", "-version"], text=True)
        .splitlines()[0]
        .split(" Copyright")[0],
        "runs": runs,
        "median_seconds": median(r["seconds"] for r in runs),
        "identical": len({r["sha256"] for r in runs}) == 1,
    }
    (folder / "benchmark.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(folder.name, json.dumps(report))


if __name__ == "__main__":
    main()
