#!/usr/bin/env python3
"""Audit the exact owner-confirmed December 5 Xander one-for-one swap."""
import argparse
import json
from audit_physical_collection_2026_11_23 import ROOT, BASE, read_csv
from audit_physical_collection_2026_12_05 import verify as verify_mail
from audit_physical_collection_xander import verify_locked_update

def verify(write=False, state_dir=None):
    if state_dir is None:
        frozen = BASE / "2026-12-06" / "live_state_before_update"
        state_dir = frozen if frozen.exists() else BASE
    state = json.loads((state_dir / "current_status.json").read_text())
    assert state["collection_revision"] == "2026-12-05-xander-approved"
    event = json.loads((ROOT / state["xander_current_deck_update_event"]).read_text())
    assert event["added"] == {"Maestros Charm": 1} and event["removed"] == {"Izzet Charm": 1}
    result = verify_locked_update(state_dir, write, verify_mail)
    pool = read_csv(state_dir / "current_available.csv")
    assert (result["physical_reserved"], sum(pool.values()), len(pool)) == (521, 1324, 782)
    assert (pool["Izzet Charm"], pool["Maestros Charm"]) == (2, 0)
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    verify(write=p.parse_args().write)
