// Точка входа видеосборки. К этому моменту Python уже подготовил реплики и свёл звук.
import { json, slug } from "./config.mjs";
import { direct, subtitles } from "./direct.mjs";
import { render } from "./stage.mjs";

const id = slug(process.argv[2]),
  audio = ".work/" + id;
// В episode.json описано действие, в takes.json записаны реальные границы обработанных реплик.
const ep = json(audio + "/episode.json"),
  timings = json(audio + "/takes.json");
process.env.STUDIO_LANG = ep.language;
// Актёры и субтитры используют одну шкалу времени, включая паузы между ведущими.
const actors = direct(ep, audio, timings);
const cues = subtitles(ep, timings);
// В режиме --proof достаточно отрисовать контрольные кадры.
await render({ id, ep, timings, actors, cues, audio, proof: process.argv.includes("--proof") });
