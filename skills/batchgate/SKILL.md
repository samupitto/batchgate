---
name: batchgate
description: Batch independent gated tasks to a cheap model, escalate only gate failures with a cut handoff. Use for scout/review/classify/fix batches with a deterministic check per task.
---
# Batchgate: batch + selective escalation
1. **Gate first.** Every task needs a deterministic check (test, schema, lint, exact-field). No gate → no batch, no cheap model.
2. **Batch independent tasks**: default 6 per call, 12 when token/quota-bound, 6 when latency/blast-radius-bound. Never batch dependent, long, or ungated tasks.
3. **Advisor off** on executor and escalation unless escalation itself: verify only the expected model ran (e.g. modelUsage), stop on mismatch.
4. **Escalate only failures, pooled**, never the batch, never passes: collect gate FAILs across batches → escalate pooled **<=6 fails per advisor call** one step up (residuals to the top step), cut handoff per task, effort by check ratio (>=0.6 medium, <0.6 high), budget cap per call. No blanket cheap-retry (0/6 on systematic fails); cheap-retry only near-fails (ratio >=0.6). Mixed-difficulty measure: pooled cascade 118/120 at **18.6% of all-Sonnet-batched cost** (11.2% of all-Opus, both 120/120); break-even cheap failure rate **23.6%** vs Sonnet — default cascade below ~20% expected failure, go direct batched above ~25% or when latency-critical. Widen the gate before strengthening escalation: hidden-audit fails are what cascade cannot see.
5. **Cut handoff**: inline packet `GOAL/FACTS/STATUS/RISKS/NEXT` <=1000 chars + attempt + failed checks + pointers. Never replay a >8-10k-token transcript. Fallback to full history if packet invalid/empty or targeted attempt fails the gate.
6. **Report per task**: pass/fail, tokens, latency, escalations counted. Claim only what you measured.
7. **Batch size adapts, user can fix it.** Default 6. In auto mode run the probe (`scripts/autotune.py`) once per provider/model/harness/task-class and cache the result; quota-bound may earn 12, latency-bound stays <=6. A user-fixed size (`~/.config/batchgate/config.json`, see `config.example.json`) or max_batch always wins. Never batch dependent/long/ungated tasks at any size.
