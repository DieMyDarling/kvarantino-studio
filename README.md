# Kvarantino Studio

[![Offline render](https://github.com/DieMyDarling/kvarantino-studio/actions/workflows/render.yml/badge.svg?branch=main)](https://github.com/DieMyDarling/kvarantino-studio/actions/workflows/render.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-345584)
![Node.js](https://img.shields.io/badge/Node.js-20%2B-27644a)
![FFmpeg](https://img.shields.io/badge/FFmpeg-6.1%2B-314760)

**An audio-driven animation engine that checks its own video output.** Give it a script and voice tracks. It stages two characters, animates the studio monitor, times the subtitles and decodes the finished MP4 to check the result. The renderer runs on a CPU, offline, without a video generation API.

[Watch the 32-second show](docs/demo.mp4) · [Download four examples and QA reports](https://github.com/DieMyDarling/kvarantino-studio/releases/tag/v1.0.0) · [Engineering decisions](docs/decisions.md) · [По-русски](docs/README.ru.md)

![The active JSON turn and measured voice waveform alongside its rendered scene](docs/timeline.gif)

In this [8.53-second example](examples/aligned), two continuous recordings become four turns and five captions. Watch the monitor change from a recipe to a phone, a clock and a pizza as the active speaker changes. The word marks are supplied inputs. The cuts, captions and performance are computed locally.

## Why I built it

I wanted to publish the same animated show in Russian and Indonesian. The Indonesian version of the breakfast sketch runs **2.13 seconds longer**. Reusing fixed cuts would leave the actors reacting on the wrong words. The mixer measures the processed speech first. Both versions use the same stage and derive their own timing.

**My role** · I defined the format, directed the characters and localization, and set the acceptance criteria for timing, captions and delivery. I worked with coding agents to implement the renderer and turn recurring production failures into regression checks. [What I tested and why](docs/decisions.md)

```mermaid
flowchart LR
    A[Story JSON + voices] --> B[Align and mix]
    B --> C[Turn timings]
    B --> D[Dry voice]
    D --> E[Mouth animation]
    C --> F[Scenes and subtitles]
    E --> G[Composite and encode]
    F --> G
    B -->|Stereo master| G
    G --> H[Decode MP4 and verify]
```

## What happens after encoding?

The [verifier](studio/verify.py) checks frame count, codecs and duration, compares decoded audio to the studio mix, checks the transition from cover to story, and matches caption onsets to speakers. A separate [motion check](studio/quality.py) flags potentially frozen actors for review. Every run exports a self-contained HTML report and a JSON receipt.

| Russian demo · local run | Measured | Acceptance rule |
| --- | ---: | --- |
| Output | 962 frames | 1080 × 1920 at 30 fps, expected frame count |
| A/V duration difference | 0.667 ms | Below 50 ms |
| Largest turn-to-caption onset difference | 32.707 ms | Below 35 ms |
| Decoded speech correlation | 0.9998 | Above 0.96 |

Three local runs produced byte-identical MP4s. Median wall time was **23.67 s for 32.07 s of video**, including verification. [Machine, methodology and limitations](docs/benchmarks.md) · [Example receipt](docs/verified.json)

## Run it

From the repository root with Docker Compose on Linux or macOS, run this single shell command. The build downloads dependencies. The running container has networking disabled.

```sh
mkdir -p out .work && docker compose run --rm --build --user "$(id -u):$(id -g)" studio
```

On Docker Desktop with Windows PowerShell use `docker compose run --rm --build studio`. For a native installation use Python 3.11+, Node.js 20+ and FFmpeg 6.1+ with `ffprobe`, `drawtext`, `libx264` and `libx264rgb` on PATH. From a Python virtual environment run

```sh
python -m pip install -r requirements.txt
python -m studio render examples/ru
```

Open **`out/ru/ru.mp4`** and **`out/ru/report.html`**. Keep `.work/ru` for independent verification. [Author a new episode](docs/authoring.md) · [JSON Schema](schema/story.schema.json) · [Scene catalog](docs/scenes.md)

| Try a different input | Command | Output |
| --- | --- | --- |
| [Russian dialogue](examples/ru) · numbered takes | `python -m studio render examples/ru` | 32.07 s |
| [Indonesian adaptation](examples/id) · localized props | `python -m studio render examples/id` | 34.20 s |
| [Solo](examples/solo) · estimated word positions | `python -m studio render examples/solo` | 18.60 s |
| [Automatic cuts](examples/aligned) · continuous role recordings | `python -m studio render examples/aligned` | 8.53 s |

![Russian and Indonesian dialogue and a solo sign-off](docs/studio.gif)

## Inspect the engineering

- [Architecture and timing](docs/engineering.md) · Python prepares the audio and monitor. Node.js composites RGBA frames and respects FFmpeg backpressure.
- [Testing and trade-offs](docs/decisions.md) · Visual regression, alignment, interrupted speech generation and decoded video checks.
- [Development and benchmarks](docs/benchmarks.md) · Reproduce the timings and coverage report.
- [Release history](CHANGELOG.md) · [Roadmap](docs/roadmap.md)

This is the generation component of a production workflow. Optional `draft` and `voice` commands require an external provider. Telegram, scheduling, publishing, credentials and private voice profiles stay outside this repository. The demo uses supplied artwork, synthesized takes and pre-rendered sign-offs. [Asset and reuse terms](NOTICE.md)
