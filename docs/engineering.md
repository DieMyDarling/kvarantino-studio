# Engineering notes

## Why audio owns the timeline

A second language changes the length of every line. A fixed shot list would cut away mid-sentence. The stage instead binds a scene to a turn, lets the mixer establish its duration, then quantizes each boundary once for animation.

```mermaid
flowchart LR
  S[Story JSON] --> V[Validation]
  W[WAV takes] --> M[Speech mixer]
  T[Role WAV and word times] --> A[Alignment]
  A --> M
  V --> M
  M --> D[Dry PCM]
  M --> X[Stereo master]
  M --> C[Turn clock]
  D --> L[Mouth states]
  C --> L
  C --> P[Monitor and captions]
  L --> R[RGBA compositor]
  P --> R
  R --> E[FFmpeg]
  X --> E
  E --> Q[Decode and verify]
```

| Part | Responsibility |
| --- | --- |
| [Story compiler](../studio/story.py) | Validate the script, resolve poses and bind each line to a take |
| [Alignment](../studio/alignment.py) | Match normalized characters to recognition timestamps, interpolate unmatched spans and look for nearby quiet gaps |
| [Mixer](../lib/mix.py) | Apply pitch, tempo, speech compression and per-speaker gain before adding room tone, pan and reflections |
| [Screen](../studio/screen.py) | Render a 198 × 82 pixel story monitor directly from the turn boundaries |
| [Direction](../lib/direct.mjs) and [cast](../lib/cast.mjs) | Sample the dry waveform, select sprites, handle blinks, poses, gestures and edge lighting |
| [Stage](../lib/stage.mjs) | Composite the city, monitor, cast and desk, then pipe RGBA frames to FFmpeg with backpressure |
| [Verifier](../studio/verify.py) | Read decoded samples and frame metadata, write SRT, preview and a SHA-256 receipt |

### One second of animation

The mixer writes 48,000 stereo PCM frames per second. Each of 15 animation ticks consumes 3,200 stereo frames. The mouth controller samples every second frame in one channel, measuring energy and the ratio of adjacent-sample differences to signal energy. That gives a cheap rounded-vowel versus fricative heuristic. It does not classify phonemes. A separate dry track keeps the ambient bed from moving the mouth during silence.

The encoder emits 30 fps, repeating the character pose twice per tick. The preview overlay runs after this conversion, so an odd nine-frame cover lasts exactly 0.30 s. The renderer streams full-resolution frames and keeps the smaller RGB monitor in memory. Filter scripts go through files to avoid command-line length limits. Each render key owns one working directory. Use distinct names for concurrent jobs.

### Captions and verification

The caption optimizer compares candidate cuts with up to ten words and two lines. It scores reading time, punctuation, font size and line balance using the bundled font. A dynamic program finds a low-cost sequence through the utterance. The first caption starts on the first frame.

Verification checks 1080 × 1920 H.264/AAC, frame count, stream duration difference below 50 ms, per-turn caption onset within 35 ms, ordered cues and the transition between frames 8 and 9. The speech and sign-off audio checks require a correlation above 0.96 against the corresponding reference signal. These checks catch timing and assembly errors. A human still needs to review pronunciation, facts and comedic timing.

### Reproducibility

The three example renders were rebuilt from an isolated Git index export on Windows using Python 3.14, Node 24 and FFmpeg with libx264. Two runs on the same machine produced matching SHA-256 digests for each example. Different encoders and fonts can affect bytes on other systems. [CI](../.github/workflows/render.yml) exercises the Russian demo on Linux and uploads the video, captions, preview and report. Its checks use stream properties and decoded content.
