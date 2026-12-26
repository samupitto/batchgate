# batchgate
**Start cheap. Escalate only when a real check fails.**
A skill + deterministic skeleton for agent batches: batch independent gated tasks to a cheap model (6/call, 12 quota-bound), gate every task, escalate only failures — cheap retry first, then one advisor step — with a <=1000-char cut handoff instead of replaying the transcript.
```bash
python3 scripts/batchgate.py demo
```
Measured on a home AI cluster across three subscriptions: batching cut tokens 49-63% at equal gate quality; batch-12 replicated at -18.5% tokens/task vs batch-6; cut handoff -22.2% tokens at equal quality. Full table + honest limits: [benchmark/RESULTS.md](benchmark/RESULTS.md).
Auto-tune batch size per provider/model/harness: `python3 scripts/autotune.py --help` (probe candidates 3/6/9/12, constraints-first scoring, user config in `config.example.json` always wins).
Install the skill: copy `skills/batchgate/` into your agent skills directory.
MIT.
