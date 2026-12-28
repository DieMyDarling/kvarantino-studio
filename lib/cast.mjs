import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import assert from "node:assert/strict";
import { cfg, json } from "./config.mjs";
const { frog, alex } = cfg.cast;
// Все исходные изображения читаем в одном формате RGBA с четырьмя байтами на пиксель.
function read(path) {
  const data = readFileSync(path),
    width = data.readUInt32BE(16),
    height = data.readUInt32BE(20);
  const pixels = execFileSync(
    "ffmpeg",
    ["-v", "error", "-i", path, "-frames:v", "1", "-pix_fmt", "rgba", "-f", "rawvideo", "pipe:1"],
    { maxBuffer: width * height * 4 + 1024, windowsHide: true },
  );
  assert.equal(pixels.length, width * height * 4);
  return { data: pixels, width, height };
}
const image = (width, height) => ({ width, height, data: Buffer.alloc(width * height * 4) });
const rgba = (value) => (Number.parseInt(value, 16) * 256 + 255) >>> 0;
const at = (p, x, y) => p.data.readUInt32BE(4 * (p.width * y + x));
export const split = (input, cols, rows, base = "") => {
  // Границы спрайта ищем по связной области. Так выступающая за ячейку бита останется целой.
  const p = read(input),
    w = p.width,
    h = p.height;
  const mask = new Uint8Array(w * h),
    stack = new Uint32Array(w * h),
    boxes = [];
  // Выделяем непрозрачные пиксели без бирюзового фона, затем обходим их по четырём соседям.
  for (let n = 0; n < w * h; n++) {
    const [r, g, b, a] = p.data.subarray(n * 4, n * 4 + 4);
    const key = g - r > 33 && b - r > 33 && b > g * 0.7;
    if (key || a < 128) p.data.writeUInt32BE(0, n * 4);
    else mask[n] = 1;
  }
  for (let n = 0; n < w * h; n++) {
    if (!mask[n]) continue;
    let k = 1,
      count = 0,
      l = w,
      t = h,
      r = 0,
      b = 0;
    const visit = (i) => {
      if (mask[i]) {
        stack[k++] = i;
        mask[i] = 0;
      }
    };
    stack[0] = n;
    mask[n] = 0;
    while (k) {
      const i = stack[--k],
        x = i % w,
        y = Math.floor(i / w);
      count++;
      l = Math.min(l, x);
      r = Math.max(r, x);
      t = Math.min(t, y);
      b = Math.max(b, y);
      if (x > 0) visit(i - 1);
      if (x < w - 1) visit(i + 1);
      visit(i + w);
      visit(i - w);
    }
    // Мелкие изолированные точки после удаления фона не считаем самостоятельными позами.
    if (count > ((w * h) / (cols * rows)) * 0.035) boxes.push([l, t, r - l + 1, b - t + 1]);
  }
  const index = ([x, y, a, b]) =>
    Math.floor(((y + b / 2) * rows) / h) * cols + Math.floor(((x + a / 2) * cols) / w);
  boxes.sort((a, b) => index(a) - index(b));
  assert.deepEqual(
    boxes.map(index),
    Array.from({ length: cols * rows }, (_, i) => i),
    input + ": " + JSON.stringify(boxes),
  );
  return boxes.map(([x, y, w, h]) => copy(image(w, h), p, 0, 0, [x, y, w, h]));
};
export function copy(
  dest,
  src,
  dx = 0,
  dy = 0,
  rect = [0, 0, src.width, src.height],
  opaque = true,
) {
  const [sx, sy, w, h] = rect;
  assert(
    dx >= 0 &&
      dy >= 0 &&
      dx + w <= dest.width &&
      dy + h <= dest.height &&
      sx >= 0 &&
      sy >= 0 &&
      sx + w <= src.width &&
      sy + h <= src.height,
    "clipping " + [dx, dy, sx, sy, w, h, src.width, src.height, dest.width, dest.height],
  );
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const c = at(src, x + sx, y + sy);
      if (opaque || c) dest.data.writeUInt32BE(c, 4 * ((y + dy) * dest.width + x + dx));
    }
  return dest;
}

