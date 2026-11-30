#!/usr/bin/env python3
"""Verify live collection, exact source hashes, prior snapshot and deck allocation."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from audit_physical_collection_2026_11_23 import read_csv, available_csv, INCOMING

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "physical_collection"

FROZEN = BASE / "2026-11-29" / "live_state"

def verify(write=False):
    state = json.loads((FROZEN / "current_status.json").read_text())
    p28, p29 = BASE / "2026-11-28", BASE / "2026-11-29"
    m28, m29 = (json.loads((p / "manifest.json").read_text()) for p in (p28, p29))
    for p, manifest in ((p28, m28), (p29, m29)):
        for n, sha in manifest["file_sha256"].items():
            assert hashlib.sha256((p / n).read_bytes()).hexdigest() == sha, n
    owned = read_csv(ROOT / state["source_master_inventory"])
    previous = read_csv(p28 / "Every_Card_we_own_IRL.csv")
    assert hashlib.sha256((ROOT / state["source_master_inventory"]).read_bytes()).hexdigest() == state["source_master_inventory_sha256"]
    event = json.loads((ROOT / state["reconciliation_event"]).read_text())
    assert dict(owned - previous) == event["added_or_increased_by_name"]
    assert not previous - owned
    assert (sum(previous.values()), len(previous)) == (1483, 857)
    assert (sum(owned.values()), len(owned)) == (1584, 906)
    assert len(owned - previous) == 49 and sum((owned - previous).values()) == 101
    total = Counter()
    for n, source in m28["source_deck_mapping"].items():
        path = FROZEN / "current_decks" / n
        assert path.read_bytes() == (p28 / source).read_bytes(), n
        deck = read_csv(path)
        assert sum(deck.values()) == m28["deck_counts"][n]
        total.update(deck)
    xander = read_csv(FROZEN / "current_decks" / "Xander_EDH_IRL.csv")
    assert xander["Lord Xander, the Collector"] == xander["Lutri, the Spellchaser"] == 1
    assert sum(xander.values()) - 1 == 100
    assert state["xander_companion_counted_outside_main_deck"]
    assert set(state["built_decks"]) == set(m28["source_deck_mapping"])
    assert total - owned == INCOMING
    pool = owned - total
    assert (sum(total.values()), sum(INCOMING.values())) == (461, 13)
    assert (sum(pool.values()), len(pool)) == (1136, 670)
    assert (sum((previous-total).values()), len(previous-total)) == (1035, 621)
    assert (state["owned_cards"], state["owned_distinct_names"], state["available_cards"], state["available_distinct_names"]) == (1584, 906, 1136, 670)
    assert state["physical_deck_cards_reserved"] == 448 and state["proxy_cards_pending"] == 13
    assert state["proxies_by_name"] == dict(INCOMING)
    expected = available_csv(pool, owned)
    path = FROZEN / "current_available.csv"
    if write:
        path.write_bytes(expected)
    else:
        assert path.read_bytes() == expected
    result = {"verified": True, "as_of_date": "2026-11-29", "owned": 1584, "distinct_owned": 906, "available": 1136, "available_names": 670, "physical_reserved": 448, "incoming_proxies": 13}
    print(json.dumps(result, sort_keys=True))
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    verify(write=p.parse_args().write)
