#!/usr/bin/env python3
"""Batchgate planner: batch independent gated tasks, escalate only failures.
Stdlib only. No model calls: this is the deterministic skeleton around your agent.
"""
import argparse, json, sys

def plan(tasks, batch_size=6, quota_bound=False):
    if quota_bound: batch_size = max(batch_size, 12)
    indep = [t for t in tasks if t.get("independent", True) and t.get("gated", True)]
    solo = [t for t in tasks if t not in indep]
    batches = [indep[i:i+batch_size] for i in range(0, len(indep), batch_size)]
    return {"batches": [[t["id"] for t in b] for b in batches],
            "solo": [t["id"] for t in solo], "batch_size": batch_size}

def escalate(result):
    """result: {id, passed, ratio, attempts}. Only failures escalate, never the batch."""
    if result["passed"]: return {"id": result["id"], "action": "accept"}
    if result.get("attempts", 1) < 2:
        return {"id": result["id"], "action": "cheap-retry", "handoff": "cut",
                "include": ["brief", "failed_checks"], "exclude": ["previous_code", "transcript"]}
    effort = "medium" if result.get("ratio", 0) >= 0.6 else "high"
    return {"id": result["id"], "action": "advisor", "handoff": "cut", "effort": effort,
            "include": ["brief", "failed_checks", "attempt_truncated_2000c"],
            "fallback": "full-history if packet invalid or advisor fails gate"}

def handoff(goal, facts, status, risks, nxt, limit=1000):
    p = f"GOAL: {goal}\nFACTS: {facts}\nSTATUS: {status}\nRISKS: {risks}\nNEXT: {nxt}"
    if len(p) > limit: raise ValueError(f"handoff {len(p)} > {limit} chars: cut facts, keep pointers")
    return p

def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--batch", type=int, default=6); p.add_argument("--quota-bound", action="store_true")
    sub.add_parser("escalate"); sub.add_parser("demo")
    a = ap.parse_args()
    if a.cmd == "demo":
        tasks = [{"id": f"t{i}"} for i in range(12)] + [{"id": "dependent", "independent": False}]
        print(json.dumps(plan(tasks), indent=1))
        for r in [{"id":"t0","passed":True},{"id":"t1","passed":False,"ratio":0.8,"attempts":1},
                  {"id":"t2","passed":False,"ratio":0.3,"attempts":2}]:
            print(json.dumps(escalate(r)))
        print(handoff("fix parser", "tests: 3 fail in dates", "attempt1 done", "tz edge", "advisor: dates only"))
        return
    data = json.load(sys.stdin)
    if a.cmd == "plan": print(json.dumps(plan(data, a.batch, a.quota_bound), indent=1))
    else: print(json.dumps([escalate(r) for r in data], indent=1))
if __name__ == "__main__": main()
