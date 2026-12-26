"""python -m lfd.report data 2026-12-26"""
import sys
from datetime import datetime

from . import fleet


def build(folder, now):
    locks = fleet.load_locks(f"{folder}/locks.csv")
    out = [f"Lock fleet, {now:%Y-%m-%d %H:%M}, {len(locks)} locks", ""]
    findings = fleet.diagnose(locks, now)
    order = {"gateway": 0, "silent": 1, "battery_critical": 2, "weak_signal": 3, "battery_low": 4}
    for f in sorted(findings, key=lambda f: (order[f["kind"]], f["target"])):
        out.append(f"  {f['kind']:<17} {f['target']:<8} {f['action']}")
    if not findings:
        out.append("  nothing to do")
    suspects = fleet.batch_suspects(locks, now)
    out.append("")
    out.append("SUPPLIER QUESTIONS")
    for batch, ids in suspects.items():
        out.append(f"  batch {batch}: {len(ids)} young locks with the same problem ({', '.join(ids)}), ask the supplier")
    if not suspects:
        out.append("  none")
    return "\n".join(out)


def main(argv=None):
    argv = argv or sys.argv[1:]
    if len(argv) != 2:
        print("usage: python -m lfd.report <data folder> <YYYY-MM-DD>")
        return 2
    print(build(argv[0], datetime.fromisoformat(argv[1] + "T12:00")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