// Ближайший цвет палитры ищем по расстоянию в RGB. Для прозрачности сохраняем нулевое значение.
export function palette(hex) {
  const colors = hex.map((s) => [rgba(s), ...[...Buffer.from(s, "hex")]]);
  const cache = new Map([[0, 0]]);
  return (c) => {
    if (cache.has(c)) return cache.get(c);
    const r = c >>> 24,
      g = (c >>> 16) & 255,
      b = (c >>> 8) & 255;
    let best = Infinity,
      pixel;
    for (const [v, pr, pg, pb] of colors) {
      const d = (r - pr) ** 2 + (g - pg) ** 2 + (b - pb) ** 2;
      if (d < best) {
        pixel = v;
        best = d;
      }
    }
    cache.set(c, pixel);
    return pixel;
  };
}
// Приводим исходные рисунки к общей сетке, сохраняя резкие границы пикселей.
export function grid(p, w, h, quant = (c) => c) {
  const out = image(w, h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const c = at(
        p,
        Math.floor(((x + 0.5) * p.width) / w),
        Math.floor(((y + 0.5) * p.height) / h),
      );
      out.data.writeUInt32BE(quant(c), 4 * (y * w + x));
    }
  return out;
}

const cells = new Map();
export function layer(cell) {
  const { file, index, width: w, height: h, columns, rows } = cell;
  if (!cells.has(file)) cells.set(file, read("assets/frog/" + file));
  const p = cells.get(file);
  assert(p.width === w * columns && p.height === h * rows && index < columns * rows);
  return copy(image(w, h), p, 0, 0, [(index % columns) * w, Math.floor(index / columns) * h, w, h]);
}

function index(keys, value) {
  const i = keys.indexOf(value);
  assert(i >= 0, "Unknown desk sprite " + value);
  return i;
}
const desk = { ...cfg.studio, frame: cfg.frame, poses: cfg.cast.poses, lips: cfg.cast.lips };
function deskLayers(host, { pose, emotion, mouth, blink, nod, lean }) {
  assert(
    Number.isInteger(nod) &&
      nod >= 0 &&
      nod <= frog.maxNod &&
      Number.isInteger(lean) &&
      Math.abs(lean) <= frog.maxLean,
  );
  const [cx, y] = frog.seat,
    [dx, dy] = frog.headOffset.partner;
  // В атласе лица сначала выбираем эмоцию, затем состояние век и форму рта.
  const cell =
    (index(frog.gaze.partner, emotion) * 2 + Number(blink)) * desk.lips.length +
    index(desk.lips, mouth);
  return [
    { ...frog.body, index: index(desk.poses, pose), x: cx - frog.body.width / 2, y },
    { ...frog.face, index: cell, x: cx + dx + lean, y: y + dy + nod },
  ];
}
const expr = read(alex.head),
  cache = new Map();
const sample = (c, x, y) =>
  expr.data.readUInt32BE(4 * ((Math.floor(c / 3) * 512 + y) * expr.width + (c % 3) * 512 + x));

