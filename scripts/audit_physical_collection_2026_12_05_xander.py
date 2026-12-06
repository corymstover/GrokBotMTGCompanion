#!/usr/bin/env python3
"""Audit the exact owner-confirmed December 5 Xander one-for-one swap."""
import argparse
import hashlib
import json
from collections import Counter
from audit_physical_collection_2026_11_23 import ROOT, BASE, read_csv, available_csv
from audit_physical_collection_2026_12_05 import verify as verify_mail

def verify(write=False, state_dir=None):
    if state_dir is None:
        frozen = BASE / "2026-12-06" / "live_state_before_update"
        state_dir = frozen if frozen.exists() else BASE
    state = json.loads((state_dir / "current_status.json").read_text())
    assert state["collection_revision"] == "2026-12-05-xander-approved"
    event = json.loads((ROOT / state["xander_current_deck_update_event"]).read_text())
    assert event["owner_confirmed"] and event["other_decks_unchanged_within_this_revision"]
    frozen = (ROOT / event["prior_live_state"]).parent
    verify_mail(state_dir=frozen)
    prior = json.loads((frozen / "current_status.json").read_text())
    for key in ("source_master_inventory", "source_master_inventory_sha256", "owned_cards",
                "owned_distinct_names", "built_decks", "active_built_decklists",
                "source_deck_manifest", "reserved_cards", "available_cards",
                "xander_companion_status", "disassembled_built_decks"):
        assert state[key] == prior[key], key
    supplied = ROOT / event["source"]
    sha = lambda raw: hashlib.sha256(raw).hexdigest()
    blob = lambda raw: hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    assert event["source"] == state["xander_current_deck_source"]
    raw = supplied.read_bytes()
    assert sha(raw) == event["source_sha256"] == state["xander_current_deck_source_sha256"]
    assert blob(raw) == event["source_git_blob_sha"] == state["xander_current_deck_git_blob_sha"]
    old = ROOT / event["prior_source"]
    assert old == frozen / "current_decks" / event["deck"]
    assert blob(old.read_bytes()) == event["prior_git_blob_sha"]
    x = read_csv(supplied)
    assert dict(x-read_csv(old)) == event["added"] == {"Maestros Charm": 1}
    assert dict(read_csv(old)-x) == event["removed"] == {"Izzet Charm": 1}
    assert x["Lord Xander, the Collector"] == x["Lutri, the Spellchaser"] == 1
    assert sum(x.values()) == 101 and state["xander_companion_counted_outside_main_deck"]
    assert event["main_deck_size"] == 100
    total = Counter()
    assert set(p.name for p in (state_dir / "current_decks").glob("*.csv")) == set(state["built_decks"])
    for name in state["built_decks"]:
        live = state_dir / "current_decks" / name
        expected = supplied if name == event["deck"] else frozen / "current_decks" / name
        assert live.read_bytes() == expected.read_bytes(), name
        total.update(read_csv(live))
    owned = read_csv(ROOT / state["source_master_inventory"])
    assert sha((ROOT / state["source_master_inventory"]).read_bytes()) == state["source_master_inventory_sha256"]
    assert sum(total.values()) == state["reserved_cards"] == state["physical_deck_cards_reserved"] == state["deck_slots_including_xander_companion"] == 521
    assert not total-owned and state["proxy_cards_pending"] == 0 and state["proxies_by_name"] == {}
    pool = owned-total
    assert pool == read_csv(frozen / "current_available.csv") + Counter(event["removed"]) - Counter(event["added"])
    assert (sum(pool.values()), len(pool), pool["Izzet Charm"], pool["Maestros Charm"]) == (1324, 782, 2, 0)
    assert (sum(pool.values()), len(pool)) == (state["available_cards"], state["available_distinct_names"])
    data = available_csv(pool, owned)
    assert sha(data) == state["available_pool_sha256"] == event["available_pool_sha256"]
    path = state_dir / "current_available.csv"
    if write:
        path.write_bytes(data)
    else:
        assert path.read_bytes() == data
    result = {"verified": True, "as_of_date": "2026-12-05", "owned": 1845, "distinct_owned": 1063,
              "available": 1324, "available_names": 782, "physical_reserved": 521, "incoming_proxies": 0}
    print(json.dumps(result, sort_keys=True))
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    verify(write=p.parse_args().write)
