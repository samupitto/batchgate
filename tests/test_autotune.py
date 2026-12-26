import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from autotune import probe_plan, score_probe, resolve_batch, probe_key

ROWS = [  # our measured shape: tokens/task falls, wall flat, quality equal
    {"batch_size": 3, "tasks": 24, "passed": 24, "parse_fail": 0, "tokens": 120000, "wall_s": 150, "rounds": 2},
    {"batch_size": 6, "tasks": 24, "passed": 24, "parse_fail": 0, "tokens": 84000, "wall_s": 130, "rounds": 2},
    {"batch_size": 9, "tasks": 24, "passed": 24, "parse_fail": 0, "tokens": 70000, "wall_s": 128, "rounds": 2},
    {"batch_size": 12, "tasks": 24, "passed": 24, "parse_fail": 0, "tokens": 62000, "wall_s": 132, "rounds": 2},
]

class TestAutotune(unittest.TestCase):
    def test_quota_picks_12(self):
        self.assertEqual(score_probe(ROWS, "quota"), 12)
    def test_latency_picks_smallest_near_best(self):
        self.assertIn(score_probe(ROWS, "latency"), (6, 9))
    def test_parse_fail_disqualifies(self):
        rows = [dict(r) for r in ROWS]; rows[3]["parse_fail"] = 1
        self.assertNotEqual(score_probe(rows, "quota"), 12)
    def test_quality_drop_disqualifies(self):
        rows = [dict(r) for r in ROWS]; rows[3]["passed"] = 20
        self.assertNotEqual(score_probe(rows, "quota"), 12)
    def test_unreplicated_over_6_rejected(self):
        rows = [dict(r, rounds=1) for r in ROWS]
        self.assertEqual(score_probe(rows, "quota"), 6)
    def test_insufficient_evidence_none(self):
        self.assertIsNone(score_probe(ROWS[:1], "quota"))
    def test_default_6_no_config(self):
        r = resolve_batch(cfg={}, cache={})
        self.assertEqual((r["batch_size"], r["source"]), (6, "default"))
    def test_user_fixed_wins_over_cache(self):
        key = probe_key("p", "m", "h", "default", "balanced")
        r = resolve_batch(provider="p", model="m", harness="h",
                          cfg={"mode": "fixed", "batch_size": 3},
                          cache={key: {"batch_size": 12, "ts": 9999999999}})
        self.assertEqual((r["batch_size"], r["source"]), (3, "config-fixed"))
    def test_cli_wins_and_caps(self):
        r = resolve_batch(cli_batch=99, cfg={}, cache={})
        self.assertEqual(r["batch_size"], 12)
    def test_latency_cap_6(self):
        r = resolve_batch(cli_batch=12, objective="latency", cfg={}, cache={})
        self.assertEqual(r["batch_size"], 6)
    def test_output_guard_shrinks(self):
        r = resolve_batch(cli_batch=12, cfg={}, cache={},
                          est_output_tokens=1000, max_output_tokens=8000)
        self.assertLessEqual(r["batch_size"], 5)
    def test_zero_tokens_wall_no_zero_division(self):
        rows=[dict(r, tokens=0, wall_s=0) for r in ROWS]
        self.assertIsNone(score_probe(rows, "balanced"))
        rows=[dict(r) for r in ROWS]; rows[1]["tokens"]=0
        self.assertIsNone(score_probe(rows, "balanced"))
    def test_probe_plan_shape(self):
        plan = probe_plan()
        self.assertEqual(len(plan), 8)
        self.assertTrue(all(p["advisor"] == "off-verified" for p in plan))

if __name__ == "__main__":
    unittest.main()
