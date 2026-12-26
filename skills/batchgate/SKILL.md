---
name: batchgate
description: Batch independent gated tasks to a cheap model, escalate only gate failures with a cut handoff. Use for scout/review/classify/fix batches with a deterministic check per task.
---
# Batchgate: batch + selective escalation
1. **Gate first.** Every task needs a deterministic check (test, schema, lint, exact-field). No gate → no batch, no cheap model.
2. **Batch independent tasks**: default 6 per call, 12 when token/quota-bound, 6 when latency/blast-radius-bound. Never batch dependent, long, or ungated tasks.
3. **Advisor off** on executor and escalation unless escalation itself: verify only the expected model ran (e.g. modelUsage), stop on mismatch.
4. **Escalate only failures**, never the batch, never passes: gate FAIL → cheap retry with cut handoff (brief + failed checks, no previous code) → still FAIL → one advisor step up, effort by check ratio (>=0.6 medium, <0.6 high), budget cap per call.
5. **Cut handoff**: inline packet `GOAL/FACTS/STATUS/RISKS/NEXT` <=1000 chars + attempt + failed checks + pointers. Never replay a >8-10k-token transcript. Fallback to full history if packet invalid/empty or targeted attempt fails the gate.
6. **Report per task**: pass/fail, tokens, latency, escalations counted. Claim only what you measured.
7. **Batch size adapts, user can fix it.** Default 6. In auto mode run the probe (`scripts/autotune.py`) once per provider/model/harness/task-class and cache the result; quota-bound may earn 12, latency-bound stays <=6. A user-fixed size (`~/.config/batchgate/config.json`, see `config.example.json`) or max_batch always wins. Never batch dependent/long/ungated tasks at any size.
