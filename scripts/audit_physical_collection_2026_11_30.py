#!/usr/bin/env python3
"""Check November 30 inventory and latest November 29 deck archive."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from audit_physical_collection_2026_11_23 import read_csv, available_csv

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "physical_collection"

FROZEN = BASE / "2026-11-30" / "live_state"

def verify(write=False):
    state = json.loads((FROZEN / "current_status.json").read_text())
    snap = BASE / "2026-11-30"
    manifest = json.loads((snap / "manifest.json").read_text())
    assert state["as_of_date"] == manifest["as_of_date"] == "2026-11-30"
    source = ROOT / state["source_master_inventory"]
    assert hashlib.sha256(source.read_bytes()).hexdigest() == state["source_master_inventory_sha256"] == manifest["source_inventory_sha256"]
    owned = read_csv(source)
    prior = read_csv(BASE / "2026-11-29" / "Every_Card_we_own_IRL.csv")
    event = json.loads((ROOT / state["reconciliation_event"]).read_text())
    assert dict(owned - prior) == event["added_or_increased_by_name"]
    assert not prior - owned
    assert (sum(owned.values()), len(owned)) == (1617, 934)
    assert (sum((owned-prior).values()), len(set(owned)-set(prior))) == (33, 28)
    deck_manifest_path = ROOT / state["source_deck_manifest"]
    dm = json.loads(deck_manifest_path.read_text())
    assert dm["source_archive_sha256"] == state["source_archive_sha256"]
    total = Counter()
    for n, src in dm["source_deck_mapping"].items():
        archived = (deck_manifest_path.parent / src).read_bytes()
        assert hashlib.sha256(archived).hexdigest() == dm["file_sha256"][src]
        path = FROZEN / "current_decks" / n
        assert path.read_bytes() == archived
        counts = read_csv(path)
        assert sum(counts.values()) == dm["deck_counts"][n]
        total.update(counts)
    xander = read_csv(FROZEN / "current_decks" / "Xander_EDH_IRL.csv")
    assert xander["Lord Xander, the Collector"] == xander["Lutri, the Spellchaser"] == 1
    assert sum(xander.values()) == 101
    assert xander["Gandalf, Goblins' Bane // Flameshape"] == 1 and not xander["Test of Priorities"]
    assert state["xander_companion_counted_outside_main_deck"]
    assert set(state["built_decks"]) == set(dm["source_deck_mapping"])
    assert sum(total.values()) == 461
    missing = total - owned
    assert missing == Counter({"Fireblast": 2, "Kessig Flamebreather": 1, "Lava Dart": 2, "Voldaren Epicure": 4})
    assert state["proxies_by_name"] == dict(missing)
    assert state["proxy_cards_pending"] == sum(missing.values()) == 9
    assert state["reserved_cards"] == state["physical_deck_cards_reserved"] == 452
    pool = owned - total
    assert (sum(pool.values()), len(pool)) == (1165, 696)
    assert (sum((prior-total).values()), len(prior-total)) == (1136, 669)
    assert (state["owned_cards"], state["owned_distinct_names"], state["available_cards"], state["available_distinct_names"]) == (1617, 934, 1165, 696)
    expected = available_csv(pool, owned)
    path = FROZEN / "current_available.csv"
    if write:
        path.write_bytes(expected)
    else:
        assert path.read_bytes() == expected
    result = {"verified": True, "as_of_date": "2026-11-30", "owned": 1617, "distinct_owned": 934, "available": 1165, "available_names": 696, "physical_reserved": 452, "incoming_proxies": 9}
    print(json.dumps(result, sort_keys=True))
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    verify(write=p.parse_args().write)
