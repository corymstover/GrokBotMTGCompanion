"""Regression tests for historic source integrity and current deck allocation."""
from __future__ import annotations

import importlib.util
import io
import json
import sys
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "physical_audit", ROOT / "scripts" / "audit_physical_collection.py")
assert SPEC and SPEC.loader
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)
from audit_physical_collection_2026_11_25 import FROZEN, BASE, MAPPING, ACTIVE_MAPPING, RETIRED, SNAP, OLD, read_csv, verify


class PhysicalCollectionSnapshotTests(unittest.TestCase):
    def test_immutable_november_8_archive_unchanged(self):
        master = audit.parse_counts(audit.MASTER.read_bytes(), "historical inventory")
        self.assertEqual((sum(master.values()), len(master)), (1332, 751))
        with ZipFile(audit.ARCHIVE) as archive:
            cards = {n: audit.parse_counts(archive.read(n), n) for n in audit.DECKS}
        self.assertEqual(sum(cards["Xander_EDH_IRL.csv"].values()), 101)
        self.assertEqual(sum(cards["Dihada_EDH_IRL.csv"].values()), 100)
        self.assertEqual(sum(cards["Stefanie_Jund_Prerelease.csv"].values()), 43)
        self.assertEqual(cards["Xander_EDH_IRL.csv"]["Lutri, the Spellchaser"], 1)

    def test_current_audit_entry_point(self):
        with redirect_stdout(io.StringIO()):
            audit.main(write=False)

    def test_owner_source_november_25_and_five_active_decks(self):
        with redirect_stdout(io.StringIO()):
            result = verify(write=False)
        self.assertEqual(result["owned"], 1470)
        self.assertEqual(result["distinct_owned"], 844)
        self.assertEqual(result["deck_slots"], 461)
        self.assertEqual(result["physical_reserved"], 448)
        self.assertEqual(result["available"], 1022)
        self.assertEqual(result["available_names"], 610)
        self.assertEqual(result["incoming_proxies"], 13)
        self.assertEqual(len(MAPPING), 5)
        self.assertEqual(len(ACTIVE_MAPPING), 5)

    def test_house_rule_lutri_is_separate_from_main_deck(self):
        xander = read_csv(FROZEN / "current_decks" / "Xander_EDH_IRL.csv")
        self.assertEqual(xander["Lord Xander, the Collector"], 1)
        self.assertEqual(xander["Lutri, the Spellchaser"], 1)
        self.assertEqual(sum(xander.values()) - xander["Lutri, the Spellchaser"], 100)
        state = json.loads((FROZEN / "current_status.json").read_text())
        self.assertTrue(state["xander_companion_counted_outside_main_deck"])
        self.assertIn("banned", state["xander_companion_status"])

    def test_xander_exact_owner_confirmed_upgrade(self):
        historical = read_csv(SNAP / "Cory_s_Lord_Xander_IRL_EDH.csv")
        active = read_csv(FROZEN / "current_decks" / "Xander_EDH_IRL.csv")
        event = json.loads((BASE / "updates" / "2026-11-25_lord_xander_upgrade.json").read_text())
        self.assertEqual(historical - active, Counter(dict.fromkeys(event["removed"], 1)))
        self.assertEqual(active - historical, Counter(dict.fromkeys(event["added"], 1)))
        self.assertEqual(len(event["added"]), 18)
        self.assertEqual(len(event["removed"]), 18)
        self.assertEqual(sum(active.values()), 101)
        self.assertEqual(active["Lord Xander, the Collector"], 1)
        self.assertEqual(active["Lutri, the Spellchaser"], 1)
        self.assertEqual(active["Fraying Sanity"], 1)
        self.assertEqual(active["Nicol Bolas, God-Pharaoh"], 1)
        self.assertEqual(active["Sauron, the Dark Lord"], 1)
        self.assertEqual(event["lands"], 37)

    def test_recorded_sale_leaves_original_uploaded_inventory_unchanged(self):
        uploaded = read_csv(SNAP / "Every_Card_we_own_IRL_corrected.csv")
        status = json.loads((FROZEN / "current_status.json").read_text())
        live = read_csv(ROOT / status["source_master_inventory"])
        self.assertEqual((sum(uploaded.values()), len(uploaded)), (1471, 845))
        self.assertEqual((sum(live.values()), len(live)), (1470, 844))
        self.assertEqual(uploaded - live, Counter({"The Balrog, Durin's Bane": 1}))
        self.assertEqual(live - uploaded, Counter())
        self.assertEqual(live["Ingris Stingerquill"], 1)

    def test_dihada_exact_owner_confirmed_five_swaps(self):
        original = read_csv(SNAP / "Stefanie_Dihada_EDH_IRL.csv")
        active = read_csv(FROZEN / "current_decks" / "Dihada_EDH_IRL.csv")
        event = json.loads((BASE / "updates" / "2026-11-25_dihada_upgrade.json").read_text())
        self.assertEqual(original - active, Counter(dict.fromkeys(event["removed"], 1)))
        self.assertEqual(active - original, Counter(dict.fromkeys(event["added"], 1)))
        self.assertEqual(sum(active.values()), 100)
        self.assertEqual(active["Dihada, Binder of Wills"], 1)
        for keep in ["Piru, the Volatile", "Heroes' Podium", "Zeriam, Golden Wind", "Ingris Stingerquill"]:
            self.assertEqual(active[keep], 1)
        for addition in event["added"]:
            self.assertEqual(active[addition], 1)
        self.assertEqual(len(event["added"]), len(event["removed"]))
        self.assertEqual(event["lands"], 36)
        self.assertTrue((ROOT / event["approved_full_user_list"]).read_text().startswith("1x Adriana, Captain of the Guard (dmc)"))

    def test_monored_shortfalls_are_proxies_not_owned(self):
        state = json.loads((FROZEN / "current_status.json").read_text())
        inventory = read_csv(ROOT / state["source_master_inventory"])
        red = read_csv(SNAP / "Mono_Red_Madness.csv")
        self.assertEqual(sum(red.values()), 60)
        proxies = Counter({"Fireblast": 2, "Grab the Prize": 4,
                           "Kessig Flamebreather": 1, "Lava Dart": 2,
                           "Voldaren Epicure": 4})
        all_decks = Counter()
        for source, _, _ in ACTIVE_MAPPING.values():
            live_name = next(name for name, rec in ACTIVE_MAPPING.items() if rec[0] == source)
            all_decks.update(read_csv(FROZEN / "current_decks" / live_name))
        self.assertEqual(all_decks - inventory, proxies)
        self.assertEqual(inventory["Fireblast"], 1)
        self.assertEqual(inventory["Kessig Flamebreather"], 3)
        self.assertEqual(inventory["Lava Dart"], 2)
        self.assertEqual(inventory["Grab the Prize"], 0)
        self.assertEqual(inventory["Voldaren Epicure"], 0)

    def test_current_pool_excludes_only_actual_owned_deck_copies(self):
        state = json.loads((FROZEN / "current_status.json").read_text())
        inventory = read_csv(ROOT / state["source_master_inventory"])
        all_decks = Counter()
        for source, _, _ in ACTIVE_MAPPING.values():
            live_name = next(name for name, rec in ACTIVE_MAPPING.items() if rec[0] == source)
            all_decks.update(read_csv(FROZEN / "current_decks" / live_name))
        pool = read_csv(FROZEN / "current_available.csv")
        self.assertEqual(pool, inventory - all_decks)
        self.assertEqual(sum(pool.values()), 1022)
        self.assertEqual(len(pool), 610)

    def test_monoblack_devotion_released_but_archived(self):
        archived = read_csv(OLD / "Mono_Black_Devotion_Control.csv")
        self.assertEqual(sum(archived.values()), 60)
        self.assertEqual(len(archived), 15)
        self.assertFalse((FROZEN / "current_decks" / RETIRED).exists())
        pool = read_csv(FROZEN / "current_available.csv")
        state = json.loads((FROZEN / "current_status.json").read_text())
        owned = read_csv(ROOT / state["source_master_inventory"])
        active = Counter()
        for filename in ACTIVE_MAPPING:
            active.update(read_csv(FROZEN / "current_decks" / filename))
        # Retired deck copies are in circulation: they may subsequently be
        # assigned to other live decks (e.g., Eject the Warp Core in Xander).
        for name in archived:
            self.assertEqual(pool[name], max(0, owned[name] - active[name]), name)
        self.assertEqual(read_csv(FROZEN / "current_decks" / "Xander_EDH_IRL.csv")["Eject the Warp Core"], 1)
        state = json.loads((FROZEN / "current_status.json").read_text())
        self.assertNotIn(RETIRED, state["built_decks"])
        self.assertEqual(state["disassembled_built_decks"], [RETIRED])



    def test_dihada_swap_and_new_grixis_cards(self):
        before = read_csv(OLD / "Stefanie_Dihada_EDH_IRL.csv")
        after = read_csv(SNAP / "Stefanie_Dihada_EDH_IRL.csv")
        self.assertEqual(before - after, Counter({"The Balrog, Durin's Bane": 1}))
        self.assertEqual(after - before, Counter({"Ingris Stingerquill": 1}))
        pool = read_csv(FROZEN / "current_available.csv")
        for name in ["Gandalf, Goblins' Bane // Flameshape"]:
            self.assertGreaterEqual(pool[name], 1, name)
        for name in ["Fraying Sanity", "Hedron Crab", "Ruin Crab", "Zellix, Sanity Flayer", "Nicol Bolas, God-Pharaoh"]:
            self.assertEqual(pool[name], 0, name)
        self.assertEqual(pool["Ingris Stingerquill"], 0)
        self.assertEqual(pool["The Balrog, Durin's Bane"], 0)
        self.assertEqual(read_csv(ROOT / json.loads((FROZEN / "current_status.json").read_text())["source_master_inventory"])["The Balrog, Durin's Bane"], 0)
        self.assertEqual(pool["Cavern-Hoard Dragon"], 0)


