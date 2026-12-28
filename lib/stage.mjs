// Положение камеры фиксировано во всех выпусках. Движутся отдельные слои студии.
import { cfg, coverFrames, samplesPerTick } from "./config.mjs";
import { compositeDesk } from "./cast.mjs";
import { execFileSync, spawn } from "node:child_process";
import { once } from "node:events";
import { writeFileSync, existsSync, mkdirSync } from "node:fs";
import assert from "node:assert/strict";
import * as standard from "./tv.mjs";
const [w, h] = cfg.frame,
  fps = cfg.logicalFps,
  { studio, captions: panel, output } = cfg;
// Декодируем неподвижный фон один раз. Каждый кадр получает собственную копию.
const src = execFileSync(
  "ffmpeg",
  [
    "-loglevel",
    "error",
    "-i",
    studio.plate,
    "-vf",
    "scale=" + w + ":" + h + ":flags=lanczos",
    "-pix_fmt",
    "rgba",
    "-f",
    "rawvideo",
    "-frames:v",
    "1",
    "pipe:1",
  ],
  { maxBuffer: w * h * 4 + 1000, windowsHide: true },
);
assert.equal(src.length, w * h * 4);
// Пересчитываем координаты исходной декорации шириной 941 пиксель в выходной размер.
const s = (x) => Math.round((x * 1080) / 941);
const px = (x, y) => 4 * (x + y * w);
const clamp = (v) => Math.min(255, Math.max(0, Math.round(v)));
function add(buf, x, y, col, a) {
  const i = px(x, y);
  for (let k = 0; k < 3; k++) buf[i + k] = clamp(buf[i + k] + col[k] * a);
}
function box(b, x, y, ww, hh, col, alpha = 1) {
  for (let j = y; j < y + hh; j++)
    for (let i = x; i < x + ww; i++) {
      const off = px(i, j);
      for (let c = 0; c < 3; c++) b[off + c] = clamp(b[off + c] * (1 - alpha) + alpha * col[c]);
    }
}
function halo(b, x, y, rx, ry, col, power) {
  for (let j = y - ry; j <= y + ry; j++)
    for (let i = x - rx; i <= x + rx; i++) {
      const f = 1 - ((i - x) / rx) ** 2 - ((j - y) / ry) ** 2;
      if (f > 0) add(b, i, j, col, power * f * f);
    }
}

// Рябь, дождь и огни остаются за прозрачными спрайтами ведущих.
const fx = studio.city;
let seed = fx.seed;
function rand() {
  seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
  return seed / 4294967296;
}
// Параметры капель задаём один раз. Их положение зависит только от номера кадра.
const drizzle = Array.from({ length: fx.rain }, () => [
  s(102 + rand() * 733),
  Math.floor(rand() * 402),
  2 + Math.floor(rand() * 7),
  4 + Math.floor(rand() * 13),
  0.08 + rand() * 0.23,
]);
function city(buf, n) {
  for (let y = s(929); y < s(1010); y += 3) {
    const level = 1 - fx.waterPulse + fx.waterPulse * Math.sin(y * 0.37 + n * 0.19);
    for (let x = s(119); x < s(831); x++) {
      const o = px(x, y);
      if (buf[o + 1] < 65 && buf[o] < 100) continue;
      for (let c = 0; c < 3; c++) buf[o + c] = clamp(src[o + c] * level);
    }
  }
  for (const [x, base, speed, len, alpha] of drizzle) {
    // Пропускаем участки оконных рам, чтобы капли оставались за окном.
    if ((x > s(309) && x < s(333)) || (x > s(400) && x < s(433))) continue;
    const yy = s(680) + ((base + speed * n) % 402);
    for (let j = 0; j < len; j++)
      if (yy + j < s(1019)) add(buf, x, yy + j, fx.rainColor, (alpha * j) / len);
  }
  for (const [x, y] of [
    [185, 847],
    [252, 839],
    [283, 833],
    [362, 829],
    [485, 844],
    [550, 769],
    [625, 795],
    [695, 840],
    [778, 834],
  ]) {
    const a = Math.max(0, Math.cos(n / 6 + x)) ** 3;
    if (a > 0.02) halo(buf, s(x), s(y), 8, 7, [250, 48, 84], fx.redBeaconStrength * a);
  }
  for (const [x, y, color] of [
    [34, 649, [15, 137, 236]],
    [901, 650, [245, 14, 170]],
  ])
    halo(buf, s(x), s(y), 32, 100, color, fx.neonPower + 0.1 * Math.sin(n / 8 + x));
}

