#!/usr/bin/env python3
"""Verify December 1 exact source files and six active deck allocations."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from audit_physical_collection_2026_11_23 import read_csv, available_csv

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "physical_collection"

def verify(write=False):
    frozen = BASE / "2026-12-01" / "live_state"
    state = json.loads((frozen / "current_status.json").read_text())
    snap = BASE / "2026-12-01"
    manifest = json.loads((snap / "manifest.json").read_text())
    assert state["as_of_date"] == manifest["as_of_date"] == "2026-12-01"
    for n, h in manifest["file_sha256"].items():
        assert hashlib.sha256((snap / n).read_bytes()).hexdigest() == h
    source = ROOT / state["source_master_inventory"]
    assert hashlib.sha256(source.read_bytes()).hexdigest() == state["source_master_inventory_sha256"]
    owned = read_csv(source)
    prior = read_csv(BASE / "2026-11-30" / "Every_Card_we_own_IRL.csv")
    event = json.loads((ROOT / state["reconciliation_event"]).read_text())
    assert dict(owned-prior) == event["added_or_increased_by_name"]
    assert not prior-owned
    assert (sum(owned.values()), len(owned)) == (1630, 944)
    assert (sum((owned-prior).values()), len(set(owned)-set(prior))) == (13, 10)
    dm_path = ROOT / state["source_deck_manifest"]
    dm = json.loads(dm_path.read_text())
    assert dm["source_archive_sha256"] == state["source_archive_sha256"]
    total = Counter()
    for n, src in dm["source_deck_mapping"].items():
        archived = (dm_path.parent / src).read_bytes()
        assert hashlib.sha256(archived).hexdigest() == dm["file_sha256"][src]
        path = frozen / "current_decks" / n
        expected = (ROOT / state["xander_current_deck_source"]).read_bytes() if n == "Xander_EDH_IRL.csv" else archived
        assert path.read_bytes() == expected
        counts = read_csv(path)
        assert sum(counts.values()) == dm["deck_counts"][n]
        total.update(counts)
    xander = read_csv(frozen / "current_decks" / "Xander_EDH_IRL.csv")
    prior_xander = read_csv(dm_path.parent / dm["source_deck_mapping"]["Xander_EDH_IRL.csv"])
    xe = json.loads((ROOT / state["xander_current_deck_update_event"]).read_text())
    assert dict(xander-prior_xander) == xe["added"]
    assert dict(prior_xander-xander) == xe["removed"]
    assert sum((xander-prior_xander).values()) == sum((prior_xander-xander).values()) == 14
    assert xander["Lord Xander, the Collector"] == xander["Lutri, the Spellchaser"] == 1
    assert sum(xander.values()) == 101
    assert state["xander_companion_counted_outside_main_deck"]
    assert set(state["built_decks"]) == set(dm["source_deck_mapping"])
    assert len(state["built_decks"]) == 6 and sum(total.values()) == 521
    missing = total-owned
    assert missing == Counter({"Fireblast": 2, "Kessig Flamebreather": 1, "Lava Dart": 2, "Voldaren Epicure": 4})
    assert state["proxies_by_name"] == dict(missing)
    assert state["proxy_cards_pending"] == sum(missing.values()) == 9
    assert state["reserved_cards"] == state["physical_deck_cards_reserved"] == 512
    pool = owned-total
    assert (sum(pool.values()), len(pool)) == (1118, 695)
    assert (state["owned_cards"], state["owned_distinct_names"], state["available_cards"], state["available_distinct_names"]) == (1630, 944, 1118, 695)
    expected = available_csv(pool, owned)
    path = frozen / "current_available.csv"
    if write:
        path.write_bytes(expected)
    else:
        assert path.read_bytes() == expected
    result = {"verified": True, "as_of_date": "2026-12-01", "owned": 1630, "distinct_owned": 944, "available": 1118, "available_names": 695, "physical_reserved": 512, "incoming_proxies": 9}
    print(json.dumps(result, sort_keys=True))
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    verify(write=p.parse_args().write)