const atlas = new Map();
// Кэшируем исходные слои. Изменения для конкретного кадра делаем на копии.
function sprite(cell) {
  const key = cell.file + cell.index;
  if (!atlas.has(key)) atlas.set(key, grid(layer(cell), cell.width * 2, cell.height * 2));
  return atlas.get(key);
}
function human(eyes, lip, blink) {
  const key = [eyes, lip, blink].join("-");
  if (cache.has(key)) return cache.get(key);
  const out = image(...alex.headGrid);
  for (let y = 0; y < 266; y++)
    for (let x = 0; x < 216; x++) {
      const X = 65 + Math.round(x / alex.portraitScale),
        Y = Math.round(y / alex.portraitScale);
      const side = X < 339;
      if (Y > 303 && (X < 108 || X > 383)) continue;
      if (Y > 376 && X < 129) continue;
      let col = sample(0, X, Y);
      const R = col >>> 24,
        G = (col >> 16) & 255,
        B = (col >> 8) & 255;
      if (B > R + 8 && B > G + 12 && !(X > 208 && X < 370 && Y > 72 && Y < 285)) continue;
      // Узкая красная кромка закрывает срез исходного воротника.
      if (
        Y > 387 &&
        R < 80 &&
        G < 38 &&
        B < 52 &&
        Y > 486 - Math.max(0, Math.abs(X - 236) - 26) * 0.54
      )
        continue;
      if (Y > 326) {
        const xl =
          165 + Math.min(16, Math.trunc((Y - 326) / 4)) - Math.max(0, Math.trunc((Y - 393) / 3));
        if (X < xl) continue;
        if (X < xl + 5) col = 0x482125ff;
        // Маску шеи начинаем ниже подбородка, чтобы сохранить контур портрета.
        if (Y > 408) {
          const xr = 332 - Math.min(11, Math.trunc((Y - 408) * 0.75));
          if (X > xr) continue;
          if (X > xr - 5) col = 0x391622ff;
        }
        const bottom = 481 - Math.round(39 * ((X - 246) / 92) ** 2);
        if (Y > bottom) continue;
        if (Y > bottom - 6) col = 0x3d131aff;
        else if (Y > bottom - 15) col = 0x961421ff;
      }
      if (X > 223 && X < 401 && Y >= 184 && Y <= 274) {
        col = sample(eyes, X, Y);
        const edge = side ? Math.abs(X - 286) / 32 : Math.abs(X - 373) / 22;
        const lid = (side ? 228 : 234) + Math.round((1 - edge * edge) * 6);
        if (blink && edge <= 1.04 && Y >= lid - 15 && Y < lid + 9) {
          col = Y >= lid - 3 && Y < lid + 3 ? 0x4b2219ff : sample(0, X, side ? 246 : 250);
        }
      }
      // Заменяем только губы и часть щёк. Контур головы, нос и шея остаются неподвижными.
      if (Y > 312 && Y <= 380 && X >= 256 && X < 376) {
        const frame = lip === 6 ? 1 : lip;
        const px = sample(frame, X, Y);
        // Не переносим тёмно-синий фон из ячейки мимики на лицо.
        if (px >>> 24 > ((px >> 8) & 255) + 10) col = px;
        if (lip === 6 && X >= 291 && X <= 350) {
          const z = (X - 321) / 30;
          const bottom = Math.round((354 - 10 * z * z) / 3) * 3;
          if (Y >= 338 && Y < bottom) col = Y < bottom - 6 ? 0x370f17ff : 0xb4473aff;
          else if (Y >= bottom && Y <= 365)
            col = sample(1, X, Y - Math.max(0, Math.round(6 * (1 - z * z))));
        }
      }
      out.data.writeUInt32BE(col, (y * 216 + x) * 4);
    }
  // Тёплая обводка щеки и челюсти должна выдержать прореживание цвета в 4:2:0,
  // иначе кожа сольётся с тёмно-синим фоном студии.
  for (let y = 137; y < 244; y++) {
    const row = y * out.width;
    let edge = out.width - 1;
    while (edge > 105 && out.data[4 * (row + edge) + 3] === 0) edge--;
    if (edge <= 105) continue;
    for (let d = 0; d < 4; d++) {
      const off = 4 * (row + edge - d);
      out.data.writeUInt32BE(d < 2 ? 0x38191aff : 0x693021ff, off);
    }
  }
  cache.set(key, out);
  return out;
}
function stamp(dest, src, x, y) {
  const l = Math.max(0, -x),
    w = Math.min(src.width, dest.width - x) - l;
  copy(dest, src, x + l, y, [l, 0, w, Math.min(src.height, dest.height - y)], false);
}
function light(p, xx, yy, r, color, power, inside = true) {
  const l = Math.max(0, xx - r),
    right = Math.min(p.width, xx + r);
  for (let y = Math.max(0, yy - r); y < Math.min(p.height, yy + r); y++)
    for (let x = l; x < right; x++) {
      const i = (p.width * y + x) * 4;
      if (inside && !p.data[i + 3]) continue;
      const a = 1 - ((x - xx) ** 2 + (y - yy) ** 2) / r ** 2;
      if (a > 0)
        for (let k = 0; k < 3; k++)
          p.data[i + k] = Math.min(255, p.data[i + k] + color[k] * power * a * a);
    }
}

