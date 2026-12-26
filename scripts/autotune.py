#!/usr/bin/env python3
"""Machine-independent batch-size auto-tune for batchgate.

Batch size is NOT a CPU property for hosted models. It depends on the
provider/model/harness fixed overhead per call, output length per task,
parse reliability, latency and quota pressure. For local models the machine
only enters through measured latency/tokens, never as a hard-coded table.

Safe defaults: batch 6, candidates 3/6/9/12, hard cap 12, latency-bound cap 6.
User override always wins: CLI > env > config file > fresh auto-tune cache > 6.
Stdlib only, no model calls: the probe runner is the caller's agent harness;
this module plans the probe and scores its measurements deterministically.
"""
import argparse, hashlib, json, os, random, sys, time
from pathlib import Path

DEFAULT_BATCH = 6
CANDIDATES = (3, 6, 9, 12)
HARD_CAP = 12
CACHE_TTL_S = 30 * 24 * 3600
MIN_TASKS_PER_CANDIDATE = 12
MIN_ROUNDS_OVER_6 = 2          # >6 needs replication before adoption
QUALITY_TOLERANCE = 0.02       # pass-rate may drop at most 2pp vs batch 3
NEAR_BEST = 0.05               # pick smallest batch within 5% of best score


def config_path():
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "batchgate" / "config.json"


def cache_path():
    base = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "batchgate" / "autotune.json"


def load_config(path=None):
    p = Path(path) if path else config_path()
    if not p.exists():
        return {}
    cfg = json.loads(p.read_text())
    if not isinstance(cfg, dict):
        raise ValueError("config must be a JSON object")
    return cfg


def probe_key(provider, model, harness, task_class, objective):
    raw = "|".join([provider, model, harness, task_class, objective])
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def probe_plan(n_tasks=24, candidates=CANDIDATES, rounds=2, seed=42):
    """Same tasks, every candidate, randomized order per round.

    Advisor must be OFF and verified (only expected model ran) on every
    probe call, otherwise measurements are invalid and must be discarded.
    """
    if n_tasks < MIN_TASKS_PER_CANDIDATE:
        raise ValueError(f"probe needs >={MIN_TASKS_PER_CANDIDATE} tasks")
    rng = random.Random(seed)
    plan = []
    for r in range(rounds):
        order = list(candidates)
        rng.shuffle(order)
        for b in order:
            plan.append({"round": r, "batch_size": b, "n_tasks": n_tasks,
                         "advisor": "off-verified", "same_tasks": True})
    return plan


def score_probe(rows, objective="balanced"):
    """rows: [{batch_size, tasks, passed, parse_fail, tokens, wall_s, rounds}]

    Returns chosen batch size or None (insufficient/unsafe evidence -> default).
    Constraints first (quality, parse), then objective. Smallest near-best wins
    to limit blast radius: a bigger batch must earn its risk.
    """
    by = {}
    for r in rows:
        b = int(r["batch_size"])
        if b not in CANDIDATES or r["tasks"] < MIN_TASKS_PER_CANDIDATE:
            continue
        if b > 6 and r.get("rounds", 1) < MIN_ROUNDS_OVER_6:
            continue
        if r.get("parse_fail", 0) > 0:
            continue
        if r.get("tokens", 0) <= 0 or r.get("wall_s", 0) <= 0:
            continue  # invalid measurement; also guards balanced normalization /0
        by[b] = r
    if 3 not in by or 6 not in by:
        return None
    base_pass = by[3]["passed"] / by[3]["tasks"]
    scored = {}
    for b, r in by.items():
        if r["passed"] / r["tasks"] < base_pass - QUALITY_TOLERANCE:
            continue
        tok, wall = r["tokens"] / r["tasks"], r["wall_s"] / r["tasks"]
        if objective == "quota":
            s = tok
        elif objective == "latency":
            s = wall
        else:  # balanced: normalized vs batch 6
            s = 0.5 * tok / (by[6]["tokens"] / by[6]["tasks"]) \
              + 0.5 * wall / (by[6]["wall_s"] / by[6]["tasks"])
        scored[b] = s
    if not scored:
        return None
    best = min(scored.values())
    return min(b for b, s in scored.items() if s <= best * (1 + NEAR_BEST))


def resolve_batch(cli_batch=None, objective=None, provider="?", model="?",
                  harness="?", task_class="default", cfg=None, cache=None,
                  now=None, est_output_tokens=None, max_output_tokens=None):
    """Precedence: CLI > env > user config (fixed) > fresh cache > default 6."""
    cfg = cfg if cfg is not None else load_config()
    objective = objective or cfg.get("objective", "balanced")
    cap = 6 if objective == "latency" else HARD_CAP
    cap = min(cap, int(cfg.get("max_batch", HARD_CAP)))
    chosen, source = None, None
    if cli_batch is not None:
        chosen, source = int(cli_batch), "cli"
    elif os.environ.get("BATCHGATE_BATCH"):
        chosen, source = int(os.environ["BATCHGATE_BATCH"]), "env"
    elif cfg.get("mode") == "fixed" and cfg.get("batch_size"):
        chosen, source = int(cfg["batch_size"]), "config-fixed"
    elif cfg.get("mode", "auto") == "auto":
        cache = cache if cache is not None else _load_cache()
        key = probe_key(provider, model, harness, task_class, objective)
        hit = cache.get(key)
        now = now if now is not None else time.time()
        if hit and now - hit.get("ts", 0) < CACHE_TTL_S:
            chosen, source = int(hit["batch_size"]), "autotune-cache"
    if chosen is None:
        chosen, source = DEFAULT_BATCH, "default"
    chosen = max(1, min(chosen, cap, HARD_CAP))
    # Output-truncation guard: never let a batch predictably overflow output.
    if est_output_tokens and max_output_tokens:
        while chosen > 1 and chosen * est_output_tokens > 0.7 * max_output_tokens:
            chosen -= 1
            source += "+output-guard"
    return {"batch_size": chosen, "source": source, "objective": objective, "cap": cap}


def _load_cache():
    p = cache_path()
    return json.loads(p.read_text()) if p.exists() else {}


def save_probe(rows, provider, model, harness, task_class, objective="balanced"):
    chosen = score_probe(rows, objective)
    if chosen is None:
        return {"batch_size": DEFAULT_BATCH, "source": "default-insufficient-evidence"}
    cache = _load_cache()
    key = probe_key(provider, model, harness, task_class, objective)
    cache[key] = {"batch_size": chosen, "ts": time.time(), "provider": provider,
                  "model": model, "harness": harness, "task_class": task_class,
                  "objective": objective}
    p = cache_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(cache, indent=1))
    return {"batch_size": chosen, "source": "autotune-probe", "key": key}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("probe-plan")
    p = sub.add_parser("resolve")
    p.add_argument("--batch", type=int)
    p.add_argument("--objective", choices=["quota", "latency", "balanced"])
    p.add_argument("--provider", default="?"); p.add_argument("--model", default="?")
    p.add_argument("--harness", default="?"); p.add_argument("--task-class", default="default")
    a = ap.parse_args()
    if a.cmd == "probe-plan":
        print(json.dumps(probe_plan(), indent=1))
    else:
        print(json.dumps(resolve_batch(a.batch, a.objective, a.provider,
                                       a.model, a.harness, a.task_class), indent=1))


if __name__ == "__main__":
    main()
