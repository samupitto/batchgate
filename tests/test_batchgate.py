import sys; sys.path.insert(0, "scripts")
from batchgate import plan, escalate, handoff
def test_batch6(): assert plan([{"id":str(i)} for i in range(13)])["batches"] == [[str(i) for i in range(6)],[str(i) for i in range(6,12)],["12"]]
def test_quota12(): assert plan([{"id":str(i)} for i in range(13)], quota_bound=True)["batch_size"] == 12
def test_solo_ungated(): assert plan([{"id":"a","gated":False}])["solo"] == ["a"]
def test_pass_never_escalates(): assert escalate({"id":"x","passed":True})["action"] == "accept"
def test_retry_then_advisor():
    assert escalate({"id":"x","passed":False,"attempts":1})["action"] == "cheap-retry"
    assert escalate({"id":"x","passed":False,"attempts":2,"ratio":0.3})["effort"] == "high"
def test_handoff_limit():
    assert len(handoff("g","f","s","r","n")) <= 1000
    try: handoff("g","x"*2000,"s","r","n"); assert False
    except ValueError: pass
from batchgate import pooled_escalate
def test_pooled_only_fails_max6():
    rs=[{"id":str(i),"passed":i%2==0,"ratio":0.3,"attempts":1} for i in range(30)]
    out=pooled_escalate(rs)
    assert all(len(p)<=6 for p in out["advisor_pools"])
    assert sum(len(p) for p in out["advisor_pools"])==15
    assert len(out["accept"])==15 and out["cheap_retry"]==[]
def test_pooled_near_fail_retry():
    out=pooled_escalate([{"id":"a","passed":False,"ratio":0.8,"attempts":1},{"id":"b","passed":True}])
    assert out["cheap_retry"]==["a"] and out["advisor_pools"]==[] and out["accept"]==["b"]
def test_plan_rejects_nonpositive_batch_size():
    for bad in (-1, 0):
        try: plan([{"id":"a"},{"id":"b"}], batch_size=bad); assert False, bad
        except ValueError: pass
