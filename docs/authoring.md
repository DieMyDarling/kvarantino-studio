# Authoring an episode

## Validate before recording

Point your editor at [story.schema.json](../schema/story.schema.json) for structural hints. Run `python -m studio check stories/breakfast` to validate localized actions, caption order, matching text and actual font widths. The CLI uses its own checks so the base install needs only Pillow and NumPy.

## Local input

Create `stories/breakfast/story.json` and `stories/breakfast/audio/1.wav`, `2.wav` and so on. Each file is one dry, tightly trimmed mono 24 kHz PCM16 take. Number takes by **turn**, including both speakers. Use this two-line example or copy an [existing script](../examples/id/story.json).

```json
{
  "title": "Deadline",
  "language": "id",
  "cover": ["Kerja makin cepat.", "Kok malah lembur?"],
  "outro": true,
  "turns": [
    {"speaker":"a","scene":"time","label":"JAM PULANG","emotion":"skeptical","text":"Kok masih di kantor?"},
    {"speaker":"f","scene":"office","label":"60 BANNER","emotion":"sly","text":"Gue bikin kerjaan lebih cepat. Bos bikin kerjaan lebih banyak.","gap":0.3}
  ]
}
```

```sh
python -m studio check stories/breakfast
python -m studio proof stories/breakfast --name preview
python -m studio render stories/breakfast
```

The default output name is the input directory's stem. Override it with `--name` to preserve previous renders. Use unique names for simultaneous jobs. The working files in `.work/<name>` must remain available for a later `verify`. Proof mode generates monitor and studio stills before the opening overlay and sign-off. Keep your private stories under the ignored `stories/` or `drafts/` directories.

* `speaker` is `a` for Alex or `f` for the frog. Set `solo: true` with frog-only turns for a camera-facing performance. The available endings are Russian duo, Indonesian duo and Russian solo. Omit `outro` for a clean ending.
* `emotion` selects neutral, angry, happy, skeptical, surprised, sly or laughing. `speed` is a multiplier from 0.5 to 2. `gap` is silence before a turn in seconds. The first gap is zero.
* Pick a [scene](scenes.md). Generic scenes take a short `label`. Localized presets have fixed props and labels. Use one visible piece of evidence per beat. A character who discovers a problem should be looking at its cause.
* Optional `captions` contain arrays of `[offsetSeconds, fontSize, line1, optionalLine2]` after tempo adjustment, relative to this turn. Start at zero. Remove hand timings whenever you change the recording, text or speed. Without them, numbered WAVs use a text-length estimate. Word alignment gives better timing on long sentences.
* Each story accepts 1–80 turns and at most 300 seconds of main footage. Only the supplied Russian and Indonesian alphabets and layouts have been exercised.

## Align a continuous recording

Try `python -m studio render examples/aligned`. This [short example](../examples/aligned) uses the last four turns of the Russian dialogue with no manual caption cues. Each actor's takes were joined with half a second of silence. The approximate word marks were authored by hand for this fixture. No recognizer runs during rendering.

Inspect `.work/aligned/a.cuts.json` and `.work/aligned/f.cuts.json`. Each cut records the next global turn number, estimated boundary, nearby silence length and selected cut in seconds. Compare the results with `.work/aligned/takes.json` after tempo processing and the final `out/aligned/aligned.srt`.

For either speaker replace the numbered inputs for that role with `a.wav` + `a.json` or `f.wav` + `f.json` next to `story.json`. Include all of that speaker's lines in order. Leave a clean pause between lines. Feed the matching word list from a timestamped speech recognizer, in **microseconds** from the start of the role recording.

```json
[
  {"text":"Kok","start_us":10000,"end_us":220000},
  {"text":"masih","start_us":220000,"end_us":520000}
]
```

The production speech recognizer is external. This package accepts its data format. Review `.work/<name>/f.cuts.json` for the match ratio and selected cuts. If a pause is ambiguous, place `{"f":{"4":7.25}}` in `fix.json` alongside the script. This puts the split before global turn 4 at 7.25 s in the frog recording. A script mismatch below 80% stops alignment. Inspect duplicated or missing lines manually.

## Optional HTTP generation

Only `draft` and `voice` call a provider. Set environment variables in your shell or secret manager. The project does not read a local credentials file.

| Variable | Purpose |
| --- | --- |
| `STUDIO_API_BASE` | Base URL ending in the API version, using HTTPS or loopback HTTP |
| `STUDIO_API_KEY` | Optional bearer credential |
| `STUDIO_TEXT_MODEL` | Chat model accepting a JSON object response format |
| `STUDIO_SPEECH_MODEL` | Speech model returning a WAV file |
| `STUDIO_VOICE_A`, `STUDIO_VOICE_F` | Provider voice names for the two roles |

```sh
python -m studio draft stories/idea.txt --name deadline --language id
python -m studio check drafts/deadline
# Review the draft before requesting paid speech.
python -m studio voice drafts/deadline
python -m studio render drafts/deadline
```

The draft command sends the [editorial prompt](../prompts/story.md) and idea to `POST /chat/completions` relative to the base address. It expects JSON in `choices[0].message.content`. The voice command sends one line at a time to `POST /audio/speech` with a model, voice, input and WAV response format. It normalizes each response locally. Requests may incur charges. No automatic retry runs. Matching take receipts let a failed run resume. Move an old take and its receipt aside before changing its input. The adapter is contract-tested using local mocks. Provider support for both endpoints is required.
