#!/usr/bin/env python3
"""Verify December 5 mail inventory and unchanged six-deck allocations."""
import argparse
import hashlib
import json
from collections import Counter
from audit_physical_collection_2026_11_23 import ROOT, BASE, read_csv, available_csv
from audit_physical_collection_2026_12_04_evening import verify as verify_prior

def verify(write=False, state_dir=None):
    if state_dir is None:
        frozen = BASE / "2026-12-05" / "live_state_before_xander_upgrade"
        state_dir = frozen if frozen.exists() else BASE
    state = json.loads((state_dir / "current_status.json").read_text())
    assert state["as_of_date"] == "2026-12-05"
    assert state["collection_revision"] == "2026-12-05-mail-update"
    event = json.loads((ROOT / state["reconciliation_event"]).read_text())
    assert event["owner_confirmed"] and event["active_decks_unchanged"]
    prior_dir = (ROOT / event["prior_live_state"]).parent
    verify_prior(state_dir=prior_dir)
    prior_state = json.loads((prior_dir / "current_status.json").read_text())
    source = ROOT / state["source_master_inventory"]
    manifest = json.loads((source.parent / "manifest.json").read_text())
    sha = lambda raw: hashlib.sha256(raw).hexdigest()
    assert sha(source.read_bytes()) == state["source_master_inventory_sha256"] == event["source_master_inventory_sha256"] == manifest["source_inventory_sha256"]
    assert event["prior_master_inventory"] == prior_state["source_master_inventory"]
    assert event["source_master_inventory"] == state["source_master_inventory"]
    prior = read_csv(ROOT / event["prior_master_inventory"])
    owned = read_csv(source)
    assert dict(owned-prior) == event["added_or_increased_by_name"]
    assert dict(prior-owned) == event["removed_or_decreased_by_name"] == {}
    assert (sum(owned.values()), len(owned), sum((owned-prior).values()), len(set(owned)-set(prior))) == (1845, 1063, 12, 11)
    for key in ("built_decks", "active_built_decklists", "source_deck_manifest", "source_archive_sha256",
                "disassembled_built_decks", "xander_companion_status", "basic_land_building_policy"):
        assert state[key] == prior_state[key], key
    assert len(state["built_decks"]) == event["active_decks"] == 6
    assert set(p.name for p in (state_dir / "current_decks").glob("*.csv")) == set(state["built_decks"])
    total = Counter()
    for name in state["built_decks"]:
        live = state_dir / "current_decks" / name
        raw = live.read_bytes()
        assert raw == (prior_dir / "current_decks" / name).read_bytes(), name
        assert sha(raw) == event["deck_sha256"][name]
        total.update(read_csv(live))
    assert sum(total.values()) == state["reserved_cards"] == state["physical_deck_cards_reserved"] == state["deck_slots_including_xander_companion"] == event["reserved"] == 521
    assert not total-owned
    assert state["proxy_cards_pending"] == event["proxies_pending"] == 0 and state["proxies_by_name"] == {}
    pool = owned-total
    assert pool == read_csv(prior_dir / "current_available.csv") + (owned-prior)
    assert (sum(pool.values()), len(pool)) == (1324, 783)
    assert (state["owned_cards"], state["owned_distinct_names"], state["available_cards"], state["available_distinct_names"]) == (1845, 1063, 1324, 783)
    raw = available_csv(pool, owned)
    assert sha(raw) == state["available_pool_sha256"] == event["available_pool_sha256"]
    path = state_dir / "current_available.csv"
    if write:
        path.write_bytes(raw)
    else:
        assert path.read_bytes() == raw
    result = {"verified": True, "as_of_date": "2026-12-05", "owned": 1845, "distinct_owned": 1063,
              "available": 1324, "available_names": 783, "physical_reserved": 521, "incoming_proxies": 0}
    print(json.dumps(result, sort_keys=True))
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    verify(write=p.parse_args().write)
