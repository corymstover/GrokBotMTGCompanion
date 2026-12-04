#!/usr/bin/env python3
"""Audit the December 4 exact inventory and December 3 six-deck archive."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from audit_physical_collection_2026_11_23 import read_csv, available_csv

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "physical_collection"

def verify(write=False, state_dir=BASE):
    state = json.loads((state_dir / "current_status.json").read_text())
    manifest = json.loads((BASE / "2026-12-04" / "manifest.json").read_text())
    assert state["as_of_date"] == manifest["as_of_date"] == "2026-12-04"
    source = ROOT / state["source_master_inventory"]
    assert hashlib.sha256(source.read_bytes()).hexdigest() == state["source_master_inventory_sha256"] == manifest["source_inventory_sha256"]
    owned = read_csv(source)
    prior = read_csv(BASE / "2026-12-01" / "Every_Card_we_own_IRL.csv")
    event = json.loads((ROOT / state["reconciliation_event"]).read_text())
    assert dict(owned-prior) == event["added_or_increased_by_name"]
    assert dict(prior-owned) == event["removed_or_decreased_by_name"] == {}
    assert (sum(owned.values()), len(owned), sum((owned-prior).values()), len(set(owned)-set(prior))) == (1657, 962, 27, 18)
    dm_path = ROOT / state["source_deck_manifest"]
    dm = json.loads(dm_path.read_text())
    assert dm["source_archive_sha256"] == state["source_archive_sha256"]
    assert set(dm["source_deck_mapping"]) == set(state["built_decks"])
    approved = state["xander_current_deck_last_confirmed"] == "2026-12-04"
    if approved:
        upgrade = json.loads((ROOT / state["xander_current_deck_update_event"]).read_text())
        assert upgrade["source"] == state["xander_current_deck_source"]
        assert upgrade["source_sha256"] == state["xander_current_deck_source_sha256"]
        assert upgrade["source_git_blob_sha"] == state["xander_current_deck_git_blob_sha"]
        assert upgrade["other_decks_unchanged"]
    total = Counter()
    for name, src in dm["source_deck_mapping"].items():
        archived = dm_path.parent / src
        live = state_dir / "current_decks" / name
        assert hashlib.sha256(archived.read_bytes()).hexdigest() == dm["file_sha256"][src]
        expected = archived
        if approved and name == "Xander_EDH_IRL.csv":
            expected = ROOT / upgrade["source"]
            raw = expected.read_bytes()
            assert hashlib.sha256(raw).hexdigest() == upgrade["source_sha256"]
            assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == upgrade["source_git_blob_sha"]
        assert expected.read_bytes() == live.read_bytes()
        counts = read_csv(live)
        assert sum(counts.values()) == dm["deck_counts"][name]
        total.update(counts)
    xander = read_csv(state_dir / "current_decks" / "Xander_EDH_IRL.csv")
    if approved:
        previous = read_csv(ROOT / upgrade["prior_source"])
        assert dict(xander-previous) == upgrade["added"]
        assert dict(previous-xander) == upgrade["removed"]
        assert sum((xander-previous).values()) == sum((previous-xander).values()) == 9
        assert xander["Karlach, Fury of Avernus"] == xander["Mindcrank"] == xander["Maddening Cacophony"] == 1
        assert not xander["Winter, Tormented Loner"]
    else:
        previous = read_csv(BASE / "2026-12-01" / "Cory_s_IRL_Lord_Xander_EDH.csv")
        assert xander-previous == Counter({"Grixis Panorama": 1})
        assert previous-xander == Counter({"Dismal Backwater": 1})
    assert xander["Lord Xander, the Collector"] == xander["Lutri, the Spellchaser"] == 1
    assert sum(xander.values()) == 101 and state["xander_companion_counted_outside_main_deck"]
    assert len(state["built_decks"]) == 6 and sum(total.values()) == 521
    assert not total-owned and state["proxies_by_name"] == {} and state["proxy_cards_pending"] == 0
    assert state["reserved_cards"] == state["physical_deck_cards_reserved"] == 521
    pool = owned-total
    assert (sum(pool.values()), len(pool)) == (1136, 712)
    assert (state["owned_cards"], state["owned_distinct_names"], state["available_cards"], state["available_distinct_names"]) == (1657, 962, 1136, 712)
    expected = available_csv(pool, owned)
    if approved:
        assert hashlib.sha256(expected).hexdigest() == upgrade["available_pool_sha256"] == state["available_pool_sha256"]
    path = state_dir / "current_available.csv"
    if write:
        path.write_bytes(expected)
    else:
        assert path.read_bytes() == expected
    result = {"verified": True, "as_of_date": "2026-12-04", "owned": 1657, "distinct_owned": 962, "available": 1136, "available_names": 712, "physical_reserved": 521, "incoming_proxies": 0}
    print(json.dumps(result, sort_keys=True))
    return result

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    verify(write=p.parse_args().write)