class CurrentCollectionTests(unittest.TestCase):
    def test_november_29_live_reconciliation(self):
        from audit_physical_collection_2026_11_29 import verify
        with redirect_stdout(io.StringIO()):
            result = verify()
        self.assertEqual((result["owned"], result["available"], result["incoming_proxies"]), (1584, 1136, 13))


class November30CollectionTests(unittest.TestCase):
    def test_current_november_30_reconciliation(self):
        from audit_physical_collection_2026_11_30 import verify
        with redirect_stdout(io.StringIO()):
            result = verify()
        self.assertEqual((result["owned"], result["available"], result["available_names"], result["incoming_proxies"]), (1617, 1165, 696, 9))


class December1CollectionTests(unittest.TestCase):
    def test_current_december_1_reconciliation(self):
        from audit_physical_collection_2026_12_01 import verify
        with redirect_stdout(io.StringIO()):
            result = verify()
        self.assertEqual((result["owned"], result["available"], result["available_names"], result["incoming_proxies"]), (1630, 1118, 695, 9))


class December4CollectionTests(unittest.TestCase):
    def test_december_4_pre_upgrade_state_preserved(self):
        from audit_physical_collection_2026_12_04 import verify, BASE
        with redirect_stdout(io.StringIO()):
            result = verify(state_dir=BASE / "2026-12-04" / "live_state_before_xander_upgrade")
        self.assertEqual((result["owned"], result["available"], result["incoming_proxies"]), (1657, 1136, 0))

    def test_owner_approved_xander_exact_source(self):
        frozen = BASE / "2026-12-04" / "live_state_before_evening_update"
        state = json.loads((frozen / "current_status.json").read_text())
        event = json.loads((ROOT / state["xander_current_deck_update_event"]).read_text())
        self.assertEqual(event["source_git_blob_sha"], "62242d46d71b9fbd811e99f33f784e4c5dfdf269")
        self.assertEqual((ROOT / event["source"]).read_bytes(), (frozen / "current_decks" / "Xander_EDH_IRL.csv").read_bytes())
        self.assertEqual(len(event["added"]), 9)
        self.assertEqual(len(event["removed"]), 9)
        self.assertIn("Karlach, Fury of Avernus", event["added"])

    def test_december_4_evening_reconciliation_preserved(self):
        from audit_physical_collection_2026_12_04 import verify
        with redirect_stdout(io.StringIO()):
            result = verify()
        self.assertEqual((result["owned"], result["available"], result["available_names"], result["incoming_proxies"]), (1833, 1312, 772, 0))

    def test_pre_evening_state_preserved(self):
        from audit_physical_collection_2026_12_04 import verify, BASE
        with redirect_stdout(io.StringIO()):
            result = verify(state_dir=BASE / "2026-12-04" / "live_state_before_evening_update")
        self.assertEqual((result["owned"], result["available"], result["available_names"]), (1657, 1236, 758))

    def test_pre_borg_disassembly_state_preserved(self):
        from audit_physical_collection_2026_12_04 import verify, BASE
        with redirect_stdout(io.StringIO()):
            result = verify(state_dir=BASE / "2026-12-04" / "live_state_before_borg_disassembly")
        self.assertEqual((result["owned"], result["available"], result["available_names"]), (1657, 1136, 712))


