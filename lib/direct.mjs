import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { cfg, samplesPerTick } from "./config.mjs";
import { cast, solo } from "./cast.mjs";
// Позы задаются в секундах. Моргания и короткие движения отсчитываем в шагах анимации.
const frame = (t) => Math.round(t * cfg.logicalFps);
const blink = (n, t) => t.some((f) => n >= f && n < f + cfg.cast.lipsync.blinkFrames);
// Среднеквадратичный уровень определяет раскрытие рта. Перепады соседних значений
// помогают приблизительно отличить округлые гласные от шумных согласных.
const stride = samplesPerTick * cfg.audio.channels;
function spectrum(n, pcm) {
  let rms = 0,
    delta = 0,
    last = 0;
  // Один шаг содержит 3200 стереопар. Берём левый канал через пару, всего 1600 значений.
  for (let j = n * stride; j < (n + 1) * stride; j += 2 * cfg.audio.channels) {
    const v = pcm[j];
    rms += v * v;
    delta += (v - last) ** 2;
    last = v;
  }
  return [Math.sqrt(rms / (samplesPerTick / 2)), Math.sqrt(delta / (rms + 1))];
}

export function direct(ep, folder, timings, pictures) {
  const { turns, total } = timings;
  const track = readFileSync(folder + "/dialogue.wav");
  assert.equal(track.length, total * 12800 + 44, "Expected dry PCM16 stereo from the mixer");
  // Микшер пишет обычный PCM16 WAV. Пропускаем его 44-байтовый заголовок.
  const pcm = new Int16Array(track.buffer, track.byteOffset + 44, total * stride);
  // Привязываем реакции обоих актёров к фактическому началу речи, включая позу слушателя.
  const spoken = Object.values(turns);
  function poses(actor) {
    return spoken.map(({ speaker, start }, i) => {
      const row = ep.turns[i],
        speaking = speaker === actor;
      const a = speaking ? ["explain", 0, 0] : ["rest", 5, 2];
      const f = speaking ? ["accent", "surprised"] : ["fold", "skeptical"];
      return [i ? start : 0, ...(row[actor === "a" ? "alex" : "frog"] ?? (actor === "a" ? a : f))];
    });
  }
  // Явная дорожка поз имеет приоритет над позами из реплик.
  const A = ep.alex ?? poses("a"),
    F = ep.frog ?? poses("f"),
    looks = ep.lean ?? [];
  const periodic = (offset, period) =>
    Array.from(
      { length: Math.ceil(total / cfg.logicalFps / period) },
      (_, i) => offset + i * period,
    );
  const flight = spoken.filter((t) => t.speaker === "f").map((t) => t.start + 0.15);
  // До отрисовки проверяем порядок событий и наличие поз в атласах.
  for (const table of [A, F]) {
    assert(table?.[0]?.[0] === 0, "Pose tracks must start at zero");
    for (const [i, [t, pose]] of table.entries()) {
      assert(cfg.cast.poses.includes(pose) && (!i || t > table[i - 1][0]), "Check poses and order");
    }
  }
  for (const [, pose, eye, lip = 0] of A)
    assert(
      Object.values(cfg.cast.alex.eyes).includes(eye) &&
        Object.values(cfg.cast.alex.mouth).includes(lip),
      "Invalid eyes or mouth",
    );
  for (const [, pose, emotion] of F)
    assert(cfg.cast.frog.gaze.partner.includes(emotion), "Invalid emotion " + emotion);
  const sync = cfg.cast.lipsync,
    mouths = cfg.cast.alex.mouth;
  const ab = (ep.blinkAlex ?? periodic(1.22, sync.idleSeconds.alex)).map(frame);
  const fb = (ep.blinkFrog ?? periodic(0.74, sync.idleSeconds.frog)).map(frame);
  const impulses = (ep.nod ?? flight).map(frame);
  // Считаем уровни заранее, чтобы при выборе рта видеть и следующий кадр.
  const powers = Array.from({ length: total }, (_, n) => spectrum(n, pcm));
  let backing;
  return function actors(n) {
    // Берём середину шага. Между событиями сохраняется последняя заданная поза.
    const t = (n + 0.5) / cfg.logicalFps,
      [, ap, eye, base = 0] = A.findLast((k) => k[0] <= t),
      [, fp, fem] = F.findLast((k) => k[0] <= t);
    const sp = Object.values(turns).find((d) => t >= d.start && t < d.end)?.speaker;
    const [r, hi] = powers[n],
      imp = impulses.findLast((f) => f <= n);
    const nod = cfg.cast.frog.nodCurve[n - imp] ?? 0;
    const lean = looks.reduce(
      (v, [a, b, z]) => v + Math.round(z * Math.max(0, Math.min(1, (t - a) * 6, (b - t) * 6))),
      0,
    );
    // Короткий провал громкости между слогами тоже даёт возможность закрыть рот.
    const quiet =
      r < sync.quiet ||
      (r < sync.valley &&
        r < powers[n - 1]?.[0] * sync.valleyRatio &&
        r < powers[n + 1]?.[0] * sync.nextRatio);
    const round = hi < sync.roundSlope && r > sync.roundMin;
    const lip =
      sp !== "a"
        ? base
        : quiet
          ? mouths.closed
          : round
            ? mouths.round
            : r > sync.openAlex
              ? mouths.open
              : mouths.talk;
    const mouth =
      sp !== "f"
        ? "rest"
        : quiet
          ? "closed"
          : round
            ? "rounded"
            : r > sync.openFrog
              ? "open_wide"
              : hi > sync.stretch
                ? "stretched"
                : "open_small";
    // Когда говорит Алекс, лягушка сохраняет мимику слушателя.
    const energy = sp === "f" ? Math.min(1, r / sync.energy) : 0;
    const sprite = (ep.solo ? solo : cast)({
      front: ep.solo ? 1 + Math.max(0, cfg.cast.frog.gaze.camera.indexOf(fem)) : 0,
      sway: Math.round(3 * Math.sin(n / 57)),
      n,
      ap,
      eye,
      lip,
      fp,
      fem,
      mouth,
      nod,
      lean,
      energy,
      ablink: blink(n, ab),
      fblink: blink(n, fb),
    });
    // Для эффекта освобождения сцены запоминаем один опорный кадр.
    if (pictures?.release) {
      backing ??= cast({ ...sprite.info, ap: "explain", fp: "accent" }).p;
      pictures.release(sprite.p, n, backing);
    }
    return sprite;
  };
}
// Относительные метки субтитров переводим в номера кадров общего диалога.
export function subtitles(ep, { turns, total }) {
  const phrases =
    ep.captions ??
    ep.turns.flatMap((turn, i) => {
      const chunks = turn.captions ?? [
        [0, cfg.captions.defaultSize, ...(turn.lines ?? [turn.text])],
      ];
      return chunks.map((chunk) => [i + 1, ...chunk]);
    });
  const result = phrases.map(([id, delay, sz, ...lines], i) => {
    assert(
      turns[id] && turns[id].start + delay < turns[id].end,
      "Caption starts after spoken line " + id,
    );
    const next = phrases[i + 1],
      a = frame(turns[id].start + delay);
    // Интервал полуоткрытый. На кадре b уже появляется следующая подпись без наложения.
    const b = next ? frame(turns[next[0]].start + next[1]) : total;
    assert(
      delay >= 0 &&
        a >= 0 &&
        b > a &&
        b <= total &&
        lines.length &&
        lines.length <= cfg.captions.maxLines &&
        lines.every((l) => typeof l === "string" && l.trim()),
      "Check captions at " + i,
    );
    assert(Number.isInteger(sz) && sz >= 20 && sz <= 64, "Check font size");
    return [a, b, turns[id].speaker, sz, ...lines];
  });
  assert(
    Object.keys(turns).every((k) => phrases.some(([id]) => id === Number(k))),
    "Missing subtitle turn",
  );
  return result;
}
