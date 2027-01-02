"""Reconcile genuine holdings and built proxy decks against the owner's exports."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from zipfile import ZipFile

from audit_physical_collection_2026_11_23 import BASE, ROOT, available_csv, read_csv


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def changes(before, after):
    return {"added": dict(after - before), "removed": dict(before - after)}


def summary(counts):
    return {"copies": sum(counts.values()), "distinct_names": len(counts)}


def read_export(path):
    rows = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == ["Quantity", "Name"]
        for row in reader:
            name, quantity = row["Name"], row["Quantity"]
            assert set(row) == set(reader.fieldnames) and name and name.strip() == name
            assert quantity and quantity.isdecimal() and int(quantity) > 0
            rows[name].append(int(quantity))
    counts = Counter({name: sum(quantities) for name, quantities in rows.items()})
    return counts, {name: values for name, values in rows.items() if len(values) > 1}


def verify_roster(state, decks):
    """Check declared exceptions without filling slots or dropping a companion."""
    for key in ("owner_by_deck", "format_by_deck", "base_precon_by_deck",
                "house_rule_companion_by_deck", "open_slots_by_deck"):
        assert state[key] == decks[key], key
    names = set(decks["source_deck_mapping"])
    commanders = set(decks["commander_by_deck"])
    assert set(decks["owner_by_deck"]) == set(decks["main_deck_counts"]) == names
    assert set(decks["base_precon_by_deck"]) <= commanders <= names
    assert decks["format_by_deck"] == {
        name: "Commander" if name in commanders else "Pauper" for name in names
    }
    companions = decks["house_rule_companion_by_deck"]
    vacancies = decks["open_slots_by_deck"]
    assert (set(companions) | set(vacancies)) <= commanders
    assert all(isinstance(card, str) and card.strip() for card in companions.values())
    assert all(type(n) is int and 0 < n < 100 for n in vacancies.values())
    for name, main in decks["main_deck_counts"].items():
        assert main + vacancies.get(name, 0) == (100 if name in commanders else 60)
        assert main + int(name in companions) == decks["deck_counts"][name]


def verify(write=False, state_dir=BASE):
    state = json.loads((state_dir / "current_status.json").read_bytes())
    event = json.loads((ROOT / state["reconciliation_event"]).read_bytes())
    manifest = json.loads((ROOT / event["snapshot_manifest"]).read_bytes())
    deck_manifest = ROOT / state["source_deck_manifest"]
    decks = json.loads(deck_manifest.read_bytes())
    assert manifest["reconciliation_event"] == state["reconciliation_event"]
    assert str(deck_manifest.relative_to(ROOT)) == manifest["source_deck_manifest"] == event["source_deck_manifest"]
    assert event["date"] == manifest["as_of_date"] == decks["as_of_date"] == state["as_of_date"]

    # A deck-only refresh inherits corrected inventories from the previous state.
    # A gift made after an inventory export is instead applied at the end.
    deck_only = event["revision"] == "deck-refresh"
    gifts = json.loads((ROOT / state["gift_event"]).read_bytes()) if "gift_event" in state else None
    for state_key, manifest_key, state_hash, manifest_hash in [
        ("uploaded_master_inventory_path", "uploaded_master_inventory", "uploaded_master_inventory_sha256", "uploaded_inventory_sha256"),
        ("source_master_inventory", "source_master_inventory", "source_master_inventory_sha256", "source_inventory_sha256"),
        ("reported_inventory", "reported_inventory", "reported_inventory_sha256", "reported_inventory_sha256"),
        ("proxy_inventory", "proxy_inventory", "proxy_inventory_sha256", "proxy_inventory_sha256"),
        ("source_archive_path", "source_archive", "source_archive_sha256", "source_archive_sha256"),
    ]:
        record = manifest
        if gifts is not None and not deck_only and state_key in ("source_master_inventory", "reported_inventory"):
            assert digest(ROOT / manifest[manifest_key]) == manifest[manifest_hash]
            record = gifts
        assert state[state_key] == record[manifest_key]
        assert digest(ROOT / state[state_key]) == state[state_hash] == record[manifest_hash], state_key

    reported, duplicates = read_export(ROOT / state["uploaded_master_inventory_path"])
    assert duplicates == state["duplicate_source_rows_aggregated"] == event["duplicate_source_rows_aggregated"]
    old_dir = (ROOT / event["prior_live_state"]).parent
    old = json.loads((old_dir / "current_status.json").read_bytes())
    assert old["source_master_inventory"] == event["prior_master_inventory"]
    prior = read_csv(ROOT / old["source_master_inventory"])
    revision = event["revision"]
    assert revision == manifest["revision"]
    assert revision in {"proxy-decks-and-wick", "inventory-refresh", "inventory-and-deck-refresh", "deck-refresh"}
    if deck_only:
        for key in ("source_master_inventory", "reported_inventory", "proxy_inventory",
                    "uploaded_master_inventory_path", "proxy_decks", "genuine_decks"):
            assert state[key] == old[key], key
        assert state.get("gift_event") == old.get("gift_event") == manifest.get("gift_event") == event.get("gift_event")
        if gifts is not None:
            assert gifts["owner_confirmed"] is True and gifts["active_decks_unchanged"] is True
            assert gifts["date"] == state["last_physical_inventory_correction"]
            assert gifts["source_inventory_sha256"] == state["source_master_inventory_sha256"]
            assert gifts["reported_inventory_sha256"] == state["reported_inventory_sha256"]
            removed = Counter(gifts["given_away"])
            assert removed and all(type(q) is int and 0 < q <= reported[n] for n, q in removed.items())
            reported -= removed
    assert reported == read_csv(ROOT / manifest["reported_inventory"])
    first_proxies = revision == "proxy-decks-and-wick"
    inventory_only = revision == "inventory-refresh"
    previous_reported = prior if first_proxies else read_csv(ROOT / old["reported_inventory"])
    assert changes(previous_reported, reported) == event["reported_inventory_changes"]
    assert sorted(reported.keys() - previous_reported.keys()) == event["new_export_names"]

    proxies, reserved = Counter(), Counter()
    unchanged, modified = [], {}
    mapping = decks["source_deck_mapping"]
    active = state_dir / "current_decks"
    assert set(mapping) == set(state["built_decks"]) == {p.name for p in active.glob("*.csv")}
    assert state["active_built_decklists"] == {n: str((BASE / "current_decks" / n).relative_to(ROOT)) for n in mapping}
    if not first_proxies:
        assert set(old["built_decks"]) <= set(mapping)
        assert set(state["proxy_decks"]) == set(old["proxy_decks"])
        old_manifest = json.loads((ROOT / old["source_deck_manifest"]).read_bytes())
        old_mapping = old_manifest["source_deck_mapping"]
        assert event["renamed_archive_members"] == {
            member: mapping[name] for name, member in old_mapping.items() if member != mapping[name]
        }
        added = set(mapping) - set(old["built_decks"])
        if inventory_only:
            assert not added
        else:
            assert event["added_decks"] == {name: decks["deck_counts"][name] for name in added}
            assert event["owner_confirmation"] == state["owner_confirmation"]
    else:
        assert set(state["proxy_decks"]) == set(event["new_proxy_decks"]) == set(mapping) - set(old["built_decks"])
    if deck_only or revision == "inventory-and-deck-refresh" or "main_deck_counts" in decks:
        verify_roster(state, decks)
    assert set(state["genuine_decks"]) == set(mapping) - set(state["proxy_decks"])
    assert set(decks["allocation_by_deck"]) == set(decks["deck_counts"]) == set(mapping)
    assert set(decks["file_sha256"]) == set(mapping.values())
    assert decks["source_archive_sha256"] == state["source_archive_sha256"]
    archive = ROOT / state["source_archive_path"]
    assert archive.name == state["source_archive"] == decks["source_archive"]
    with ZipFile(archive) as z:
        assert sorted(z.namelist()) == sorted(mapping.values())
        for name, member in mapping.items():
            live = active / name
            assert z.read(member) == live.read_bytes() == (deck_manifest.parent / member).read_bytes()
            assert digest(live) == decks["file_sha256"][member]
            cards = read_csv(live)
            size = decks["deck_counts"][name]
            assert sum(cards.values()) == size
            if name in decks["commander_by_deck"]:
                commander = decks["commander_by_deck"][name]
                assert cards[commander] == 1
                if "main_deck_counts" not in decks:
                    assert size == 100
                companion = decks.get("house_rule_companion_by_deck", {}).get(name)
                if companion is not None:
                    assert companion != commander and cards[companion] == 1
            else:
                assert name == "MonoRed_Pauper_IRL.csv" and size == 60
            if name in state["proxy_decks"]:
                assert decks["allocation_by_deck"][name] == "proxy" and "Proxy" in member
                if first_proxies:
                    assert event["new_proxy_decks"][name] == size
                proxies.update(cards)
            else:
                assert decks["allocation_by_deck"][name] == "genuine" and "Proxy" not in member
                reserved.update(cards)
            if name in old["built_decks"]:
                previous = old_dir / "current_decks" / name
                if live.read_bytes() == previous.read_bytes():
                    unchanged.append(name)
                else:
                    modified[name] = changes(read_csv(previous), cards)
    assert sorted(unchanged) == event["byte_identical_decks"] and modified == event["deck_changes"]
    genuine = read_csv(ROOT / manifest["source_master_inventory"])
    assert genuine + proxies == reported
    assert changes(prior, genuine) == event["genuine_inventory_changes"]
    assert proxies == read_csv(ROOT / state["proxy_inventory"])
    assert not (reserved - genuine)
    available = genuine - reserved
    assert summary(reported) == event["exported_inventory"] == manifest["reported"]
    assert summary(genuine) == event["genuine_inventory"] == manifest["genuine"]
    assert summary(proxies) == event["proxy_inventory"] == manifest["proxy"]
    assert summary(available) == event["available_genuine"] and summary(reserved) == event["genuine_reserved"]
    assert sum(reserved.values()) == state["reserved_cards"] == state["physical_deck_cards_reserved"]
    assert sum(decks["deck_counts"].values()) == state["deck_slots"] == sum((reserved + proxies).values())
    assert state["proxy_cards_pending"] == state["available_proxy_cards"] == 0 and not state["proxies_by_name"]
    assert not state["xander_companion"] and not state["xander_companion_counted_outside_main_deck"]

    previous_pool = read_csv(old_dir / "current_available.csv")
    assert changes(previous_pool, available) == event["available_pool_changes"]
    if not first_proxies:
        assert proxies == read_csv(ROOT / old["proxy_inventory"])
        if inventory_only:
            assert set(unchanged) == set(mapping)
            assert changes(previous_pool, available) == changes(prior, genuine)
        else:
            # Replay the moves from the previous pool, independently of the new totals.
            reconstructed = previous_pool.copy()
            reconstructed.update(genuine - prior)
            reconstructed.subtract(prior - genuine)
            for delta in modified.values():
                reconstructed.update(delta["removed"])
                reconstructed.subtract(delta["added"])
            for name in added:
                reconstructed.subtract(read_csv(active / name))
            assert reconstructed == available
    else:
        assert genuine == prior
        release = event["disassembly"]
        assert {release["deck"]} == set(old["built_decks"]) - set(mapping)
        assert release["deck"] in state["disassembled_built_decks"]
        assert ROOT / release["previous_deck"] == old_dir / "current_decks" / release["deck"]
        released = read_csv(ROOT / release["previous_deck"])
        assert released == Counter(release["released_by_name"])
        assert released[release["companion"]] == 1 and sum(released.values()) == release["copies_released"] == release["main_including_commander"] + 1
        reconstructed = previous_pool + released
        for delta in modified.values():
            reconstructed.update(delta["removed"])
            reconstructed.subtract(delta["added"])
        assert reconstructed == available
    assert hashlib.sha256(available_csv(available, genuine)).hexdigest() == event["available_pool_sha256"]
    if gifts is not None and not deck_only:
        assert gifts["owner_confirmed"] is True and gifts["active_decks_unchanged"] is True
        assert gifts["date"] == state["last_physical_inventory_correction"]
        assert gifts["source_reconciliation"] == state["reconciliation_event"]
        removed = Counter(gifts["given_away"])
        assert removed and all(type(q) is int and 0 < q <= available[n] for n, q in removed.items())
        reported, genuine, available = reported - removed, genuine - removed, available - removed
        assert read_csv(ROOT / state["reported_inventory"]) == reported == genuine + proxies
        assert read_csv(ROOT / state["source_master_inventory"]) == genuine == available + reserved
        assert summary(reported) == gifts["reported"] and summary(genuine) == gifts["genuine"]
        assert summary(available) == gifts["available"]
        assert state["available_pool_sha256"] == gifts["available_pool_sha256"]

    for counts, cards, names in [
        (reported, "reported_cards", "reported_distinct_names"),
        (genuine, "owned_cards", "owned_distinct_names"),
        (proxies, "proxy_cards_in_built_decks", "proxy_distinct_names"),
        (available, "available_cards", "available_distinct_names"),
    ]:
        assert (sum(counts.values()), len(counts)) == (state[cards], state[names])
    pool = available_csv(available, genuine)
    assert hashlib.sha256(pool).hexdigest() == state["available_pool_sha256"]
    pool_path = state_dir / "current_available.csv"
    if write:
        pool_path.write_bytes(pool)
    else:
        assert pool_path.read_bytes() == pool
    print(json.dumps({key: state[key] for key in ("reported_cards", "owned_cards", "proxy_cards_in_built_decks",
                                                   "reserved_cards", "available_cards", "available_distinct_names")}))
