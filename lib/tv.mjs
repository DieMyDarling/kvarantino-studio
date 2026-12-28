import { cfg } from "./config.mjs";
// Каждое число хранит строку пиксельной буквы. Пять младших битов задают её столбцы.
const glyphs = {
  H: [17, 17, 17, 31, 17, 17, 17],
  R: [30, 17, 17, 30, 20, 18, 17],
  E: [31, 16, 16, 30, 16, 16, 31],
  N: [17, 25, 25, 21, 19, 19, 17],
  O: [14, 17, 17, 17, 17, 17, 14],
  V: [17, 17, 17, 17, 17, 10, 4],
  S: [15, 16, 16, 14, 1, 1, 30],
  T: [31, 4, 4, 4, 4, 4, 4],
  I: [31, 4, 4, 4, 4, 4, 31],
  F: [31, 16, 16, 30, 16, 16, 16],
  L: [16, 16, 16, 16, 16, 16, 31],
  W: [17, 17, 17, 21, 21, 21, 10],
  5: [31, 16, 16, 30, 1, 17, 14],
  6: [6, 8, 16, 30, 17, 17, 14],
  7: [31, 1, 2, 4, 8, 8, 8],
  8: [14, 17, 17, 14, 17, 17, 14],
  Э: [14, 17, 1, 15, 1, 17, 14],
  Ф: [4, 14, 21, 21, 21, 14, 4],
  Я: [15, 17, 17, 15, 5, 9, 17],
  Ц: [18, 18, 18, 18, 18, 31, 1],
  Ш: [21, 21, 21, 21, 21, 21, 31],
  Ю: [18, 21, 21, 29, 21, 21, 18],
  "+": [0, 4, 4, 31, 4, 4, 0],
  "?": [14, 17, 1, 6, 4, 0, 4],
  "!": [4, 4, 4, 4, 4, 0, 4],
  А: [14, 17, 17, 31, 17, 17, 17],
  Б: [31, 16, 16, 30, 17, 17, 30],
  В: [30, 17, 17, 30, 17, 17, 30],
  Г: [31, 16, 16, 16, 16, 16, 16],
  Д: [14, 10, 10, 10, 10, 31, 17],
  Е: [31, 16, 16, 30, 16, 16, 31],
  Ж: [21, 21, 21, 14, 21, 21, 21],
  З: [14, 17, 1, 6, 1, 17, 14],
  И: [17, 17, 19, 21, 25, 17, 17],
  Й: [10, 4, 17, 19, 21, 25, 17],
  К: [17, 18, 20, 24, 20, 18, 17],
  Л: [7, 9, 9, 9, 9, 9, 17],
  М: [17, 27, 21, 21, 17, 17, 17],
  Н: [17, 17, 17, 31, 17, 17, 17],
  О: [14, 17, 17, 17, 17, 17, 14],
  П: [31, 17, 17, 17, 17, 17, 17],
  Р: [30, 17, 17, 30, 16, 16, 16],
  С: [15, 16, 16, 16, 16, 16, 15],
  Т: [31, 4, 4, 4, 4, 4, 4],
  У: [17, 17, 17, 15, 1, 17, 14],
  Х: [17, 17, 10, 4, 10, 17, 17],
  Ч: [17, 17, 17, 15, 1, 1, 1],
  Ы: [17, 17, 17, 25, 21, 21, 25],
  Ь: [16, 16, 16, 30, 17, 17, 30],
  0: [14, 17, 19, 21, 25, 17, 14],
  1: [4, 12, 4, 4, 4, 4, 14],
  2: [14, 17, 1, 2, 4, 8, 31],
  3: [30, 1, 1, 14, 1, 1, 30],
  4: [2, 6, 10, 18, 31, 2, 2],
  9: [14, 17, 17, 15, 1, 1, 14],
  " ": [0, 0, 0, 0, 0, 0, 0],
};
// После пяти столбцов оставляем один пустой для промежутка между символами.
function letters(s, paint) {
  [...s].forEach((ch, i) =>
    glyphs[ch].forEach((v, y) => {
      for (let k = 0; k < 5; k++) if (v & (16 >> k)) paint(i * 6 + k, y);
    }),
  );
}
// Преобразуем каждый цвет из шестнадцатеричной записи в RGB только при первом обращении.
const pal = new Map();
function rgb(c) {
  if (!pal.has(c))
    pal.set(c, [
      parseInt(c.slice(0, 2), 16),
      parseInt(c.slice(2, 4), 16),
      parseInt(c.slice(4), 16),
    ]);
  return pal.get(c);
}
// У миниатюр своя пиксельная сетка. Пустые ячейки оставляют нижний слой видимым.
function canvas(w, h) {
  const data = Array(w * h).fill(null);
  function point(x, y, c) {
    x = Math.round(x);
    y = Math.round(y);
    if (x >= 0 && y >= 0 && x < w && y < h) data[x + y * w] = c;
  }
  function rect(x, y, ww, hh, c) {
    for (let j = 0; j < hh; j++) for (let i = 0; i < ww; i++) point(x + i, y + j, c);
  }
  function oval(x, y, rx, ry, c) {
    for (let j = -ry; j <= ry; j++) {
      const dx = Math.floor(rx * Math.sqrt(1 - (j * j) / (ry * ry)) + 0.25);
      rect(x - dx, y + j, dx * 2 + 1, 1, c);
    }
  }
  function line(x, y, a, b, c) {
    const d = Math.max(1, Math.abs(x - a), Math.abs(y - b));
    for (let j = 0; j <= d; j++) point(x + ((a - x) * j) / d, y + ((b - y) * j) / d, c);
  }
  function label(str, x, y, col, z = 1) {
    letters(str, (u, v) => rect(x + z * u, y + z * v, z, z, col));
  }
  // Зеркальное копирование меняет направление предмета, сохраняя его исходный рисунок.
  function stamp(source, x, y, z = 1, flip = false) {
    for (let j = 0; j < source.h; j++)
      for (let i = 0; i < source.w; i++) {
        const c = source.data[j * source.w + i];
        if (c) rect(x + (flip ? source.w - 1 - i : i) * z, y + j * z, z, z, c);
      }
  }
  return { point, rect, oval, line, label, stamp, data, w, h };
}
// Объединяем соседние пиксели одного цвета в полосу до масштабирования.
function place(b, p, x, y, z, box, alpha = 1) {
  for (let j = 0; j < p.h; j++)
    for (let i = 0; i < p.w;) {
      const c = p.data[j * p.w + i];
      let a = i + 1;
      while (a < p.w && p.data[j * p.w + a] === c) a++;
      if (c && x + i * z >= 0 && x + a * z <= 1080)
        box(b, x + i * z, y + j * z, (a - i) * z, z, rgb(c), alpha);
      i = a;
    }
}
const ink = "180e26",
  cream = "fee398";
