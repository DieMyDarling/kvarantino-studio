import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import assert from "node:assert/strict";
// Разрешаем пути к ресурсам от корня проекта независимо от места запуска Node.js.
process.chdir(fileURLToPath(new URL("../", import.meta.url)));
export const json = (path) => JSON.parse(readFileSync(path, "utf8"));
export const cfg = json("format.json");
// Эти параметры зашиты в геометрию спрайтов и расчёт звука. Проверяем их до рендера.
assert.equal(cfg.format, "hrenovosti");
assert.equal(cfg.version, "1.1.0");
assert.equal(cfg.name, "Хреновости");
assert.equal(cfg.studio.tv.brand, cfg.name.toUpperCase());
assert.equal(cfg.label, cfg.name + " · Ночная студия");
assert.deepEqual(cfg.frame, [1080, 1920]);
assert.equal(cfg.logicalFps, 15);
assert.equal(cfg.cast.alex.headFixed, true);
assert.equal(cfg.cast.alex.name, "АЛЕКС");
assert.equal(cfg.audio.sourceRate, 24000);
assert.equal(cfg.audio.sampleRate, 48000);
assert.equal(cfg.audio.channels, 2);
assert.deepEqual(cfg.studio.tv.size, [198, 82]);
assert.equal(cfg.studio.tv.pixelScale, 4);
assert.deepEqual(cfg.cast.alex.headGrid, [216, 266]);
// Идентификатор становится именем рабочего каталога, поэтому разделители пути запрещены.
// Микшер и сборщик читают один формат. Дробный размер шага здесь недопустим.
export const samplesPerTick = cfg.audio.sampleRate / cfg.logicalFps;
export const coverFrames = Math.round(cfg.coverSeconds * cfg.output.fps);
assert(Number.isInteger(samplesPerTick) && samplesPerTick % 2 === 0);
assert.equal(cfg.output.fps % cfg.logicalFps, 0);
export const slug = (s) => {
  assert(/^[a-zA-Z0-9][a-zA-Z0-9_-]*$/.test(s ?? ""), "Invalid episode ID");
  return s;
};