// Расширяем прозрачный слой вверх. Стол, отражения, лягушка, табло и экран
// сохраняют свои координаты в итоговом кадре.
const pad = 64,
  top = desk.stageTop - pad,
  w = desk.frame[0];
const seatX = alex.centerX,
  headX = seatX + alex.headOffset[0];
const colors = palette(json(alex.palette));
const sources = split(alex.body, 2, 2);
const scale = alex.bodyScale;
const even = (value) => 2 * Math.round(value / 2);
// Совмещаем позы Алекса по точке на шее. Вытянутая рука меняет ширину
// спрайта и не должна влиять на размер туловища.
const poses = desk.poses.map((name, i) => {
  const source = sources[i],
    neck = alex.neckAnchors[i];
  const width = even(scale * source.width),
    height = even(scale * source.height);
  const body = grid(grid(source, width / 2, height / 2, colors), width, height);
  const x = seatX - even(neck * scale),
    y = desk.deskTop - top - even(310 * scale);
  assert(x >= 0 && x + width < w && top + y + height < desk.caption[1]);
  return [name, { x, y, body }];
});
const studioBodies = Object.fromEntries(poses);
const headY = studioBodies.rest.y + even(51 * scale) + alex.headOffset[1];

// Если обе ладони тянутся к центру, Алекс показывает вверх. Так руки
// не пересекутся, а в журнале сохранится исходный жест.
export function studioPose(ap, fp) {
  return ap === "explain" && (fp === "explain" || fp === "accent") ? "accent" : ap;
}
// Собираем обоих ведущих на прозрачном слое до наложения на студию.
export function cast(cue) {
  const { eye, lip, ablink, fp, fem, mouth, fblink, nod, lean, energy, n } = cue;
  const ap = studioPose(cue.ap, fp);
  const [f, face] = deskLayers("frog", { pose: fp, emotion: fem, mouth, blink: fblink, nod, lean });
  const p = image(w, 468 + pad);
  const { x, y, body } = studioBodies[ap];
  stamp(p, body, x, y);
  stamp(p, human(eye, lip, ablink), headX, headY);
  stamp(p, sprite(f), f.x * 2, f.y * 2 + pad);
  stamp(p, sprite(face), face.x * 2, face.y * 2 + pad);
  light(
    p,
    face.x * 2 + 182,
    face.y * 2 + 94 + pad,
    50,
    [112, 16, 155],
    0.28 + 0.11 * Math.sin(n / 7) + energy * 0.58,
  );
  light(p, 778, 305 + pad, 34, [95, 6, 161], 0.32 + energy * 0.25);
  for (let y = 1; y < 458 + pad; y++)
    for (let x = 4; x < w - 4; x++) {
      const i = 4 * (y * w + x);
      if (p.data[i + 3] === 0) continue;
      if (x >= headX + 15 && x < headX + 208 && y >= headY + 104 && y < headY + 248) continue;
      const left = p.data[i - 13] === 0,
        right = p.data[i + 19] === 0;
      if (!left && !right) continue;
      const col = left ? [8, 140, 225] : [208, 39, 210],
        b = x < 540 === left ? 0.82 : 0.42;
      for (let k = 0; k < 3; k++) p.data[i + k] = Math.min(255, p.data[i + k] + col[k] * b);
    }
  return { p, info: { ...cue, ap } };
}