// Центрируем весь блок строк относительно табло. Для двух строк центр лежит между ними.
function subtitles(cues, folder) {
  return cues
    .flatMap(([a, b, speaker, sz, ...rows], k) =>
      rows.map((txt, i) => {
        const y = panel.centerY + (i - (rows.length - 1) / 2) * (sz + panel.leading);
        // Текст передаём через отдельный файл с отключённой подстановкой выражений FFmpeg.
        const path = folder + "/line-" + k + "-" + i + ".txt";
        writeFileSync(path, txt);
        return (
          "drawtext=fontfile='" +
          panel.font +
          "':fontsize=" +
          sz +
          ":fontcolor=0x" +
          panel.colors[speaker] +
          ":textfile='" +
          path +
          "':expansion=none:x=(w-text_w)/2:y=" +
          y +
          "-(ascent+descent)/2+descent:shadowcolor=0x" +
          panel.shadow +
          ":shadowx=2:shadowy=3:enable='between(n," +
          a +
          "," +
          (b - 1) +
          ")'"
        );
      }),
    )
    .join(",");
}
// Экран принимает видеоряд или статичный кадр. В отсутствие обоих используем заставку.
function loadScreen(dir, total) {
  const file = dir + "/tv.mp4",
    still = dir + "/tv.png";
  if (!existsSync(file) && !existsSync(still)) return () => null;
  const [sw, sh] = studio.tv.size,
    stride = sw * sh * 3,
    video = existsSync(file);
  const src = execFileSync(
    "ffmpeg",
    [
      "-v",
      "error",
      "-i",
      video ? file : still,
      "-vf",
      (video ? "fps=" + fps + "," : "") + "scale=" + sw + ":" + sh + ":flags=neighbor",
      "-frames:v",
      String(video ? total : 1),
      "-pix_fmt",
      "rgb24",
      "-f",
      "rawvideo",
      "pipe:1",
    ],
    { maxBuffer: stride * total + 100, windowsHide: true },
  );
  assert(src.length >= stride, "Empty TV track");
  return (n) => {
    // Если видеоряд короче разговора, удерживаем последний доступный кадр.
    const i = Math.min(n * stride, src.length - stride);
    return { data: src.subarray(i, i + stride) };
  };
}
export async function render({ id, ep, timings, actors, cues, pictures, audio, proof }) {
  const { total } = timings,
    out = "out/" + id,
    tmp = ".work/" + id + "/text";
  mkdirSync(out, { recursive: true });
  mkdirSync(tmp, { recursive: true });
  const screen = loadScreen(audio, total);
  const draw = { box, add, halo };
  // Порядок слоёв задаёт перекрытия между декорацией, экраном, ведущими и столом.
  function frame(n) {
    const buf = Buffer.from(src),
      { p, info } = actors(n);
    city(buf, n);
    if (pictures?.television) pictures.television(buf, n, draw);
    else standard.screen(buf, n, draw, screen(n));
    compositeDesk(buf, p, n);
    if (!ep.solo) standard.desk(buf, n, draw);
    return { buf, info };
  }
  const input = [
    "-y",
    "-hide_banner",
    "-loglevel",
    "error",
    "-f",
    "rawvideo",
    "-vcodec",
    "rawvideo",
    "-pix_fmt",
    "rgba",
    "-s",
    w + "x" + h,
    "-r",
    String(fps),
    "-i",
    "pipe:0",
  ];
  const captions = subtitles(cues, tmp);
  // Для быстрой проверки композиции рендерим только выбранные позиции.
  if (proof) {
    const frames = ep.preview?.length
      ? ep.preview.map((t) => Math.round(t * fps))
      : Object.values(timings.turns).map((t) => Math.floor(((t.start + t.end) * fps) / 2));
    for (const n of frames) {
      assert(n >= 0 && n < total, "Preview outside episode");
      const { buf } = frame(n);
      const filter = tmp + "/preview.filter";
      writeFileSync(filter, captions.replaceAll("between(n,", "between(" + n + ","));
      execFileSync(
        "ffmpeg",
        [...input, "-filter_script:v", filter, "-frames:v", "1", out + "/frame-" + n + ".png"],
        { input: buf, windowsHide: true },
      );
    }
    console.log("Preview", frames.length, "frames in", out);
    return;
  }
  const graph = audio + "/encode.filter";
  const [x, y] = studio.tv.origin;
  const inputArgs = [...input, "-i", audio + "/master.wav", "-i", audio + "/cover.png"];
  // Обложку накладываем после перехода к 30 кадрам в секунду. Девять кадров дают 0,3 с.
  // Длительность звука задаём по исходным шагам анимации, по 3200 отсчётов каждый.
  const parts = [
    "[0:v]" + captions + ",fps=" + output.fps + ",format=yuv420p,setsar=1[base]",
    "[base][2:v]overlay=" +
      x +
      ":" +
      y +
      ":enable='lt(n," +
      coverFrames +
      ")',format=yuv420p,setsar=1[body]",
    "[1:a]apad,atrim=end_sample=" + total * samplesPerTick + ",asetpts=PTS-STARTPTS[voice]",
  ];
  let video = "[body]",
    sound = "[voice]";
  // Перед склейкой обнуляем метки отбивки. Для соло она длится 6 с, для диалога 5,8 с.
  if (ep.outro) {
    inputArgs.push("-i", "assets/endings/" + ep.ending + ".mp4");
    parts.push(
      "[3:v]fps=" + output.fps + ",setsar=1,format=yuv420p,setpts=PTS-STARTPTS[tail]",
      "[3:a]aresample=" +
        cfg.audio.sampleRate +
        ",atrim=end_sample=" +
        cfg.endingTicks[ep.ending] * samplesPerTick +
        ",asetpts=PTS-STARTPTS[end]",
      "[body][voice][tail][end]concat=n=2:v=1:a=1[v][a]",
    );
    video = "[v]";
    sound = "[a]";
  }
  writeFileSync(graph, parts.join(";\n"));
  const args = [
    ...inputArgs,
    "-filter_complex_script",
    graph,
    "-map",
    video,
    "-map",
    sound,
    "-c:v",
    output.video,
    "-crf",
    String(output.crf),
    "-preset",
    output.preset,
    "-threads",
    String(output.threads),
    "-c:a",
    output.audio,
    "-b:a",
    output.bitrate,
    "-ar",
    String(cfg.audio.sampleRate),
    "-movflags",
    "+faststart",
    out + "/" + id + ".mp4",
  ];

  const proc = spawn("ffmpeg", args, { stdio: ["pipe", "inherit", "inherit"], windowsHide: true });
  const done = once(proc, "close"),
    frames = [];
  let writeError;
  proc.stdin.on("error", (error) => {
    writeError = error;
  });
  // Ждём освобождения входного буфера FFmpeg, чтобы кадры не копились в памяти.
  for (let n = 0; n < total; n++) {
    const { buf, info } = frame(n);
    if (writeError) throw writeError;
    if (!proc.stdin.write(buf)) await once(proc.stdin, "drain");
    frames.push(info);
  }
  proc.stdin.end();
  assert.equal((await done)[0], 0);
  writeFileSync(
    out + "/animation.json",
    JSON.stringify({ fps, frames, subtitles: cues }, null, 2) + "\n",
  );
  console.log("Rendered", total, "animation frames in", out);
}