class December5CollectionTests(unittest.TestCase):
    def test_december_5_mail_reconciliation_preserved(self):
        from audit_physical_collection_2026_12_05 import verify
        with redirect_stdout(io.StringIO()):
            result = verify()
        self.assertEqual((result["owned"], result["distinct_owned"], result["available"],
                          result["available_names"], result["physical_reserved"], result["incoming_proxies"]),
                         (1845, 1063, 1324, 783, 521, 0))


class December5XanderTests(unittest.TestCase):
    def test_owner_confirmed_xander_swap(self):
        from audit_physical_collection_2026_12_05_xander import verify
        with redirect_stdout(io.StringIO()):
            result = verify()
        self.assertEqual((result["owned"], result["distinct_owned"], result["available"],
                          result["available_names"], result["physical_reserved"], result["incoming_proxies"]),
                         (1845, 1063, 1324, 782, 521, 0))


class December6CollectionTests(unittest.TestCase):
    def test_full_collection_and_deck_refresh(self):
        from audit_physical_collection_2026_12_06 import verify
        with redirect_stdout(io.StringIO()):
            result = verify()
        self.assertEqual((result["owned"], result["distinct_owned"], result["available"],
                          result["available_names"], result["physical_reserved"], result["incoming_proxies"]),
                         (2115, 1131, 1554, 827, 561, 0))