const px = (x, y) => 4 * (x + y * w);
const clamp = (v) => Math.min(255, Math.max(0, Math.round(v)));
export function compositeDesk(buf, p, n) {
  // Учитываем отступ сверху, чтобы фаза отражения совпадала с положением стола.
  const surface = p.data.subarray(px(0, pad));
  // На лаке видно прерывистое перевёрнутое отражение. Руки его перекрывают.
  for (let x = 8; x < 1026; x++) {
    let bottom = 461;
    while (bottom > 410 && !surface[px(x, bottom) + 3]) bottom--;
    if (bottom <= 410) continue;
    for (let y = bottom + 1; y < 490; y++) {
      const dist = y - bottom;
      const f = Math.max(0, 1 - dist / 52);
      const ref = px(x + Math.trunc(Math.sin(y * 2.23 + n * 0.08) * 3), bottom - 1 - 2 * dist);
      const to = px(x, y + desk.stageTop);
      const a = f * (surface[ref + 3] > 0 ? 0.44 : 0) * (y % 5 === 0 ? 0.66 : 0.95);
      for (let c = 0; c < 3; c++)
        buf[to + c] = clamp(buf[to + c] * (1 - a * 0.95) + surface[ref + c] * a * 0.83);
    }
  }
  for (let i = 0; i < p.data.length; i += 4)
    if (p.data[i + 3]) buf.writeUInt32LE(p.data.readUInt32LE(i), i + w * top * 4);
}

// Для сольного выпуска берём те же позы и мимику, что и для разговора вдвоём.
export function solo(cue) {
  const { fp, fem, mouth, fblink, nod, lean, energy, n } = cue;
  const [f, face] = deskLayers("frog", { pose: fp, emotion: fem, mouth, blink: fblink, nod, lean });
  const p = image(w, 468 + pad);
  const original = sprite(f),
    jacket = { ...original, data: Buffer.from(original.data) },
    sway = cue.sway;
  for (let v = 170; v < 240; v++)
    for (let u = 150; u < 380; u++) {
      const yy = 168 - 2 * Math.floor((v - 170) * 0.15),
        xx = u;
      const c =
        v >= 230
          ? 0
          : v >= 224 || u < 182 || u > 350
            ? 0x191423ff
            : u >= 182 && u <= 350
              ? at(jacket, xx, yy)
              : 0x292335ff;
      jacket.data.writeUInt32BE(c, 4 * (v * jacket.width + u));
    }
  // Уменьшаем боковое смещение к низу пиджака, оставляя руки на месте.
  for (let j = 0; j < jacket.height; j++) {
    const k = Math.max(0, Math.min(1, (184 - j) / 165));
    const dx = Math.round(sway * 0.77 * k * k * (3 - 2 * k));
    copy(p, jacket, f.x * 2 + dx, f.y * 2 + pad + j, [0, j, jacket.width, 1], false);
  }
  face.x += Math.round(sway / 2);
  if (cue.front) {
    face.index = (7 + cue.front - 1) * 12 + 6 * Number(fblink) + desk.lips.indexOf(mouth);
    face.x += 4;
    face.y += 1;
  }

  stamp(p, sprite(face), face.x * 2, face.y * 2 + pad);
  light(
    p,
    face.x * 2 + 182,
    face.y * 2 + 94 + pad,
    50,
    [112, 16, 155],
    0.28 + 0.11 * Math.sin(n / 7) + energy * 0.58,
  );
  light(p, 778, 305 + pad, 34, [95, 6, 161], 0.32 + energy * 0.25);
  for (let y = 1; y < 458 + pad; y++)
    for (let x = 4; x < w - 4; x++) {
      const i = 4 * (y * w + x);
      if (p.data[i + 3] === 0) continue;

      const left = p.data[i - 13] === 0,
        right = p.data[i + 19] === 0;
      if (!left && !right) continue;
      const col = left ? [8, 140, 225] : [208, 39, 210],
        b = x < 788 === left ? 0.82 : 0.42;
      for (let k = 0; k < 3; k++) p.data[i + k] = Math.min(255, p.data[i + k] + col[k] * b);
    }

  // Переносим лягушку в центр и увеличиваем относительно линии запястий на столе.
  const solo = image(w, p.height);
  for (let y = 0; y < p.height; y++) {
    const sy = Math.round(497 + (y - 497) / 1.12);
    for (let x = 215; x < 865; x++) {
      const sx = Math.round(788 + (x - 540) / 1.12);
      solo.data.writeUInt32LE(p.data.readUInt32LE(4 * (sy * w + sx)), 4 * (y * w + x));
    }
  }
  return { p: solo, info: cue };
}
