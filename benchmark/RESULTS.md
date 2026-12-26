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
| Mixed cascade pooled vs all-Sonnet batched | 120/arm | 118/120 vs 120/120 | cost 18.6% of Sonnet, 11.2% of Opus | worse (282s vs 176s wall sum) |
| Parallel batches e2e (2x batch-3 cheap vs sequential strong+advisor) | 6/arm gate74 | 6/6 74/74 both | cost -95.3% proxy | makespan -74.3% |
| Wide-gate escalation e2e (balanced parallel batch-3, 1 FAIL escalated) | 6/arm gate136 | 6/6 136/136 both final (cheap first-pass 5/6) | cost -93.0% gross / -93.8% cache-adj proxy, escalation paid | makespan -77.1% |
| Multi-FAIL escalation e2e (parallel batch-4, 2 reasoning FAILs, cap 3) | 8/arm gate302 | 8/8 302/302 final vs baseline 7/8 301/302 (cheap first-pass 6/8) | cost -84.7% gross / -86.2% cache-adj proxy, escalations paid | makespan -53.8% (thin margin) |
| Batch-2 reasoning-heavy e2e (4 parallel batch-2, 0 FAILs, escalation cap 3 unexercised) | 8/arm gate328 | 8/8 328/328 both (cheap first-pass 8/8) | cost -89.2% gross / -90.5% cache-adj proxy | makespan -81.7% (net-SSH -78.7%, duration_ms -75.6%) |
| Real operational-task stack e2e (4 parallel batch-2, 2 reasoning/counting FAILs, cap 3) | 8/arm gate219 | 8/8 219/219 both final (cheap first-pass 6/8 vs baseline 8/8) | cost -88.1% gross / -90.0% cache-adj proxy, escalations paid | makespan -73.3% (net-SSH -70.9%, duration_ms -67.4%) |
| Coding explicit-spec stack e2e (4 parallel batch-2, 0 FAILs, escalation cap 3 unexercised) | 8/arm gate203 | 8/8 203/203 both final and cheap first-pass | cost -93.2% gross / -94.3% cache-adj proxy | makespan -87.1% (net-SSH -85.9%, duration_ms -84.0%) |
| Mixed cascade break-even | 120/arm | cheap fail 3/120 pooled, 3/3 resolved | break-even failure rate 23.6% vs Sonnet, 40.6% vs Opus | — |
Limits: small n, gated independent minute/medium tasks, ceiling effects (mixed hard tier too easy: 2.5% cheap failure vs 15-30% expected, so the 81% saving is mix-inflated; break-even 23.6% is the transferable number); escalation variance dominates when advisor left on (measured +75.8% cost) — hence advisor-off verification is part of the method. Real operational-task stack limits: n=8 real audit/counting/ranking JSON tasks with complete data in the brief, one replica, cap-hit (>3 FAILs) still unexercised, first-pass cheap below baseline (6/8 vs 8/8, parity only after escalation), lot makespan/throughput not single urgent-task latency; does not validate long coding, irreversible judgment, context-search or ambiguous tasks. Coding explicit-spec stack limits: n=8 single-file self-contained coding tasks, one replica, ceiling both arms (parity at the top, not proof for harder/ambiguous coding), explicit complete spec/declared edge cases with distractors in the brief; escalation on coding and cap-hit (>3 FAILs) unexercised (0 FAILs); lot makespan/throughput not single urgent-task latency; does not validate multi-file repo search, debugging existing code, ambiguous/long coding or irreversible judgment. Baselines are batched too: comparing a batched cascade to unbatched singles would credit cascade with batching's saving.

Multi-FAIL limits: n=8 synthetic, cap-hit (>3 FAILs) unexercised, reasoning-heavy latency fragile with batch-4 (net-SSH -47.0%, duration_ms -40.3% sensitivities below -50% target). Batch-2 reasoning-heavy limits: n=8 synthetic, 0 FAILs so escalation/cap-hit unexercised there, batch-2 vs batch-4 unpaired (different tasks), makespan/throughput gain not single-task latency (allocated median -34.4%).