class December16XanderTests(unittest.TestCase):
    def test_approved_export_and_only_five_swaps(self):
        event = json.loads((BASE / "updates/2026-12-16_xander_owner_approved_upgrade.json").read_text())
        source = ROOT / event["source"]
        self.assertEqual(audit.sha256(source.read_bytes()),
                         "9ccaa53c12538a6b1d9a0ac00547e7e87770e2432c75c2260fba8dd751d84874")
        before = read_csv(ROOT / event["prior_source"])
        after = read_csv(source)
        self.assertEqual(after - before, Counter(["Reanimate", "Seething Landscape", "Traumatize",
                                                "Breaking // Entering", "Theorix Charm"]))
        self.assertEqual(before - after, Counter(["Marchesa, Dealer of Death", "Grixis Panorama",
                                                  "Eldritch Pact", "Glimpse the Unthinkable", "Eject the Warp Core"]))


class December16ProxyCollectionTests(unittest.TestCase):
    def test_owner_uploads_and_proxy_allocation(self):
        snapshot = BASE / "2026-12-16"
        self.assertEqual(audit.sha256((snapshot / "Every_Card_we_own_IRL_uploaded.csv").read_bytes()),
                         "6c2860f0b546824bd98d5888d3eeb926b43130172f8059defb536c8fcb40ddc8")
        self.assertEqual(audit.sha256((snapshot / "Real_Life_Collection-12-16-2026.zip").read_bytes()),
                         "af278104b468d1b2dc88fc12f72b8c77c7372abce0aa945c02fe74a9596b6fad")
        genuine = read_csv(snapshot / "Genuine_inventory.csv")
        proxy = read_csv(snapshot / "Proxy_inventory.csv")
        self.assertEqual((sum(genuine.values()), len(genuine)), (2163, 1167))
        self.assertEqual((sum(proxy.values()), len(proxy)), (200, 172))
        self.assertEqual((genuine["Bruvac the Grandiloquent"], proxy["Bruvac the Grandiloquent"]), (1, 1))
        self.assertEqual((genuine["Underground Sea"], proxy["Underground Sea"]), (0, 2))

    def test_previous_same_day_xander_lock_remains_reproducible(self):
        from audit_physical_collection_mail import verify as verify_inventory
        from audit_physical_collection_xander import verify_locked_update

        frozen = BASE / "2026-12-16" / "live_state_before_proxy_update"
        with redirect_stdout(io.StringIO()):
            result = verify_locked_update(frozen, False, verify_inventory)
        self.assertEqual((result["physical_reserved"], result["available"], result["available_names"]), (561, 1602, 865))


