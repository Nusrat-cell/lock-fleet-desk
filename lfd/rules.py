"""Limits in one place. They are my guesses for a battery powered wireless lock and should be set from the supplier's data sheet."""

LOW_BATTERY_PCT = 25
CRITICAL_BATTERY_PCT = 10
# A lock that has not reported for this many hours is silent. Most report a few times a day.
SILENT_HOURS = 36
# Signal strength in dBm. Weaker than this is a bad link, even if packets still arrive.
WEAK_SIGNAL_DBM = -115
# If this share of the locks behind one gateway is silent, blame the gateway first.
GATEWAY_BLAME_SHARE = 0.5
# Same fault on this many locks from one batch points at the batch, not at the installation.
BATCH_REPEAT = 3
