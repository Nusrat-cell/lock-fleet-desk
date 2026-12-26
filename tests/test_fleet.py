from datetime import datetime

from lfd import fleet

NOW = datetime(2026, 12, 26, 12, 0)


def locks():
    return fleet.load_locks("data/locks.csv")


def kinds():
    return {(f["kind"], f["target"]) for f in fleet.diagnose(locks(), NOW)}


def test_gateway_blamed_when_most_locks_silent():
    k = kinds()
    assert ("gateway", "GW2") in k


def test_locks_behind_dead_gateway_are_not_listed_one_by_one():
    k = kinds()
    assert not any(t in ("L04", "L05", "L06") for _, t in k)


def test_single_silent_lock_is_its_own_finding():
    assert ("silent", "L12") in kinds()


def test_battery_levels():
    k = kinds()
    assert ("battery_critical", "L07") in k
    assert ("battery_low", "L03") in k
    assert ("battery_low", "L08") in k
    assert ("battery_low", "L01") not in k


def test_weak_signal_found_even_with_good_battery():
    k = kinds()
    assert ("weak_signal", "L11") in k and ("weak_signal", "L08") in k


def test_batch_suspect_needs_young_locks_and_repeat():
    s = fleet.batch_suspects(locks(), NOW)
    assert "B8" in s
    assert "B7" not in s  # old locks, normal wear
    assert "B9" not in s


def test_never_seen_lock_counts_as_silent():
    l = [x for x in locks() if x["id"] == "L12"][0]
    assert fleet.silent(l, NOW)


def test_one_lock_gateway_does_not_trigger_gateway_blame():
    f = fleet.diagnose(locks(), NOW)
    assert ("gateway", "GW4") not in {(x["kind"], x["target"]) for x in f}


def test_gateway_outage_does_not_blame_the_batch():
    s = fleet.batch_suspects(locks(), NOW)
    assert s["B8"] == ["L07", "L08", "L09"]