class December20CollectionTests(unittest.TestCase):
    def test_archived_uploads_and_first_genuine_copies(self):
        snapshot = BASE / "2026-12-20"
        self.assertEqual(audit.sha256((snapshot / "Every_Card_we_own_IRL_uploaded.csv").read_bytes()),
                         "d45db4be8db40ad148c2751953110ae112374f5699927ee444dfe6ecae80f943")
        self.assertEqual(audit.sha256((snapshot / "Real_Life_Collection-12-20-2026.zip").read_bytes()),
                         "03a769ff12c572130019f42356aad2f6a21324e7cd5bb37b4d50ae6fe9cab17f")
        prior = read_csv(BASE / "2026-12-16" / "Genuine_inventory.csv")
        genuine = read_csv(snapshot / "Genuine_inventory.csv")
        proxies = read_csv(snapshot / "Proxy_inventory.csv")
        self.assertEqual((sum(genuine.values()), len(genuine)), (2188, 1186))
        for name in ["Cruel Calculations", "Malakir Rebirth // Malakir Mire", "Strionic Resonator"]:
            self.assertEqual((prior[name], genuine[name], proxies[name]), (0, 1, 1))

    def test_previous_proxy_deck_transition_remains_reproducible(self):
        from audit_physical_collection_proxy_decks import verify
        with redirect_stdout(io.StringIO()):
            verify(state_dir=BASE / "2026-12-20" / "live_state_before_update")


