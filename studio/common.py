# Общий формат обмена сценариями и монтажными данными между Python и Node.js.
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_text(path):
    # Редакторы Windows иногда добавляют в начало файла метку BOM.
    return Path(path).read_text(encoding="utf-8-sig")


def load(path):
    return json.loads(read_text(path))


def save(path, value):
    # Сохраняем кириллицу в читаемом виде. NaN и бесконечности сломали бы JSON.parse.
    Path(path).write_text(
        json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