// Обрамление и эффекты монитора общие для заставки и сюжетных миниатюр.
export function television(b, t, { box, halo, add }, scene, stamp = false) {
  const tv = cfg.studio.tv,
    [x0, y0] = tv.origin;
  box(b, ...tv.badge, [33, 4, 25]);
  letters(process.env.STUDIO_LANG === "id" ? "HRENOVOSTI" : tv.brand, (x, y) => {
    const a = 304 + x * 8,
      d = 279 + y * 6;
    halo(b, a + 3, d + 3, 16, 15, [246, 27, 19], 0.34);
    box(b, a, d, 8, 6, [243, 50, 22]);
    box(b, a + 1, d + 1, 6, 4, [255, 187, 76]);
  });
  const p = canvas(...tv.size);
  scene(p);
  place(b, p, x0, y0, tv.pixelScale, box);
  if (stamp && t === 5) box(b, 144, 370, 792, 328, [255, 240, 205], 0.33);
  // Добавляем тонкие линии развёртки уже после увеличения изображения.
  for (let j = 0; j < 82; j++) box(b, x0, y0 + 3 + j * 4, 792, 1, [19, 8, 44], tv.scanlineOpacity);
  const y = (t * 6) % 360;
  if (y < 320) box(b, x0, y0 + y, 792, 6, [128, 224, 255], 0.07);
  halo(b, 914, 745, 16, 14, [126, 255, 42], 0.24 + 0.17 * Math.cos(t / 6));
}
function mug() {
  const p = canvas(34, 31),
    { rect: r, oval: o, line: l } = p;
  o(8, 15, 8, 10, ink);
  o(8, 15, 7, 9, "592a58");
  o(8, 15, 5, 7, ink);
  o(8, 15, 4, 6, null);
  r(8, 5, 26, 22, ink);
  o(20, 26, 12, 4, ink);
  r(10, 6, 22, 21, "552d55");
  o(21, 26, 10, 3, "392044");
  r(12, 6, 17, 21, "302142");
  r(11, 8, 2, 18, "496199");
  r(30, 8, 1, 18, "be508a");
  o(20, 5, 13, 5, ink);
  o(20, 5, 12, 4, "c49dba");
  o(20, 5, 11, 3, "47283e");
  o(20, 6, 10, 2, "251725");
  for (let i = 0; i < 3; i++) {
    l(16 + i * 4, 15, 16 + i * 4, 20, cream);
    l(15 + i * 4, 16, 15 + i * 4, 17, cream);
  }
  l(14, 15, 16, 15, cream);
  l(18, 15, 20, 15, cream);
  l(22, 15, 24, 15, cream);
  return p;
}
// Рисунок кружки не меняется от кадра к кадру, поэтому сохраняем его для повторного использования.
const cup = mug();

export { canvas, place, letters, cup, rgb };
// Данные сюжетной сцены поступают тройками RGB. Без сцены строим фоновую сетку с индикатором.
export function screen(b, n, draw, source) {
  television(b, n, draw, (p) => {
    if (source) {
      const { data } = source;
      for (let i = 0; i < p.data.length; i++) p.data[i] = data.toString("hex", i * 3, i * 3 + 3);
    } else {
      p.rect(0, 0, 198, 82, "131831");
      for (let i = 0; i < 198; i += 9) p.rect(i, 0, 1, 82, "23284c");
      for (let j = 0; j < 82; j += 9) p.rect(0, j, 198, 1, "23284c");
      p.label(cfg.studio.tv.brand, 40, 27, "ffe59d", 2);
      for (let i = 0; i < 33; i++) {
        const h = Math.round(2 + 5 * Math.sin(i * 0.31 + n * 0.3) ** 2);
        p.rect(34 + i * 4, 54 - h, 3, h * 2, "21bbd6");
      }
    }
  });
}
export function desk(b, n, { box }) {
  const q = canvas(360, 74);
  q.oval(148, 61, 23, 2, "190e2e");
  q.stamp(cup, 128, 31);
  for (let j = 0; j < 15; j++)
    box(
      b,
      440 + Math.round(Math.sin((n - j) / 5) * 4),
      1233 - j * 2,
      3,
      2,
      [244, 225, 245],
      0.22 - j * 0.013,
    );
  place(b, q, 0, 1143, 3, box);
  // Зеркально повторяем несколько нижних рядов с постепенно убывающей яркостью.
  for (let j = 0; j < 6; j++)
    for (let i = 0; i < 360; i++) {
      const c = q.data[(60 - j) * 360 + i];
      if (c) box(b, 3 * i + (j % 2), 1330 + j * 2, 3, 2, rgb(c), 0.3 - j * 0.045);
    }
}