class January1CollectionTests(unittest.TestCase):
    snapshot = BASE / "2027-01-01"

    def test_gifts_remove_only_unassigned_genuine_copies(self):
        event = json.loads((BASE / "updates/2027-01-01_gifts.json").read_bytes())
        removed = Counter(["Sword of the Animist", "Kirk, Commanding Officer"])
        self.assertEqual(event["given_away"], dict(removed))
        genuine = read_csv(ROOT / event["source_master_inventory"])
        combined = read_csv(ROOT / event["reported_inventory"])
        self.assertEqual(genuine + removed, read_csv(self.snapshot / "Genuine_inventory.csv"))
        self.assertEqual(combined + removed, read_csv(self.snapshot / "Every_Card_we_own_IRL.csv"))
        self.assertEqual(combined, genuine + read_csv(self.snapshot / "Proxy_inventory.csv"))
        self.assertFalse(combined & removed)
        decks = self.snapshot / "decks"
        manifest = json.loads((decks / "manifest.json").read_bytes())
        assigned = sum((read_csv(decks / member) for member in manifest["source_deck_mapping"].values()), Counter())
        self.assertFalse(assigned & removed)
        self.assertEqual((sum(combined.values()), len(combined)), (2437, 1354))
        self.assertEqual((sum(genuine.values()), len(genuine)), (2237, 1224))
        available = combined - assigned
        self.assertEqual((sum(available.values()), len(available)), (1678, 920))
        from audit_physical_collection_2026_11_23 import available_csv
        self.assertEqual(audit.sha256(available_csv(available, genuine)), event["available_pool_sha256"])

    def test_december_20_state_remains_reproducible(self):
        from audit_physical_collection_proxy_decks import verify
        with redirect_stdout(io.StringIO()):
            verify(state_dir=self.snapshot / "live_state_before_update")

    def test_inventory_and_proxy_overlap(self):
        self.assertEqual(audit.sha256((self.snapshot / "Every_Card_we_own_IRL_uploaded.csv").read_bytes()),
                         "420ab6b83cf5af1614de6d580e1644cc66c46d492846c63a3f87dfc61b4c9375")
        self.assertEqual(audit.sha256((self.snapshot / "Real_Life_Collection-1-1-2027.zip").read_bytes()),
                         "6dfcd117c180cbecd7c52647981a9e874a2a07cab7a10d4dca3930dddebd6d71")
        prior = read_csv(BASE / "2026-12-20/Genuine_inventory.csv")
        genuine = read_csv(self.snapshot / "Genuine_inventory.csv")
        proxy = read_csv(self.snapshot / "Proxy_inventory.csv")
        self.assertEqual(genuine + proxy, read_csv(self.snapshot / "Every_Card_we_own_IRL.csv"))
        self.assertEqual((sum(genuine.values()), len(genuine)), (2239, 1226))
        self.assertEqual((sum((genuine - prior).values()), prior - genuine), (51, Counter()))
        self.assertEqual(proxy, read_csv(BASE / "2026-12-20/Proxy_inventory.csv"))
        self.assertEqual((genuine["Ganax, Astral Hunter"], proxy["Ganax, Astral Hunter"]), (1, 1))

    def test_unexplained_deck_sizes_are_rejected(self):
        from audit_physical_collection_proxy_decks import verify_roster

        for key in ("house_rule_companion_by_deck", "open_slots_by_deck"):
            with self.subTest(key=key):
                manifest = json.loads((self.snapshot / "decks/manifest.json").read_bytes())
                manifest[key] = {}
                with self.assertRaises(AssertionError):
                    verify_roster(manifest.copy(), manifest)

    def test_owner_roster_and_allocation(self):
        from audit_physical_collection_2026_11_23 import available_csv

        decks = self.snapshot / "decks"
        manifest = json.loads((decks / "manifest.json").read_bytes())
        mapping = manifest["source_deck_mapping"]
        kess, wick = "Kess_EDH_IRL.csv", "Wick_EDH_IRL.csv"
        self.assertEqual(manifest["owner_by_deck"], {
            "Dihada_EDH_IRL.csv": "Stefanie", "Yshtola_EDH_IRL.csv": "Stefanie",
            "Korvold_Jund_EDH_IRL.csv": "Stefanie", "Ur_Dragon_Proxy_EDH_IRL.csv": "Stefanie",
            kess: "Cory", wick: "Cory", "Xander_Proxy_EDH_IRL.csv": "Cory", "MonoRed_Pauper_IRL.csv": "Cory",
        })
        self.assertEqual(manifest["base_precon_by_deck"], {"Yshtola_EDH_IRL.csv": "Scions & Spellcraft"})
        self.assertEqual(manifest["house_rule_companion_by_deck"], {kess: "Lutri, the Spellchaser"})
        self.assertEqual(manifest["open_slots_by_deck"], {wick: 2})
        self.assertEqual((manifest["main_deck_counts"][kess], manifest["main_deck_counts"][wick]), (100, 98))
        lists = {name: read_csv(decks / member) for name, member in mapping.items()}
        self.assertEqual(lists[kess]["Lutri, the Spellchaser"], 1)
        self.assertEqual(lists[wick]["Rat Colony"], 25)
        previous = read_csv(self.snapshot / "live_state_before_update/current_decks" / wick)
        moved = Counter(["Dark Ritual", "Lich's Relic"])
        self.assertEqual(lists[wick] + moved, previous)
        self.assertEqual(lists[kess] & moved, moved)
        proxy_names = {"Xander_Proxy_EDH_IRL.csv", "Ur_Dragon_Proxy_EDH_IRL.csv"}
        reserved = sum((cards for name, cards in lists.items() if name not in proxy_names), Counter())
        genuine = read_csv(self.snapshot / "Genuine_inventory.csv")
        available = genuine - reserved
        self.assertEqual((sum(reserved.values()), len(reserved)), (559, 358))
        self.assertEqual((sum(available.values()), len(available)), (1680, 922))
        self.assertFalse(available & (moved + Counter(["Lutri, the Spellchaser"])))
        event = json.loads((BASE / "updates/2027-01-01_collection_reconciliation.json").read_bytes())
        self.assertEqual(audit.sha256(available_csv(available, genuine)), event["available_pool_sha256"])


