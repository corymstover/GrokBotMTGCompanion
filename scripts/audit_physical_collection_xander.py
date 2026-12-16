"""Reconcile an approved Xander export and its allocation against the prior live state."""
import hashlib
import json
from collections import Counter

from audit_physical_collection_2026_11_23 import ROOT, read_csv, available_csv


def git_blob_sha(data):
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def verify_locked_update(state_dir, write, verify_prior):
    state = json.loads((state_dir / "current_status.json").read_text())
    event = json.loads((ROOT / state["xander_current_deck_update_event"]).read_text())
    assert event["date"] == state["as_of_date"] == state["xander_current_deck_last_confirmed"]
    assert event["deck"] == "Xander_EDH_IRL.csv"
    assert event["owner_confirmed"] and event["other_decks_unchanged_within_this_revision"]
    frozen = (ROOT / event["prior_live_state"]).parent
    verify_prior(state_dir=frozen)
    prior = json.loads((frozen / "current_status.json").read_text())
    for key in ("source_master_inventory", "source_master_inventory_sha256", "owned_cards",
                "owned_distinct_names", "built_decks", "active_built_decklists",
                "source_deck_manifest", "reserved_cards", "available_cards",
                "xander_companion_status", "disassembled_built_decks"):
        assert state[key] == prior[key], key
    supplied = ROOT / event["source"]
    assert event["source"] == state["xander_current_deck_source"]
    raw = supplied.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == event["source_sha256"] == state["xander_current_deck_source_sha256"]
    assert git_blob_sha(raw) == event["source_git_blob_sha"] == state["xander_current_deck_git_blob_sha"]
    old = ROOT / event["prior_source"]
    assert old == frozen / "current_decks" / event["deck"]
    assert git_blob_sha(old.read_bytes()) == event["prior_git_blob_sha"]
    deck = read_csv(supplied)
    previous_deck = read_csv(old)
    assert dict(deck - previous_deck) == event["added"]
    assert dict(previous_deck - deck) == event["removed"]
    assert deck["Lord Xander, the Collector"] == deck["Lutri, the Spellchaser"] == 1
    assert sum(deck.values()) == 101 and state["xander_companion_counted_outside_main_deck"]
    assert event["main_deck_size"] == state["xander_main_deck_cards_including_commander"] == 100
    assert event["companion"] == state["xander_companion"] == "Lutri, the Spellchaser"
    total = Counter()
    assert set(p.name for p in (state_dir / "current_decks").glob("*.csv")) == set(state["built_decks"])
    for name in state["built_decks"]:
        live = state_dir / "current_decks" / name
        expected = supplied if name == event["deck"] else frozen / "current_decks" / name
        assert live.read_bytes() == expected.read_bytes(), name
        total.update(read_csv(live))
    owned = read_csv(ROOT / state["source_master_inventory"])
    assert hashlib.sha256((ROOT / state["source_master_inventory"]).read_bytes()).hexdigest() == state["source_master_inventory_sha256"]
    assert sum(total.values()) == state["reserved_cards"] == state["physical_deck_cards_reserved"] == state["deck_slots_including_xander_companion"]
    assert not (total - owned) and state["proxy_cards_pending"] == 0 and state["proxies_by_name"] == {}
    pool = owned - total
    assert pool == read_csv(frozen / "current_available.csv") + Counter(event["removed"]) - Counter(event["added"])
    assert (sum(pool.values()), len(pool)) == (state["available_cards"], state["available_distinct_names"])
    data = available_csv(pool, owned)
    assert hashlib.sha256(data).hexdigest() == state["available_pool_sha256"] == event["available_pool_sha256"]
    path = state_dir / "current_available.csv"
    if write:
        path.write_bytes(data)
    else:
        assert path.read_bytes() == data
    result = {"verified": True, "as_of_date": state["as_of_date"],
              "owned": sum(owned.values()), "distinct_owned": len(owned),
              "available": sum(pool.values()), "available_names": len(pool),
              "physical_reserved": sum(total.values()), "incoming_proxies": 0}
    print(json.dumps(result, sort_keys=True))
    return result
