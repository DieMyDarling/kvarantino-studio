# Reproducing the measurements

## Local reference

The input was [examples/ru](../examples/ru). Each invocation ran validation, local audio processing, monitor animation, compositing, encoding and decoded output checks. The timed interval includes starting the Python command. It excludes installation and network calls. The voices were already recorded.

| Run | Wall time | Peak summed RSS | Sampled CPU time |
| --- | ---: | ---: | ---: |
| 1 | 29.80 s | 677 MiB | 70.25 s |
| 2 | 22.30 s | 736 MiB | 59.00 s |
| 3 | 23.67 s | 689 MiB | 60.98 s |

Median wall time was **23.67 s**. Hardware was an AMD Ryzen 7 7435HS with 16 logical CPUs on Windows. Software was Python 3.14.4, Node.js 24.19.0, FFmpeg N-123778-g3b55818764-20260331, NumPy 2.5.5 and Pillow 13.0.0. The encoder used libx264, five threads, CRF 19 and the veryfast preset.

The three runs produced 962 frames in 32.066667 seconds with the same [SHA-256 digest](verified.json) as the [published demo](demo.mp4). These are local observations. Different encoders, font versions and processors can change the result. The checks in CI use the decoded output without requiring a cross-platform hash match.

```sh
python -m pip install -r requirements-dev.txt
python tools/benchmark.py examples/ru --runs 3
```

The script creates a unique `out/bench-*/` directory, reuses it for each run and saves the last render and `benchmark.json`. Sampling the process tree every 100 ms can miss short-lived children. Summing resident memory may double-count shared pages. CPU seconds include parallel work on multiple cores. The three runs were sequential without clearing filesystem caches.

## Tests and coverage

```sh
ruff check studio lib/mix.py tests tools
python -m coverage run --source=studio -m unittest discover -s tests -v
python -m coverage report
python -m coverage html
```

The local suite passed 23 tests with **89% statement coverage of the Python package `studio`**. This figure excludes Node.js, the separate mixer process and external tools. The [workflow](../.github/workflows/render.yml) sets a floor of 85% for that package. Separate jobs render all four examples and exercise the container with networking disabled.

Download the CI artifacts to inspect `report.html`, `verified.json`, `check.jpg`, `animation.json`, SRT and MP4 for each example. The coverage artifact contains an HTML report by module.
