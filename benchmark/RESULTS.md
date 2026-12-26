# Measured evidence (home AI cluster, 2026-12-26, gated executor tasks)
| Experiment | n | Quality | Tokens | Latency |
|---|---|---|---|---|
| Batch 3 vs singles (Claude) | 6/arm | 74/74 both | -48.6% | -40.7% |
| Batch (agy Gemini) | 6/arm | equal | -62.7% | -29.4% |
| Batch (Codex) | 6/arm | equal | -49.9% | -45.1% |
| Batch 12 vs 6 replica | 36/arm | identical 30/36 first-pass both | -18.5%/task | +2.1% (parity) |
| Batch6 + advisor-off verified | 12 | 146/146 both | -66.0% | -43.5% |
| Cut handoff vs full history | 10 paired | 10/10 both | -22.2% | +29.5% (worse: claim tokens only) |
| Cheap retry vs direct advisor (forced fail) | 4 | equal | cost -90.2% | +49% slower |
Limits: small n, gated independent minute/medium tasks, ceiling effects; escalation variance dominates when advisor left on (measured +75.8% cost) — hence advisor-off verification is part of the method.
