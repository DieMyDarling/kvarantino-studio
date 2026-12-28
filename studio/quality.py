"""Контроль движения ведущих и автономный отчёт проверки выпуска."""

import base64
import html
import subprocess
from pathlib import Path

import numpy as np

from .timing import FPS, tick_at


def frozen_segments(images: np.ndarray, turns: list, solo: bool) -> list:
    """Отмечаем подозрительно неподвижную область говорящего для ручного просмотра."""
    warnings = []
    # 270 × 96 соответствует полосе 1080 × 384 с головами ведущих.
    # Работаем с декодированным MP4. Смена картинки на мониторе не скроет зависание.
    for i, turn in enumerate(turns, 1):
        left, right = (
            (95, 175) if solo else ((38, 94) if turn["speaker"] == "a" else (153, 238))
        )
        start, stop = tick_at(turn["start"]), tick_at(turn["end"])
        window = 2 * FPS
        for n in range(start, stop - window + 1, FPS):
            block = images[n : n + window, :, left:right].astype(np.float32)
            if len(block) < window:
                raise ValueError("Incomplete actor frames")
            # Небольшие отличия неизбежны после сжатия. Ищем заметные изменения
            # хотя бы в небольшой группе пикселей, включая губы и глаза.
            changed = int(np.count_nonzero(np.ptp(block, axis=0) > 24))
            if changed < 12:
                warnings.append(f"Turn {i} at {n / FPS:.2f}s: check still speaker")
                break
    return warnings


def review_motion(movie: Path, turns: list, solo: bool) -> list:
    region = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            movie,
            "-an",
            "-vf",
            f"fps={FPS},crop=1080:384:0:886,scale=270:96:flags=area,format=gray",
            "-f",
            "rawvideo",
            "pipe:1",
        ]
    )
    return frozen_segments(np.frombuffer(region, np.uint8).reshape(-1, 96, 270), turns, solo)


def html_report(folder: Path, report: dict) -> None:
    # Встраиваем контактный лист, чтобы отчёт можно было открыть отдельно от проекта.
    sheet = base64.b64encode((folder / "check.jpg").read_bytes()).decode("ascii")
    title = html.escape(report["title"])
    rows = [
        ("Duration", f"{report['duration']:.3f} s"),
        ("Video frames", report["frames"]),
        ("Subtitle cues", report["captions"]),
        ("A/V duration difference", f"{report['driftMs']} ms"),
        ("Max turn onset error", f"{report['maxCueErrorMs']} ms"),
        ("Speech correlation", report["speech"]),
        ("Outro correlation", report["outro"] if report["outro"] is not None else "No outro"),
    ]
    items = "".join(f"<tr><th>{label}</th><td>{value}</td></tr>" for label, value in rows)
    flags = "".join(f"<li>{html.escape(x)}</li>" for x in report["motionWarnings"])
    status = "Review motion" if flags else "No still speaker flagged"
    output = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Kvarantino Studio</title>
<style>body{{max-width:960px;margin:5vh auto;padding:0 4vw;background:#100f23;color:#fff4e1;font:17px/1.55 system-ui}}h1{{line-height:1.15}}small,td{{color:#81edd5}}img,table{{width:100%}}th{{text-align:left}}td{{text-align:right;font-variant-numeric:tabular-nums}}th,td{{padding:.45em 0;border-bottom:1px solid #42375c}}code{{overflow-wrap:anywhere}}p{{color:#cfcae1}}</style>
<small>KVARANTINO STUDIO · OUTPUT CHECK</small><h1>{title}</h1>
<img alt="Opening, transition, story and final frames" src="data:image/jpeg;base64,{sheet}">
<h2>Stream and timing checks passed</h2><table>{items}</table>
<h2>{status}</h2><ul>{flags}</ul>
<p>Motion is a visual heuristic over two-second windows within each turn. Short turns are skipped. Check pronunciation, facial timing and jokes manually.</p>
<p>SHA-256 <code>{report["sha256"]}</code></p></html>"""
    (folder / "report.html").write_text(output, encoding="utf8")
