"""Verify a physical collection update against its uploads and prior allocations."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from zipfile import ZipFile

from audit_physical_collection_2026_11_23 import BASE, ROOT, available_csv, read_csv


def verify(write=False, state_dir=BASE):
    state = json.loads((state_dir / "current_status.json").read_text())
    event = json.loads((ROOT / state["reconciliation_event"]).read_text())
    master = ROOT / state["source_master_inventory"]
    manifest = json.loads((master.parent / "manifest.json").read_text())
    raw = ROOT / state["uploaded_master_inventory_path"]
    archive_path = ROOT / state["source_archive_path"]
    deck_manifest = ROOT / state["source_deck_manifest"]
    decks = json.loads(deck_manifest.read_text())
    previous_dir = (ROOT / event["prior_live_state"]).parent
    previous = json.loads((previous_dir / "current_status.json").read_text())

    assert state["as_of_date"] == manifest["as_of_date"] == event["date"]
    assert decks["as_of_date"] == state["source_deck_snapshot"] <= state["as_of_date"]
    if "deck_changes" not in event:
        assert event["deck_exports_byte_identical_to"] == previous["source_deck_snapshot"]
    assert event["prior_master_inventory"] == previous["source_master_inventory"]
    assert manifest["source_deck_manifest"] == event["source_deck_manifest"] == state["source_deck_manifest"]
    assert manifest["reconciliation_event"] == state["reconciliation_event"]
    assert event["source_master_inventory"] == str(master.relative_to(ROOT))
    assert event["uploaded_master_inventory"] == str(raw.relative_to(ROOT))
    assert event["source_archive"] == manifest["source_archive"] == str(archive_path.relative_to(ROOT))
    assert archive_path.name == decks["source_archive"] == state["source_archive"]
    for path, key, manifest_key in (
        (master, "source_master_inventory_sha256", "source_inventory_sha256"),
        (raw, "uploaded_master_inventory_sha256", "uploaded_inventory_sha256"),
        (archive_path, "source_archive_sha256", "source_archive_sha256"),
    ):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == state[key] == event[key] == manifest[manifest_key]
    assert decks["source_archive_sha256"] == state["source_archive_sha256"]

    rows = defaultdict(list)
    with raw.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        assert reader.fieldnames == ["Quantity", "Name"]
        for row in reader:
            name, quantity = row["Name"], row["Quantity"]
            assert name and name == name.strip() and quantity.isdecimal() and int(quantity) > 0
            rows[name].append(int(quantity))
    owned = Counter({name: sum(values) for name, values in rows.items()})
    duplicates = {name: values for name, values in rows.items() if len(values) > 1}
    assert duplicates == state["duplicate_source_rows_aggregated"] == event["duplicate_source_rows_aggregated"]
    assert master.read_bytes() == available_csv(owned, owned)
    prior = read_csv(ROOT / event["prior_master_inventory"])
    added = owned - prior
    assert dict(added) == event["added_or_increased_by_name"]
    assert dict(prior - owned) == event["removed_or_decreased_by_name"] == {}
    assert sorted(owned.keys() - prior.keys()) == event["new_card_names"]
    assert event["added_copies"] == sum(added.values())
    assert event["previously_owned_increases"] == {
        name: {"before": prior[name], "after": owned[name]} for name in added if prior[name]
    }

    allocated = Counter()
    prior_allocated = Counter()
    deck_changes = {}
    mapping = decks["source_deck_mapping"]
    assert set(mapping) == set(state["built_decks"]) == set(previous["built_decks"])
    assert set(mapping) == {p.name for p in (state_dir / "current_decks").glob("*.csv")}
    with ZipFile(archive_path) as archive:
        assert sorted(archive.namelist()) == sorted(mapping.values())
        for name, member in mapping.items():
            live = state_dir / "current_decks" / name
            contents = archive.read(member)
            prior_deck = previous_dir / "current_decks" / name
            assert contents == live.read_bytes()
            if "deck_changes" not in event:
                assert contents == prior_deck.read_bytes()
            assert contents == (deck_manifest.parent / member).read_bytes()
            assert hashlib.sha256(contents).hexdigest() == decks["file_sha256"][member]
            assert state["active_built_decklists"][name] == str((BASE / "current_decks" / name).relative_to(ROOT))
            counts = read_csv(live)
            assert sum(counts.values()) == decks["deck_counts"][name]
            allocated.update(counts)
            prior_counts = read_csv(prior_deck)
            prior_allocated.update(prior_counts)
            if counts != prior_counts:
                deck_changes[name] = {"added": dict(counts - prior_counts),
                                      "removed": dict(prior_counts - counts)}

    assert deck_changes == event.get("deck_changes", {})
    assert not (allocated - owned)
    assert state["proxies_by_name"] == {} and state["proxy_cards_pending"] == event["proxy_cards_pending"] == 0
    assert sum(allocated.values()) == state["reserved_cards"] == state["physical_deck_cards_reserved"]
    assert sum(allocated.values()) == event["physical_deck_cards_reserved"] == state["deck_slots_including_xander_companion"]
    available = owned - allocated
    prior_pool = read_csv(previous_dir / "current_available.csv")
    assert available + allocated == prior_pool + prior_allocated + added
    assert sum(owned.values()) == state["owned_cards"] == event["owned_cards"] == manifest["owned_cards"]
    assert len(owned) == state["owned_distinct_names"] == event["owned_distinct_names"] == manifest["owned_distinct_names"]
    assert sum(available.values()) == state["available_cards"] == event["available_cards"]
    assert len(available) == state["available_distinct_names"] == event["available_distinct_names"]
    expected = available_csv(available, owned)
    assert hashlib.sha256(expected).hexdigest() == state["available_pool_sha256"] == event["available_pool_sha256"]
    pool = state_dir / "current_available.csv"
    if write:
        pool.write_bytes(expected)
    else:
        assert pool.read_bytes() == expected
    result = dict(verified=True, as_of_date=state["as_of_date"], owned=sum(owned.values()),
                  distinct_owned=len(owned), physical_reserved=sum(allocated.values()),
                  available=sum(available.values()), available_names=len(available), incoming_proxies=0)
    print(json.dumps(result, sort_keys=True))
    return result
