import csv
from collections import defaultdict
from datetime import datetime

from . import rules


def load_locks(path):
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            r["battery"] = int(r["battery"])
            r["rssi"] = int(r["rssi"]) if r["rssi"].strip() else None
            r["last_seen"] = datetime.fromisoformat(r["last_seen"]) if r["last_seen"].strip() else None
            out.append(r)
    return out


def silent(lock, now):
    if lock["last_seen"] is None:
        return True
    return (now - lock["last_seen"]).total_seconds() / 3600 > rules.SILENT_HOURS


def diagnose(locks, now):
    """One finding per problem, with the most likely cause first.

    The point is to avoid sending someone to ten locks when one gateway is down."""
    by_gw = defaultdict(list)
    for l in locks:
        by_gw[l["gateway"]].append(l)
    findings = []
    gateway_down = set()
    for gw, items in by_gw.items():
        quiet = [l for l in items if silent(l, now)]
        if len(items) >= 2 and len(quiet) / len(items) >= rules.GATEWAY_BLAME_SHARE:
            gateway_down.add(gw)
            findings.append({"kind": "gateway", "target": gw, "locks": [l["id"] for l in quiet],
                             "action": f"check gateway {gw} first (power, network cable, antenna); "
                                       f"{len(quiet)} of {len(items)} locks behind it are silent"})
    for l in locks:
        if l["gateway"] in gateway_down and silent(l, now):
            continue  # already explained by the gateway
        if silent(l, now):
            findings.append({"kind": "silent", "target": l["id"], "locks": [l["id"]],
                             "action": "lock silent while its gateway is fine: check battery, then range and the lock itself"})
            continue
        if l["battery"] <= rules.CRITICAL_BATTERY_PCT:
            findings.append({"kind": "battery_critical", "target": l["id"], "locks": [l["id"]],
                             "action": "replace the batteries this week, the lock can stop working"})
        elif l["battery"] <= rules.LOW_BATTERY_PCT:
            findings.append({"kind": "battery_low", "target": l["id"], "locks": [l["id"]],
                             "action": "add to the next visit to this site"})
        if l["rssi"] is not None and l["rssi"] <= rules.WEAK_SIGNAL_DBM:
            findings.append({"kind": "weak_signal", "target": l["id"], "locks": [l["id"]],
                             "action": "link is weak: check where the lock sits, metal doors and lockers cut the signal; consider a second gateway"})
    return findings


def batch_suspects(locks, now):
    """Same problem on several locks from one production batch is a supplier question."""
    bad = defaultdict(list)
    # a lock that is quiet only because its gateway is down says nothing about its batch
    down = {f["target"] for f in diagnose(locks, now) if f["kind"] == "gateway"}
    for l in locks:
        if l["gateway"] in down and silent(l, now):
            continue
        faulty = l["battery"] <= rules.LOW_BATTERY_PCT or silent(l, now)
        if faulty and int(l["age_days"]) < 120:
            bad[l["batch"]].append(l["id"])
    return {b: ids for b, ids in bad.items() if len(ids) >= rules.BATCH_REPEAT}
