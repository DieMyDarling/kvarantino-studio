"""Точка входа. Только команды draft и voice обращаются к внешнему провайдеру."""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

from .common import ROOT, load
from .screen import monitor
from .story import prepare, require, validate
from .timing import FPS
from .verify import verify


def main():
    p = argparse.ArgumentParser(prog="python -m studio")
    p.add_argument("action", choices=["check", "render", "proof", "verify", "draft", "voice"])
    p.add_argument("source", type=Path, help="Episode directory, or a text file for draft")
    p.add_argument("--name", help="Output directory name under out/ and .work/")
    p.add_argument("--language", choices=["ru", "id"], default="ru", help="Language for draft")
    args = p.parse_args()
    # Сначала разрешаем путь из каталога пользователя. Дочерние процессы
    # ищут библиотеку и ресурсы уже относительно корня студии.
    src = args.source.resolve()
    os.chdir(ROOT)
    # Один ключ связывает временные дорожки, кадры и итоговый MP4.
    # Ограничиваем его одним именем каталога без разделителей пути.
    key = args.name or src.stem
    require(
        re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", key),
        "Use --name with letters, digits, hyphens and underscores",
    )
    # Откладываем импорт сетевого клиента до явного запроса на генерацию.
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
    # Если сборка оборвётся, у нового ролика не должно остаться отчёта от предыдущего.
    if args.action == "render":
        (ROOT / "out" / key / "verified.json").unlink(missing_ok=True)
    prepare(src, ep, work)
    # Микшер измеряет длительность после обработки голосов. На этой же шкале
    # строим сценки на мониторе и анимируем ведущих в Node.js.
    subprocess.run([sys.executable, "-B", "lib/mix.py", key], check=True)
    tm = load(work / "takes.json")
    require(0.6 * FPS <= tm["total"] <= FPS * 300, "Expected 0.6 to 300 seconds")
    monitor(ep, tm, work)
    # В режиме proof сохраняем только контрольные кадры. Проверять MP4 пока рано.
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
