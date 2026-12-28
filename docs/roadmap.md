# Roadmap

The following experiments are future work.

1. **Subtitle pixels.** Check decoded caption regions for clipping and compare what was drawn with the expected line breaks. Current checks cover the source text, font metrics and cue timings.
2. **Motion accuracy.** Build a labeled set of deliberate holds and real freezes. Measure false positives before considering a stricter gate.
3. **Speech alignment.** Compare estimated word positions with timestamps from several recognizers on the same Russian and Indonesian recordings. Report timing error separately for short and long lines.
