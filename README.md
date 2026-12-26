<p align="center"><img src="assets/social-preview.png" alt="batchgate" width="100%"></p>

<p align="center">
<a href="https://github.com/samupitto/batchgate/actions"><img src="https://img.shields.io/github/actions/workflow/status/samupitto/batchgate/ci.yml?style=for-the-badge&label=CI" alt="CI"></a>
<img src="https://img.shields.io/badge/license-MIT-blue?style=for-the-badge" alt="MIT">
<img src="https://img.shields.io/badge/tokens-%E2%88%9249..63%25-brightgreen?style=for-the-badge" alt="tokens">
<img src="https://img.shields.io/badge/Claude%20Code%20%C2%B7%20agy%20%C2%B7%20Codex-orange?style=for-the-badge" alt="Claude Code, agy, Codex">
<a href="https://github.com/samupitto/batchgate/stargazers"><img src="https://img.shields.io/github/stars/samupitto/batchgate?style=for-the-badge" alt="stars"></a>
</p>

# batchgate 🚪

## Start cheap. Escalate only when a real check fails.

Most agent batches pay the expensive model for every task, then pay again to
re-read the whole transcript when one task fails. batchgate flips it:

1. **Batch** independent, gated tasks into one cheap-model call (6 default,
   12 quota-bound, auto-tuned per provider/model/harness).
2. **Gate** every task with a deterministic check. No gate → no batch.
3. **Escalate only failures, pooled** — fails collected, ≤6 per advisor call —
   with a ≤1000-char cut handoff instead of replaying the transcript.
4. **Advisor off, verified**: assert only the expected model ran. A hidden
   advisor once cost us **+75.8%** on an escalation. Now it's a hard stop.

<p align="center"><img src="assets/demo.svg" alt="demo" width="90%"></p>

## ⚡ 30-second start

```sh
npx skills add samupitto/batchgate
python3 scripts/batchgate.py demo
```

Or copy `skills/batchgate/` into your agent skills directory.

## 📊 Measured on a home AI cluster, Claude Code, agy, Codex

Same tasks, same deterministic gate, both arms. Reasoning-heavy lots use batch-2 (n=8 gate328, 0 FAILs: makespan -81.7%, cost -89.2%); limits: batch-2 vs batch-4 unpaired, lot throughput not single-task latency, escalation unexercised in that run. Real operational-task stack (n=8 real audit/counting/ranking tasks gate219, 4 parallel batch-2, 2 reasoning/counting FAILs escalated under the then cap 3 (never binding) and closed): makespan -73.3%, cost -88.1% gross proxy (-90.0% cache-adjusted), final quality equal 8/8 219/219 (cheap first-pass 6/8 vs baseline 8/8); limits: JSON audit/counting tasks with complete data in the brief, not long coding/irreversible judgment/context-search/ambiguous tasks, lot throughput not single urgent-task latency. Coding explicit-spec stack (n=8 single-file coding tasks gate203, 4 parallel batch-2, 0 FAILs): makespan -87.1%, cost -93.2% gross proxy (-94.3% cache-adjusted), final quality equal 8/8 203/203 including cheap first-pass; limits: explicit complete spec/declared edge cases with distractors in the brief, not multi-file repo search/debugging existing code/ambiguous or long coding/irreversible judgment, escalation on coding unexercised, ceiling both arms, lot throughput not single urgent-task latency. Long-task generic-context removal, replicated (2 replicas/arm, pooled n=16 long reasoning-heavy tasks, 695-check gate, 4 parallel batch-2, generic lean/docnav block removed from executor and escalation prompts, 2 FAILs escalated and closed): mean makespan -75.3%, cost -81.3% gross proxy pooled (-82.9% cache-adjusted), final quality 16/16 1390/1390 above the 7/8 baseline, -6.4% gross vs pooled full-context control (-80.1%); executor input -19.3% deterministic. Limits: synthetic explicit-spec tasks, removal applies only to generic skill/doc context not needed by the task data — not task-relevant or context-search material — output advantage partly variance. Rollback: full generic context control (pooled -80.1%). Full table + limits:
[benchmark/RESULTS.md](benchmark/RESULTS.md).

