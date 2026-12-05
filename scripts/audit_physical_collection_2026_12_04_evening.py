#!/usr/bin/env python3
"""Audit the exact December 4 evening archive and later owner approvals."""
import hashlib
import json
from collections import Counter
from audit_physical_collection_2026_11_23 import ROOT, BASE, read_csv, available_csv

def verify(write=False, state_dir=BASE):
    state = json.loads((state_dir / "current_status.json").read_text())
    assert state["collection_revision"] == "2026-12-04-evening"
    event = json.loads((ROOT / state["reconciliation_event"]).read_text())
    source = ROOT / state["source_master_inventory"]
    assert hashlib.sha256(source.read_bytes()).hexdigest() == state["source_master_inventory_sha256"] == event["source_master_inventory_sha256"]
    owned = read_csv(source)
    prior = read_csv(ROOT / event["prior_master_inventory"])
    assert dict(owned-prior) == event["added_or_increased_by_name"]
    assert dict(prior-owned) == event["removed_or_decreased_by_name"] == {}
    assert (sum(owned.values()), len(owned), sum((owned-prior).values()), len(set(owned)-set(prior))) == (1833, 1052, 176, 90)
    dm_path = ROOT / state["source_deck_manifest"]
    dm = json.loads(dm_path.read_text())
    assert dm["source_archive_sha256"] == state["source_archive_sha256"]
    assert set(dm["source_deck_mapping"]) == set(state["built_decks"]) == set(state["active_built_decklists"])
    assert set(p.name for p in (state_dir / "current_decks").glob("*.csv")) == set(state["built_decks"])
    assert "Locutus_Orzhov_Borg_EDH_IRL.csv" in state["disassembled_built_decks"]
    total = Counter()
    for name, filename in dm["source_deck_mapping"].items():
        archive = dm_path.parent / filename
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == dm["file_sha256"][filename]
        live = state_dir / "current_decks" / name
        expected = archive
        if name in event["overrides"]:
            override = json.loads((ROOT / event["overrides"][name]).read_text())
            assert override["owner_confirmed"] and ROOT / override["prior_source"] == archive
            expected = ROOT / override["source"]
            raw = expected.read_bytes()
            assert hashlib.sha256(raw).hexdigest() == override["source_sha256"]
            assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == override["source_git_blob_sha"]
            assert dict(read_csv(expected)-read_csv(archive)) == override["added"]
            assert dict(read_csv(archive)-read_csv(expected)) == override["removed"]
        assert live.read_bytes() == expected.read_bytes()
        c = read_csv(live)
        assert sum(c.values()) == dm["deck_counts"][name]
        total.update(c)
    x = read_csv(state_dir / "current_decks" / "Xander_EDH_IRL.csv")
    d = read_csv(state_dir / "current_decks" / "Dihada_EDH_IRL.csv")
    y = read_csv(state_dir / "current_decks" / "Yshtola_EDH_IRL.csv")
    assert x["Lord Xander, the Collector"] == x["Lutri, the Spellchaser"] == x["Consuming Aberration"] == x["Circle of Power"] == 1
    assert d["Dihada, Binder of Wills"] == d["Mirkwood Bats"] == d["Flawless Maneuver"] == d["Orzhov Signet"] == 1
    assert y["Y'shtola, Night's Blessed"] == 1
    assert sum(x.values()) == 101 and sum(d.values()) == sum(y.values()) == 100
    assert state["xander_companion_counted_outside_main_deck"]
    assert len(state["built_decks"]) == 6 and sum(total.values()) == 521 and not total-owned
    assert state["reserved_cards"] == state["physical_deck_cards_reserved"] == state["deck_slots_including_xander_companion"] == 521
    assert state["proxy_cards_pending"] == 0 and state["proxies_by_name"] == {}
    pool = owned-total
    assert (sum(pool.values()), len(pool)) == (1312, 772)
    assert (state["owned_cards"], state["owned_distinct_names"], state["available_cards"], state["available_distinct_names"]) == (1833, 1052, 1312, 772)
    raw = available_csv(pool, owned)
    assert hashlib.sha256(raw).hexdigest() == state["available_pool_sha256"] == event["available_pool_sha256"]
    path = state_dir / "current_available.csv"
    if write:
        path.write_bytes(raw)
    else:
        assert path.read_bytes() == raw
    result = {"verified": True, "as_of_date": "2026-12-04", "owned": 1833, "distinct_owned": 1052, "available": 1312, "available_names": 772, "physical_reserved": 521, "incoming_proxies": 0}
    print(json.dumps(result, sort_keys=True))
    return result
