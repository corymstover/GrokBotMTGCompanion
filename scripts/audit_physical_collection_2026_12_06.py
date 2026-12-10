#!/usr/bin/env python3
"""Verify the December 6 owner-export allocation and exact source hashes."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from audit_physical_collection_2026_11_23 import ROOT, BASE, read_csv, available_csv

def verify(write=False, state_dir=None):
    if state_dir is None:
        frozen = BASE / "2026-12-09" / "live_state_before_update"
        state_dir = frozen if frozen.is_dir() else BASE
    state = json.loads((state_dir / "current_status.json").read_text())
    assert state["collection_revision"] == "2026-12-06-full-update"
    event = json.loads((ROOT / state["reconciliation_event"]).read_text())
    master = ROOT / state["source_master_inventory"]
    raw = ROOT / state["uploaded_master_inventory_path"]
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    manifest = json.loads((master.parent / "manifest.json").read_text())
    assert sha(master) == state["source_master_inventory_sha256"] == manifest["source_inventory_sha256"] == event["source_master_inventory_sha256"]
    assert sha(raw) == state["uploaded_master_inventory_sha256"] == manifest["uploaded_inventory_sha256"] == event["uploaded_master_inventory_sha256"]
    owned = read_csv(master)
    aggregated = Counter()
    duplicates = {}
    with raw.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == ["Quantity", "Name"]
        for row in reader:
            name, q = row["Name"], row["Quantity"]
            assert name and name.strip() == name and q.isdecimal() and int(q) > 0
            if name in aggregated:
                duplicates.setdefault(name, [aggregated[name]]).append(int(q))
            aggregated[name] += int(q)
    assert aggregated == owned
    assert duplicates == state["duplicate_source_rows_aggregated"] == event["duplicate_source_rows_aggregated"]
    assert master.read_bytes() == available_csv(aggregated, aggregated)
    prior = read_csv(ROOT / event["prior_master_inventory"])
    assert dict(owned-prior) == event["added_or_increased_by_name"]
    assert dict(prior-owned) == event["removed_or_decreased_by_name"] == {}
    assert (sum(owned.values()), len(owned), sum((owned-prior).values()), len(owned.keys()-prior.keys())) == (2115, 1131, 270, 68)
    assert (state["owned_cards"], state["owned_distinct_names"]) == (2115, 1131)
    frozen = (ROOT / event["prior_live_state"]).parent
    dm_path = ROOT / state["source_deck_manifest"]
    dm = json.loads(dm_path.read_text())
    assert dm["source_archive_sha256"] == state["source_archive_sha256"] == manifest["source_archive_sha256"]
    mapping = dm["source_deck_mapping"]
    assert set(mapping) == set(state["built_decks"]) == {p.name for p in (state_dir / "current_decks").glob("*.csv")}
    assert set(state["active_built_decklists"]) == set(mapping)
    total = Counter()
    commanders = {"Xander_EDH_IRL.csv": "Lord Xander, the Collector", "Dihada_EDH_IRL.csv": "Dihada, Binder of Wills", "Korvold_Jund_EDH_IRL.csv": "Korvold, Fae-Cursed King", "Yshtola_EDH_IRL.csv": "Y'shtola, Night's Blessed", "Wick_EDH_IRL.csv": "Wick, the Whorled Mind"}
    for name, src in mapping.items():
        live = state_dir / "current_decks" / name
        source = dm_path.parent / src
        assert live.read_bytes() == source.read_bytes()
        assert sha(live) == dm["file_sha256"][src] == event["deck_sha256"][name]
        assert state["active_built_decklists"][name] == f"data/physical_collection/current_decks/{name}"
        c = read_csv(live)
        size = 101 if name == "Xander_EDH_IRL.csv" else 100 if name in commanders else 60
        assert sum(c.values()) == dm["deck_counts"][name] == size
        if name in commanders:
            assert c[commanders[name]] == 1
        if name == "Xander_EDH_IRL.csv":
            assert c["Lutri, the Spellchaser"] == 1 and state["xander_companion_counted_outside_main_deck"]
        old = frozen / "current_decks" / name
        before = read_csv(old) if old.exists() else Counter()
        assert event["deck_changes"][name] == {"added": dict(c-before), "removed": dict(before-c), "new_deck": not old.exists()}
        total.update(c)
    retired = event["retired_deck"]
    assert retired not in mapping and retired in state["inactive_decks_absent_from_latest_archive"]
    assert read_csv(ROOT / event["retired_deck_prior_list"]) == Counter(event["retired_deck_cards"])
    assert not total-owned and not state["proxies_by_name"] and state["proxy_cards_pending"] == 0
    assert sum(total.values()) == state["reserved_cards"] == state["physical_deck_cards_reserved"] == state["deck_slots_including_xander_companion"] == 561
    pool = owned-total
    assert (sum(pool.values()), len(pool)) == (state["available_cards"], state["available_distinct_names"]) == (1554, 827)
    expected = available_csv(pool, owned)
    assert hashlib.sha256(expected).hexdigest() == state["available_pool_sha256"] == event["available_pool_sha256"]
    path = state_dir / "current_available.csv"
    if write:
        path.write_bytes(expected)
    else:
        assert path.read_bytes() == expected
    result = {"verified": True, "as_of_date": "2026-12-06", "owned": 2115, "distinct_owned": 1131, "available": 1554, "available_names": 827, "physical_reserved": 561, "incoming_proxies": 0}
    print(json.dumps(result, sort_keys=True))
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    verify(write=p.parse_args().write)