| experiment | n | quality | tokens | latency |
|---|---|---|---|---|
| Batch 3 vs singles (Claude) | 6/arm | 74/74 both | **−48.6%** | −40.7% |
| Batch (Gemini) | 6/arm | equal | **−62.7%** | −29.4% |
| Batch (Codex) | 6/arm | equal | **−49.9%** | −45.1% |
| Batch 12 vs 6 replica | 36/arm | identical first-pass | **−18.5%/task** | parity |
| Batch 6, advisor-off verified | 12 | 146/146 both | **−66.0%** | −43.5% |
| Cut handoff vs full history | 10 paired | 10/10 both | **−22.2%** | +29.5% (tokens only) |
| Parallel batches e2e, 2x batch-3 cheap vs sequential strong+advisor | 6/arm gate74 | 6/6 74/74 both | **-95.3% cost** | makespan **-74.3%** |
| Wide-gate escalation e2e, balanced parallel batch-3, 1 FAIL escalated | 6/arm gate136 | 6/6 136/136 both final | **-93.0% cost** escalation paid | makespan **-77.1%** |
| Multi-FAIL escalation e2e, parallel batch-4, 2 reasoning FAILs (then cap 3, never binding) | 8/arm gate302 | 8/8 302/302 final, above baseline 7/8 | **-84.7% cost** gross proxy, escalations paid | makespan **-53.8%** thin margin |
| Batch-2 reasoning-heavy e2e, 4 parallel batch-2, 0 FAILs | 8/arm gate328 | 8/8 328/328 both | **-89.2% cost** gross proxy | makespan **-81.7%** |
| Real operational-task stack e2e, 4 parallel batch-2, 2 FAILs (then cap 3, never binding) | 8/arm gate219 | 8/8 219/219 both final | **-88.1% cost** gross proxy, escalations paid | makespan **-73.3%** |
| Coding explicit-spec stack e2e, 4 parallel batch-2, 0 FAILs | 8/arm gate203 | 8/8 203/203 both final and cheap first-pass | **-93.2% cost** gross proxy | makespan **-87.1%** |
| Mixed-difficulty cascade, pooled escalation | 120 task-arms | 118/120 (all-Sonnet 120/120) | **18.6% of all-Sonnet cost** | break-even fail rate 23.6% |

**Quality first, no escalation cap:** escalate every gate FAIL; pooled chunking (≤6/call) is packaging only, residuals continue up to the top step. Cost is reported bounded (FAILs, escalations per step, total cost, escalation share, residual FAILs with cause), not a blocking ceiling. Historical cap-3 runs had ≤2 FAILs, so the cap never bound and numbers above are unchanged. Cap-hit run (n=8/arm, 391-check gate, 5/8 FAILs from an underspecified aggregate convention): makespan −63.5%, cost −81.1% gross proxy, quality 4/8 vs baseline 5/8 — escalation cannot resolve ambiguity (1/3 closed, advisor 0/3); define the convention in the brief or add a local recomputation gate.

**Aggregate gate-recalc, adopted on underspecified briefs:** when the final aggregate is deterministically derivable from per-element fields, the executor returns only the elements (no final aggregate in its schema) and local code computes the aggregate under an explicit, versioned policy convention; never change components, and if the aggregate is not derivable from the returned elements, clarify the convention in the brief instead. Per-element FAILs still escalate, all of them, with no cap. Measured end-to-end (n=8/arm, 401-check gate, underspecified aggregate convention): recalc **8/8 401/401 first-pass, 0 escalations, makespan −84.0%, cost −89.1% gross proxy vs sequential strong+advisor baseline**; same-base control with executor-computed aggregate finished 4/8 397/401 with 3 escalations, so recalc was **−46.5% makespan and −39.3% gross vs control** (executor gross identical — the saving is avoided escalation). Limits: n=8 synthetic, one replica, proxy prices, conservative baseline; the test measures the mechanism, not whether the encoded convention is the right business policy — if the policy is wrong the error becomes systematic; per-element escalation was unexercised in the recalc arm (0 element FAILs). Heavy per-element replica (n=8/arm, 524-check gate, 60-96 rows/task): recalc final **8/8 524/524, first-pass 6/8, 2 per-element FAILs escalated and corrected 2/2, makespan -72.0%, cost -79.2% gross proxy vs baseline** (-6.1% vs same-base control at 4/8; cache-adjusted -81.1%). Quality and the per-element escalation path are validated; the -80% gross cost target is **not demonstrated at this load** (missed by 0.8pp; escalations were 26% of gross and bought 2 corrected tasks, so budget escalation in proportion to the per-element FAIL rate). Replica limits: n=8 synthetic, one replica, proxy prices, historical cap-3 in that run (2 of 3 used, no cap hit; more than 3 FAILing tasks unmeasured — policy remains no-cap), executor variance across arms, not poolable with the lighter run.

Why it works: every call pays a fixed harness/context floor. Six tasks in
one call pay it once. The saving is structural, not model magic — it held
across Claude Code, agy and Codex.

## 🎛️ Auto-tune, user wins

Batch size is measured, not hard-coded: `scripts/autotune.py` probes
3/6/9/12 on your provider/model/harness with constraints-first scoring
(parse failures = disqualified). A user-fixed size in
`~/.config/batchgate/config.json` (see `config.example.json`) always wins.

## When NOT to use it

Dependent tasks, long tasks, ungated tasks, latency-critical single tasks,
shared-context work where tasks must see each other. Batchgate is for
scout / review / classify / fix batches with a real check per task.

## Honest limits

Small n, gated independent minute/medium tasks, ceiling effects in several
runs; escalation variance dominates when the advisor is left on (measured
+75.8% cost) — hence advisor-off verification is part of the method, not
an option. Claim only what you measured; we do.

## Sister skill

**[once-bitten](https://github.com/samupitto/once-bitten)** — correct your
agent once, compile the correction into a deterministic check, and it can't
ship that mistake again (10/10 real corrections converted).

MIT licensed. ⭐ Star it if your quota burns faster than your tasks finish.
