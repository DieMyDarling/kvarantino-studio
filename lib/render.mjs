import { json, slug } from "./config.mjs";
import { direct, subtitles } from "./direct.mjs";
import { render } from "./stage.mjs";

const id = slug(process.argv[2]),
  audio = ".work/" + id;
const ep = json(audio + "/episode.json"),
  timings = json(audio + "/takes.json");
process.env.STUDIO_LANG = ep.language;
const actors = direct(ep, audio, timings);
const cues = subtitles(ep, timings);
await render({ id, ep, timings, actors, cues, audio, proof: process.argv.includes("--proof") });
