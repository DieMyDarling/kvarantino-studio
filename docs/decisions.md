# Engineering decisions

I wanted an episode to survive a change of language, a late script correction and a failed speech request. Those constraints shaped the renderer. The examples contain the inputs needed to inspect each decision locally.

## Start with the recording

A fixed cut at five seconds may land in the middle of the Indonesian line. [The mixer](../lib/mix.py) measures each take after pitch and speed processing and accumulates durations in samples. The screen and cast share that clock. A replacement recording can change every subsequent cut without requiring a new pose sheet.

The cost is a two-stage render. Final timing is unavailable until the speech is ready. The `proof` command skips final encoding but still needs audio.

## Keep the actors reusable

The human host's torso is registered at the neck. Using the width of the pose would shift the head whenever a hand reached across the desk. The frog's face and body are separate layers. Independent blink, gaze and mouth states let the listener react without speaking. [Cast compositor](../lib/cast.mjs)

A dry speech signal drives mouth shapes. A separate master contains reflections and room sound. This prevents the background from moving a silent character's lips. It is a low-cost energy and slope heuristic. It cannot identify phonemes or animate overlapping speakers independently.

## Localize the evidence

In the breakfast episode, the same mixing bowl needs different ingredients. [One kitchen painter](../studio/scenes/kitchen.py) draws the action. [Scene-specific translations](../studio/scenes/locales.py) supply the Indonesian labels. A scene such as the [polar bear experiment](../studio/scenes/bear.py) can stay exclusive to one language. The [catalog](scenes.md) lists supported actions. A new topic outside that vocabulary needs new artwork or a generic cue.

During the split into modules I compared 303 language and cue combinations at five time points against the previous implementation on the same machine. All 1,515 RGB frames matched exactly. The ongoing test draws the full catalog at two points and compares a smaller, representative set of thumbnails with a tolerance for font differences.

## Keep paid work explicit

A draft can be inspected before paying for speech. [Voice generation](../studio/provider.py) fingerprints each request and saves the corresponding WAV. A matching receipt allows a retry to skip that take. A changed input stops the run before a silent overwrite. An HTTP 429 is surfaced without another billable request. The public adapter is tested with mock responses.

## Test what the viewer receives

| Failure | Signal | Action |
| --- | --- | --- |
| Edited text with stale captions | Compare normalized script and caption text | Reject before rendering |
| Ambiguous cut in continuous speech | Pause under 120 ms with no manual correction | Ask for a cut in `fix.json` |
| Wrong audio or shifted sign-off | Correlate decoded audio with the mix and a separate outro excerpt | Fail verification |
| Preview left up too long | Compare the monitor at output frames 0, 8 and 9 to the cover | Fail verification |
| Wrong speaker at a turn boundary | Look for that speaker's caption onset within 35 ms | Fail verification |
| Static speaker while the monitor moves | Compare luminance variation inside the active speaker's region | Record the turn and time for review |

[Verification](../studio/verify.py) checks the cue data used for rendering. It does not OCR the burned-in text. [Motion review](../studio/quality.py) looks at two-second windows within speech turns. A deliberate hold can trigger a warning and unrelated movement inside the crop can mask a freeze. Short turns are skipped. These are reasons to keep the visual review step.

The generator is the public portion of the project. Live accounts, posting automation and production infrastructure remain separate.