class January1DeckLockTests(unittest.TestCase):
    snapshot = BASE / "2027-01-01-deck-lock"

    def test_after_gifts_state_remains_reproducible(self):
        from audit_physical_collection_proxy_decks import verify
        with redirect_stdout(io.StringIO()):
            verify(state_dir=self.snapshot / "live_state_before_update")

    def test_owner_export_and_transfers(self):
        archive = self.snapshot / "Real_Life_Collection-1-1-2027 (1).zip"
        self.assertEqual(audit.sha256(archive.read_bytes()),
                         "4379731a6a8975c3b62769ad45a3e00627ba6a63285597533d8ea911b9c40c60")
        source = self.snapshot / "decks"
        old = self.snapshot / "live_state_before_update/current_decks"
        manifest = json.loads((source / "manifest.json").read_bytes())
        self.assertEqual(manifest["open_slots_by_deck"], {})
        d, k, w = "Dihada_EDH_IRL.csv", "Kess_EDH_IRL.csv", "Wick_EDH_IRL.csv"
        self.assertEqual(manifest["house_rule_companion_by_deck"], {k: "Lutri, the Spellchaser"})
        cards = {}
        with ZipFile(archive) as z:
            for name, member in manifest["source_deck_mapping"].items():
                self.assertEqual(z.read(member), (source / member).read_bytes())
                cards[name] = read_csv(source / member)
                if name not in (d, k, w):
                    self.assertEqual(z.read(member), (old / name).read_bytes())

        from_kess = Counter(["Syr Konrad, the Grim", "The Master of Lake-town", "Reanimate", "Victimize"])
        from_wick = Counter(["Diabolic Tutor"])
        self.assertEqual(read_csv(old / k) - cards[k], from_kess)
        self.assertEqual(cards[k] - read_csv(old / k), Counter([
            "Glimpse the Unthinkable", "Traumatize", "Kolaghan's Command", "Zevlor, Elturel Exile"]))
        self.assertEqual(read_csv(old / w) - cards[w], from_wick)
        self.assertEqual(cards[w] - read_csv(old / w), Counter([
            "Ayara, First of Locthwain", "Bontu's Monument", "Sign in Blood"]))
        self.assertEqual(cards[w]["Rat Colony"], 25)
        self.assertEqual(cards[k]["Lutri, the Spellchaser"], 1)
        self.assertEqual([sum(cards[n].values()) for n in (d, k, w)], [100, 101, 100])
        added = cards[d] - read_csv(old / d)
        self.assertEqual(sum(added.values()), 28)
        self.assertFalse((from_kess + from_wick) - added)
        self.assertEqual(cards[d]["Primevals' Glorious Rebirth"], 1)
        self.assertEqual(cards[d]["Bladewing, Deathless Tyrant"], 0)

    def test_post_gift_pool_and_deck_lock(self):
        from audit_physical_collection_2026_11_23 import available_csv
        event = json.loads((BASE / "updates/2027-01-01_deck_lock.json").read_bytes())
        manifest = json.loads((ROOT / event["source_deck_manifest"]).read_bytes())
        owned = read_csv(ROOT / event["prior_master_inventory"])
        previous = read_csv(self.snapshot / "live_state_before_update/current_available.csv")
        reserved = sum((read_csv(self.snapshot / "decks" / member)
                        for name, member in manifest["source_deck_mapping"].items()
                        if manifest["allocation_by_deck"][name] == "genuine"), Counter())
        self.assertFalse(reserved - owned)
        free = owned - reserved
        self.assertEqual((sum(reserved.values()), len(reserved)), (561, 355))
        self.assertEqual((sum(free.values()), len(free)), (1676, 921))
        self.assertEqual((sum((previous - free).values()), sum((free - previous).values())), (28, 26))
        self.assertFalse(free & Counter(["Sword of the Animist", "Kirk, Commanding Officer",
                                        "Bontu's Monument", "Kolaghan's Command", "Diabolic Tutor"]))
        self.assertEqual(audit.sha256(available_csv(free, owned)), event["available_pool_sha256"])


class January2KorvoldTests(unittest.TestCase):
    snapshot = BASE / "2027-01-02"
    previous = snapshot / "live_state_before_update"

    def test_january_1_deck_lock_remains_reproducible(self):
        from audit_physical_collection_proxy_decks import verify
        with redirect_stdout(io.StringIO()):
            verify(state_dir=self.previous)

    def test_korvold_export_and_available_cards(self):
        from audit_physical_collection_2026_11_23 import available_csv
        archive = self.snapshot / "Real_Life_Collection-1-2-2027.zip"
        self.assertEqual(audit.sha256(archive.read_bytes()),
                         "369e13315dfa0c941d7a5e7068a95b78ad419a47ce42fc5bf9853fa4a45d36d2")
        event = json.loads((BASE / "updates/2027-01-02_korvold_3_0.json").read_bytes())
        manifest = json.loads((self.snapshot / "decks/manifest.json").read_bytes())
        name = "Korvold_Jund_EDH_IRL.csv"
        self.assertEqual(manifest["source_deck_mapping"][name], "Korvold_3_0.csv")
        self.assertEqual(set(event["deck_changes"]), {name})
        old = read_csv(self.previous / "current_decks" / name)
        with ZipFile(archive) as z:
            self.assertEqual(len(z.namelist()), 8)
            for deck, member in manifest["source_deck_mapping"].items():
                self.assertEqual(z.read(member), (self.snapshot / "decks" / member).read_bytes())
                if deck != name:
                    self.assertEqual(z.read(member), (self.previous / "current_decks" / deck).read_bytes())
        new = read_csv(self.snapshot / "decks/Korvold_3_0.csv")
        self.assertEqual((sum(new.values()), new["Korvold, Fae-Cursed King"]), (100, 1))
        added, removed = new - old, old - new
        self.assertEqual((sum(added.values()), sum(removed.values())), (21, 21))
        self.assertEqual(event["deck_changes"][name], {"added": added, "removed": removed})
        free = read_csv(self.previous / "current_available.csv")
        self.assertFalse(added - free)
        free = free - added + removed
        self.assertEqual((sum(free.values()), len(free)), (1676, 916))
        for card in ("Mirkwood", "Supernatural Stamina"):
            self.assertEqual((new[card], free[card]), (1, 0), card)
        for card in ("Wastewood Verge", "Undying Malice"):
            self.assertEqual((new[card], free[card]), (0, 1), card)
        owned = read_csv(ROOT / event["prior_master_inventory"])
        self.assertEqual(audit.sha256(available_csv(free, owned)), event["available_pool_sha256"])


