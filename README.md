# lock-fleet-desk

A small tool for the person who keeps a fleet of wireless battery locks working in hospitals and offices: which locks need a visit, which need a phone call to the supplier, and which are not a lock problem at all. I wrote it after reading how a smart locker company describes the job: test the hardware, watch how it behaves in real places, install, support customers and agree improvements with suppliers.

The data in `data/locks.csv` is made up (twelve locks, four gateways, three sites).

    python -m lfd.report data 2026-12-26
    python -m pytest

## What it does

- Reads one line per lock: site, gateway, production batch, age, battery, signal strength, last time it reported.
- **Gateway first.** If half or more of the locks behind a gateway have gone silent, it says check the gateway and does not list each lock. Ten visits to ten locks would be wasted when one cable has come out.
- **A single silent lock** gets its own line: check the battery, then range.
- **Battery** at 25% goes on the list for the next visit, at 10% it is this week.
- **Weak signal** (below minus 115 dBm) is listed even when the battery is fine, because those locks will drop out first when the room changes.
- **Supplier questions.** The same problem on three or more young locks from one batch is a question for the supplier. Old locks do not count, that is wear.
- `docs/test_and_install_checklist.md` is the bench test, the installation steps and the three questions I would ask before driving to a customer.

All limits are in `lfd/rules.py`. They are my guesses and should be set from the real data sheet.

## What worked and what did not

My first version said batch B8 had six bad locks. Three of them were only silent because their gateway was down, so the batch looked worse than it was and the supplier would have been blamed for a power cable. Locks behind a dead gateway are now left out of the batch count, and there is a test for it. B8 still shows three, because those three really do have low batteries after under three months.

What it cannot do: it does not know the real battery curve or what a normal reporting interval is, so the limits are guesses, and a lock that fails without warning will not show up here before it fails.
