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