class January2YshtolaLockTests(unittest.TestCase):
    snapshot = BASE / "2027-01-02-yshtola-lock"
    previous = snapshot / "live_state_before_update"

    def test_january_2_korvold_state_remains_reproducible(self):
        from audit_physical_collection_proxy_decks import verify
        with redirect_stdout(io.StringIO()):
            verify(state_dir=self.previous)

    def test_approved_list_and_29_swaps(self):
        from audit_physical_collection_2026_11_23 import available_csv
        event = json.loads((BASE / "updates/2027-01-02_yshtola_lock.json").read_bytes())
        source = self.snapshot / "Yshtola_approved_Archidekt.txt"
        self.assertEqual(ROOT / event["approved_decklist"], source)
        self.assertEqual(audit.sha256(source.read_bytes()),
                         "bff1e0dcf0307c30509e34496385de16019da6f77e02f7a2000ac01ee549fbcd")
        self.assertEqual(event["approved_decklist_sha256"], audit.sha256(source.read_bytes()))
        name = "Yshtola_EDH_IRL.csv"
        manifest = json.loads((self.snapshot / "decks/manifest.json").read_bytes())
        commander = manifest["commander_by_deck"][name]
        self.assertEqual(commander, "Y'shtola, Night's Blessed")
        self.assertNotIn(name, manifest["base_precon_by_deck"])
        approved = Counter()
        for line in source.read_text(encoding="utf-8").splitlines():
            quantity, card = line.partition(" (")[0].split("x ", 1)
            self.assertEqual("[Commander{top}]" in line, card == commander)
            approved[card] += int(quantity)
        self.assertEqual((sum(approved.values()), len(approved), approved[commander]), (100, 89, 1))
        self.assertEqual({k: v for k, v in approved.items() if v > 1},
                         {"Island": 5, "Plains": 4, "Swamp": 5})
        mapping = manifest["source_deck_mapping"]
        with ZipFile(self.snapshot / manifest["source_archive"]) as archive:
            self.assertCountEqual(archive.namelist(), mapping.values())
            for deck, member in mapping.items():
                self.assertEqual(archive.read(member), (self.snapshot / "decks" / member).read_bytes())
                if deck != name:
                    self.assertEqual(archive.read(member), (self.previous / "current_decks" / deck).read_bytes())
        self.assertEqual(read_csv(self.snapshot / "decks" / mapping[name]), approved)
        old = read_csv(self.previous / "current_decks" / name)
        added, removed = approved - old, old - approved
        self.assertEqual(event["deck_changes"], {name: {"added": added, "removed": removed}})
        swaps = event["one_for_one_swaps"]
        self.assertEqual(len(swaps), 29)
        self.assertEqual(Counter(row["in"] for row in swaps), added)
        self.assertEqual(Counter(row["out"] for row in swaps), removed)
        free = read_csv(self.previous / "current_available.csv")
        self.assertFalse(added - free)
        free = free - added + removed
        self.assertEqual((sum(free.values()), len(free)), (1676, 930))
        owned = read_csv(ROOT / event["prior_master_inventory"])
        self.assertEqual(audit.sha256(available_csv(free, owned)), event["available_pool_sha256"])


if __name__ == "__main__":
    unittest.main()
