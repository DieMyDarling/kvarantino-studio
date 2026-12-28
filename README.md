# Kvarantino Studio

**Turn a voice track into a vertical animated show.** Two hosts share a desk, argue about breakfast and discover where the morning went. Change the dialogue and the timing of the performance changes with it.

[Watch the 32-second demo with sound](docs/demo.mp4) · [How the renderer works](docs/engineering.md) · [Русская версия](docs/README.ru.md)

![Russian dialogue, Indonesian adaptation and the solo sign-off, rendered by the same stage](docs/studio.gif)

The three clips show Russian dialogue, its Indonesian adaptation and the solo sign-off. The monitor, expressions, mouth shapes, subtitles, rain and reflections are animated in code. The offline examples include speech takes, character sheets and short pre-rendered endings. No API key or GPU is required.

## Run the demo

Use **Python 3.11+**, **Node.js 20+** and **FFmpeg 6.1+** with `ffprobe`, `drawtext`, `libx264` and `libx264rgb` on PATH. From the repository root, in a Python virtual environment, run

```sh
python -m pip install -r requirements.txt
python -m studio render examples/ru
```

Open `out/ru/ru.mp4`. The folder also contains an SRT file, a contact sheet, frame-level actor states and a verification report. Node uses built-in modules only. On macOS or Linux, use `python3` if needed.

| Example | Command | Local reference output |
| --- | --- | --- |
| Two hosts · Russian | `python -m studio render examples/ru` | 32.07 s · 962 frames |
| Two hosts · Indonesian | `python -m studio render examples/id` | 34.20 s · 1,026 frames |
| One host · Russian | `python -m studio render examples/solo` | 18.60 s · 558 frames |

The same kitchen story uses cottage cheese pancakes in Russian and banana pancakes in Indonesian. The cooking props, dialogue, cover, captions and sign-off change together. [Compare the scripts](examples).

## What to look for

* **One timeline.** The mixer records actual start and end samples after pitch and tempo changes. The stage uses those times for gesture cues, cuts and subtitles. The cover occupies nine output frames while the first speaker is already talking.
* **An actor who listens.** The active speaker's mouth follows short-time energy and waveform changes. The other host reacts with an expression or gesture. A fixed head anchor keeps the human character steady.
* **A verifiable result.** The verifier decodes the MP4, compares the audio to the mix and outro, samples the cover transition and checks subtitle boundaries against the speaker timeline.

```sh
python -m studio proof examples/id --name storyboard
python -m studio verify examples/ru
python -m unittest discover -s tests -v
```

## Make an episode

Start with the [authoring guide](docs/authoring.md) and [scene catalog](docs/scenes.md). Bring numbered WAV takes or continuous actor recordings with word timestamps. For automated drafting and speech, the [optional provider](studio/provider.py) uses two explicit HTTP commands. The examples and tests work offline.

This repository contains the generation portion of a production workflow. Telegram, scheduling, account access, private voice profiles, publishing and server infrastructure stay outside the package. See [asset notes](NOTICE.md).
