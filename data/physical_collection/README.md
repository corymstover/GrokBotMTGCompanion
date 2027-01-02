# Physical Magic collection — live status

## January 2, 2027 — Y’shtola spellslinger control

**1,676 genuine cards across 930 names are available for deckbuilding.** All eight lists are complete. The [two gifts](updates/2027-01-01_gifts.json) remain excluded. The collection still contains 2,237 genuine cards and 200 proxies.

| Player | Deck | Format | Cards assigned |
| --- | --- | --- | --- |
| Stefanie | [Dihada, Binder of Wills · 3.1](current_decks/Dihada_EDH_IRL.csv) | EDH | 100 genuine |
| Stefanie | [Y'shtola, Night's Blessed](current_decks/Yshtola_EDH_IRL.csv) | EDH | 100 genuine · Spellslinger control |
| Stefanie | [Korvold, Fae-Cursed King · 3.0](current_decks/Korvold_Jund_EDH_IRL.csv) | EDH | 100 genuine |
| Stefanie | [The Ur-Dragon](current_decks/Ur_Dragon_Proxy_EDH_IRL.csv) | EDH | 100 proxies |
| Cory | [Kess, Dissident Mage](current_decks/Kess_EDH_IRL.csv) | EDH | 100 genuine + Lutri as a separate house-rule companion |
| Cory | [Wick, the Whorled Mind](current_decks/Wick_EDH_IRL.csv) | EDH | 100 genuine · 25 Rat Colony |
| Cory | [Lord Xander, the Collector](current_decks/Xander_Proxy_EDH_IRL.csv) | EDH | 100 proxies |
| Cory | [Mono-Red Madness](current_decks/MonoRed_Pauper_IRL.csv) | Pauper | 60 genuine |

### Y’shtola, Night’s Blessed

Stefanie’s [approved Archidekt list](2027-01-02-yshtola-lock/Yshtola_approved_Archidekt.txt) changes 29 of the 100 cards in [Scions & Spellcraft](https://magic.wizards.com/en/news/announcements/final-fantasy-commander-decklists). All 29 additions came from the available pool and all 29 cuts returned to it. The list includes Archaeomancer, five Islands, four Plains and five Swamps.

The [updated deck archive](2027-01-02-yshtola-lock/Real_Life_Collection-1-2-2027-Yshtola-Lock.zip) combines the approved list with the seven unchanged January 2 exports. The source text preserves set codes and tags. The inventory tracks names and quantities. The [previous decklists and pool](2027-01-02-yshtola-lock/live_state_before_update) preserve the state immediately before these swaps.

| Inventory | Copies | Distinct names |
| --- | ---: | ---: |
| [Current combined inventory](live_inventory/2027-01-01_combined_after_gifts.csv) | 2,437 | 1,354 |
| Proxies assigned to Xander and The Ur-Dragon | 200 | 172 |
| Genuine cards owned | 2,237 | 1,224 |
| Genuine cards assigned | 561 | 344 |
| Genuine cards available | **1,676** | **930** |

Subtract the two proxy lists once by quantity. For example, one of the two copies of Dark Ritual is a proxy in Xander and the genuine copy is in Kess. No copy is available. Regular basic lands remain unrestricted for deckbuilding.

[Available cards](current_available.csv) · [Genuine inventory](live_inventory/2027-01-01_genuine_after_gifts.csv) · [Proxy inventory](2027-01-01/Proxy_inventory.csv) · [Current status](current_status.json) · [Deck manifest](2027-01-02-yshtola-lock/decks/manifest.json) · [Snapshot manifest](2027-01-02-yshtola-lock/manifest.json) · [All 29 swaps](updates/2027-01-02_yshtola_lock.json) · [Original inventory before gifts](2027-01-01/Every_Card_we_own_IRL_uploaded.csv)

Run `python3 scripts/audit_physical_collection.py --check` to verify the exports and allocations. This check covers inventory and deck counts only.

## January 2, 2027 — Korvold 3.0

In the [earlier January 2 update](updates/2027-01-02_korvold_3_0.json), Stefanie changed 21 of Korvold’s 100 cards. All 21 additions came from the available pool, and all 21 cuts returned to it. At that point the other seven lists still matched the January 1 export, leaving 1,676 copies across 916 available names.

| Card | In Korvold | Available in inventory |
| --- | ---: | ---: |
| Mirkwood | 1 | 0 |
| Supernatural Stamina | 1 | 0 |
| Undying Malice | 0 | 1 |
| Wastewood Verge | 0 | 1 |

The [January 2 archive](2027-01-02/Real_Life_Collection-1-2-2027.zip) contains decklists only. The inventory still uses the January 1 export with the two gifts deducted. The available count for Undying Malice comes from that inventory.

## January 1, 2027 — Dihada 3.1, Kess and Wick locked in

All eight decks were complete. The six genuine decks used 561 cards across 355 names, leaving 1,676 copies across 921 names.

- **Dihada 3.1** changed 28 slots. Kess supplied *Reanimate*, *Victimize*, *Syr Konrad, the Grim* and *The Master of Lake-town*. Wick supplied *Diabolic Tutor*. The other 23 copies came from the available pool. *Primevals' Glorious Rebirth* stayed in the deck.
- **Kess** received *Kolaghan's Command* from Dihada plus *Glimpse the Unthinkable*, *Traumatize* and *Zevlor, Elturel Exile* from the pool. Lutri remains separate from the 100.
- **Wick** received *Bontu's Monument* from Dihada plus *Ayara, First of Locthwain* and *Sign in Blood* from the pool. This fills the new vacancy and both earlier openings from moving Dark Ritual and Lich's Relic to Kess.

In total, 28 copies left the available pool and 26 returned. The five other deck exports are byte-for-byte unchanged.

[January 1 deck ZIP](<2027-01-01-deck-lock/Real_Life_Collection-1-1-2027 (1).zip>) · [Deck manifest](2027-01-01-deck-lock/decks/manifest.json) · [Snapshot manifest](2027-01-01-deck-lock/manifest.json) · [Card-by-card changes](updates/2027-01-01_deck_lock.json) · [Available cards after the changes](2027-01-02/live_state_before_update/current_available.csv)

## January 1, 2027 — before the deck changes

The [first export](2027-01-01/manifest.json) added 51 genuine cards since December 20 and included Kess for the first time. Cory then gave away one Sword of the Animist and one Kirk, Commanding Officer. Both were unassigned. The [state after the gifts](2027-01-01-deck-lock/live_state_before_update/current_status.json) had 1,678 available cards across 920 names and two openings in Wick.

[Previous deck ZIP](2027-01-01/Real_Life_Collection-1-1-2027.zip) · [Earlier allocation](updates/2027-01-01_collection_reconciliation.json) · [Pool after gifts](2027-01-01-deck-lock/live_state_before_update/current_available.csv)

## December 20, 2026 — collection update

The combined export contains **2,388 copies across 1,317 names**. The December 20 update adds 25 genuine copies across 21 names. Of those, 16 names are new to the combined export. Cruel Calculations, Malakir Rebirth // Malakir Mire, and Strionic Resonator each gained a first genuine copy alongside an existing deck proxy.

| Collection | Copies | Distinct names |
| --- | ---: | ---: |
| Genuine cards owned | 2,188 | 1,186 |
| Genuine cards in five built decks | 460 | 298 |
| Genuine cards available | **1,728** | **948** |
| Proxies in the Xander and Ur-Dragon decks | 200 | 172 |

All seven deck CSVs match December 16 byte for byte. The ZIP uses a new filename for Cory's Xander proxy list. All 25 added cards are available for deckbuilding.

[December 20 available cards](2027-01-01/live_state_before_update/current_available.csv) · [Genuine inventory](2026-12-20/Genuine_inventory.csv) · [Exact inventory upload](2026-12-20/Every_Card_we_own_IRL_uploaded.csv) · [Exact deck ZIP](2026-12-20/Real_Life_Collection-12-20-2026.zip) · [Snapshot manifest](2026-12-20/manifest.json) · [Card-by-card changes](updates/2026-12-20_collection_reconciliation.json)

## December 16, 2026 — proxy decks and Wick update

The combined export contains **2,363 copies across 1,301 names**. Both 100-card proxy decks account for the entire 200-copy increase, matching by card name and quantity. They introduce 134 names to the export and add copies of 38 names already held as genuine cards. The genuine inventory remains **2,163 copies across 1,167 names**.

| Allocation | Decks | Copies | Distinct names |
| --- | ---: | ---: | ---: |
| Genuine cards in decks | 5 | 460 | 298 |
| Genuine cards available | | **1,703** | **928** |
| Proxies in decks | 2 | 200 | 172 |

### December 16 decks

| Deck | Cards | Update |
| --- | ---: | --- |
| [Wick, the Whorled Mind](2026-12-16/decks/Cory_s_IRL_Wick__the_Whorled_Mind_EDH_Deck.csv) | 100 | Nine cards in and nine out. Retains 25 Rat Colony. |
| [Dihada, Binder of Wills](current_decks/Dihada_EDH_IRL.csv) | 100 | Matches the prior export byte for byte. |
| [Korvold, Fae-Cursed King](current_decks/Korvold_Jund_EDH_IRL.csv) | 100 | Matches the prior export byte for byte. |
| [Y'shtola, Night's Blessed](current_decks/Yshtola_EDH_IRL.csv) | 100 | Matches the prior export byte for byte. |
| [Mono-Red Madness](current_decks/MonoRed_Pauper_IRL.csv) | 60 | Matches the prior export byte for byte. |
| [Lord Xander, the Collector](current_decks/Xander_Proxy_EDH_IRL.csv) | 100 | New all-proxy list, including the commander. No companion in the export. |
| [The Ur-Dragon](current_decks/Ur_Dragon_Proxy_EDH_IRL.csv) | 100 | Stefanie’s new all-proxy list, including the commander. |

Cory confirmed the original genuine Lord Xander deck was taken apart. Its 100 main-deck cards and separate local house-rule Lutri companion were released. After Wick’s swaps, availability rose from **1,602 to 1,703 copies** and from **865 to 928 names**. All 200 proxies stay assigned to their respective decks. Hypothetical builds, including RogSi, reserve zero copies.

**Wick added** Blightbelly Rat, Crumbling Necropolis, Dark Ritual, Demonmail Hauberk, Diabolic Tutor, Ingris Stingerquill, Lich's Relic, Maestros Theater, and Mudflat Village.

**Wick removed** Anoint with Affliction, Blazing Crescendo, Crosis's Catacombs, Decanter of Endless Water, Izzet Charm, Izzet Guildgate, Myr Convert, one Swamp, and Undercity Dire Rat.

[Exact inventory upload](2026-12-16/Every_Card_we_own_IRL_uploaded.csv) · [Normalized combined inventory](2026-12-16/Every_Card_we_own_IRL.csv) · [Genuine inventory](2026-12-16/Genuine_inventory.csv) · [Proxy inventory](2026-12-16/Proxy_inventory.csv) · [December 16 available cards](2026-12-20/live_state_before_update/current_available.csv) · [Exact deck ZIP](2026-12-16/Real_Life_Collection-12-16-2026.zip) · [Deck manifest](2026-12-16/decks/manifest.json) · [Card-by-card reconciliation](updates/2026-12-16_collection_reconciliation.json) · [Previous live state](2026-12-16/live_state_before_proxy_update)

Verify with `python3 scripts/audit_physical_collection.py --check`.

## Earlier December 16 genuine Xander lock-in

**December 16, 2026.** Cory locked Lord Xander at 100 cards including the commander, plus Lutri as the separate local house-rule companion. Six decks reserve 561 of 2,163 owned copies. The available pool contains 1,602 copies across 865 distinct names.

| Returned to the available pool | Reserved for Lord Xander |
| --- | --- |
| Marchesa, Dealer of Death | Reanimate |
| Grixis Panorama | Seething Landscape |
| Eldritch Pact | Traumatize |
| Glimpse the Unthinkable | Breaking // Entering |
| Eject the Warp Core | Theorix Charm |

Each swap moves one copy in each direction. One Theorix Charm and one Maestros Theater remain available. Karlach, Fury of Avernus and Andoria are in the locked deck.

[Locked export](2026-12-16/Cory_s_IRL_Lord_Xander_EDH_approved.csv) · [Available cards at lock-in](2026-12-16/live_state_before_proxy_update/current_available.csv) · [Change record](updates/2026-12-16_xander_owner_approved_upgrade.json) · [Master inventory](2026-12-15/Every_Card_we_own_IRL.csv)

## December 15 inventory and deck update

**December 15, 2026.** The collection contains 2,163 physical cards across 1,167 names. Six decks reserve 561 copies, including the separate house-rule Lutri companion for Lord Xander. All six decks can be built together. The remaining 1,602 copies across 864 names are available.

[Collection CSV](2026-12-15/Every_Card_we_own_IRL.csv) · [Original export](2026-12-15/Every_Card_we_own_IRL_uploaded.csv) · [Deck archive](2026-12-15/decks/manifest.json) · [December 15 available cards](2026-12-16/live_state_before_update/current_available.csv) · [Change record](updates/2026-12-15_collection_reconciliation.json)

The December 15 export added 12 copies across 12 names. Nine were first copies. Agony Warp, Unstable Frontier and Zombie Outlander each increased from one to two.

| Deck | Removed | Added |
| --- | --- | --- |
| Lord Xander | Stormcatch Mentor | Bruvac the Grandiloquent |
| Dihada | Sword of the Animist | Flowering of the White Tree |

## December 12 afternoon update

The afternoon export added seven copies, bringing the collection to 2,151 cards across 1,158 names. Seething Landscape, Shore Snapper and Viashino Skeleton were first copies. Bone Splinters, Crumbling Necropolis, Dregscape Zombie and Vectis Agents each gained one copy. [Collection CSV](2026-12-12/afternoon_update/Every_Card_we_own_IRL.csv) · [Change record](updates/2026-12-12_afternoon_collection_reconciliation.json)

## December 12 earlier update

**December 12, 2026.** The collection contains 2,144 physical copies across 1,155 card names. The six active decks reserve 561 copies, including Xander’s separate house-rule Lutri companion. This leaves 1,583 copies across 851 names available for deckbuilding.

Eight card names joined the collection. Sarkhan the Masterless and Theorix Charm each increased from one copy to two. All ten added copies are available.

[Collection CSV](2026-12-12/Every_Card_we_own_IRL.csv) · [Original export](2026-12-12/Every_Card_we_own_IRL_uploaded.csv) · [Decklists](2026-12-12/afternoon_update/live_state_before_update/current_decks/) · [Available cards](2026-12-12/afternoon_update/live_state_before_update/current_available.csv) · [Change record](updates/2026-12-12_collection_reconciliation.json)

## Historical December 11 update

**December 11, 2026.** [Collection CSV](2026-12-11/Every_Card_we_own_IRL.csv) · [Original export](2026-12-11/Every_Card_we_own_IRL_uploaded.csv) · [December 11 decklists](2026-12-12/live_state_before_update/current_decks/) · [December 11 available cards](2026-12-12/live_state_before_update/current_available.csv) · [Change record](updates/2026-12-11_collection_reconciliation.json)

The collection contains 2,134 physical copies across 1,147 names. The [December 9 deck archive](2026-12-09/decks/manifest.json) reserves 561 copies across five Commander decks (including Xander’s separate Lutri companion) and Mono-Red Pauper. All six decks can be built together. The remaining 1,573 copies span 843 names.

Four cards entered the available pool, one copy each: Flourishing Hunter, Mesa Cavalier, Scavenged Blade, and Silas Renn, Seeker Adept.

## Historical December 9 update

**December 9, 2026 — mail arrivals.** [Master inventory](2026-12-09/Every_Card_we_own_IRL.csv) · [Exact uploaded CSV](2026-12-09/Every_Card_we_own_IRL_uploaded.csv) · [Deck archive manifest](2026-12-09/decks/manifest.json) · [Card-by-card changes](updates/2026-12-09_collection_reconciliation.json) · [Available pool](current_available.csv) · [Live status](current_status.json)

| Metric | December 6 | December 9 |
| --- | ---: | ---: |
| Owned copies | 2,115 | 2,130 |
| Distinct names | 1,131 | 1,143 |
| Active decks | 6 | 6 |
| Reserved copies | 561 | 561 |
| Available copies | 1,554 | 1,569 |
| Available names | 827 | 839 |
| Pending proxies | 0 | 0 |

Fifteen copies arrived across fourteen names. Twelve names are new, including two copies of Elder Mastery. Corpse Appraiser and Inalla, Archmage Ritualist each increased from one to two. All fifteen copies are available. The six deck CSVs match the December 6 exports exactly. Xander's 101st card is the separate local Lutri companion.

Audit with `python3 scripts/audit_physical_collection.py --check`.

## Historical December 6 update

**December 6, 2026 — full collection and deck refresh.** [Reconciled inventory](2026-12-06/Every_Card_we_own_IRL.csv) · [Exact uploaded CSV](2026-12-06/Every_Card_we_own_IRL_uploaded.csv) · [Deck archive manifest](2026-12-06/decks/manifest.json) · [Reconciliation](updates/2026-12-06_collection_reconciliation.json) · [Available pool](current_available.csv) · [Live status](current_status.json)

| Metric | Dec 5 | Dec 6 |
| --- | ---: | ---: |
| Owned copies | 1,845 | 2,115 |
| Distinct names | 1,063 | 1,131 |
| Active decks | 6 | 6 |
| Reserved copies | 521 | 561 |
| Available copies | 1,324 | 1,554 |
| Available names | 782 | 827 |
| Pending proxies | 0 | 0 |

270 additional copies, 68 new names, zero removals. Three repeated rows (Konstrari Charm, Spread the Sickness, Temple of the False God) aggregated without changing the total. Wick added; Mono-Black Infect omitted from the new archive and no longer reserved (disassembly not separately confirmed). Korvold has five swaps. Xander, Dihada, Y'shtola and Mono-Red are byte-identical to December 5. All six decks can be simultaneously allocated to recorded inventory. Lutri remains a separate local Rule 0 companion. Regular basics unrestricted. No Oracle catalogue or exact-Grixis tracker refresh.

## Active decks in the December 6 snapshot

- [Xander_EDH_IRL.csv](2026-12-06/decks/Cory_s_IRL_Lord_Xander_EDH.csv) — 101 cards
- [Dihada_EDH_IRL.csv](current_decks/Dihada_EDH_IRL.csv) — 100 cards
- [Korvold_Jund_EDH_IRL.csv](current_decks/Korvold_Jund_EDH_IRL.csv) — 100 cards
- [MonoRed_Pauper_IRL.csv](current_decks/MonoRed_Pauper_IRL.csv) — 60 cards
- [Yshtola_EDH_IRL.csv](current_decks/Yshtola_EDH_IRL.csv) — 100 cards
- [Wick_EDH_IRL.csv](2026-12-06/decks/Cory_s_IRL_Wick__the_Whorled_Mind_EDH_Deck.csv) — 100 cards

Audit: `python3 scripts/audit_physical_collection.py --check`. [Frozen December 5 state](2026-12-06/live_state_before_update/).

## Historical December 5 Xander update

**December 5, 2026 — owner-confirmed Xander update.** [Master inventory](2026-12-05/Every_Card_we_own_IRL.csv) · [Exact approved Xander list](2026-12-05/Cory_s_IRL_Lord_Xander_EDH_approved.csv) · [Owner-confirmed swap](updates/2026-12-05_xander_owner_approved_upgrade.json) · [Available pool](current_available.csv) · [Live status](current_status.json)

Izzet Charm out, Maestros Charm in. 1,845 owned copies / 1,063 names; 521 reserved across six decks; 1,324 available copies / 782 names; zero pending proxies. Xander remains 100 + separate local Rule 0 Lutri companion. Both Izzet Charm copies now available, sole Maestros Charm reserved in Xander. All five other decks unchanged; Wick remains hypothetical.

Audit: `python3 scripts/audit_physical_collection.py --check`. [Prior mail-update state](2026-12-05/live_state_before_xander_upgrade/).

## Historical December 5 mail update

**December 5, 2026 — mail update.** [Master inventory](2026-12-05/Every_Card_we_own_IRL.csv) · [Reconciliation](updates/2026-12-05_collection_reconciliation.json) · [Available pool](current_available.csv) · [Live status](current_status.json)

| Metric | December 4 evening | Current |
| --- | ---: | ---: |
| Owned copies | 1,833 | 1,845 |
| Distinct names | 1,052 | 1,063 |
| Active decks | 6 | 6 |
| Reserved copies | 521 | 521 |
| Available copies | 1,312 | 1,324 |
| Available names | 772 | 783 |
| Pending proxies | 0 | 0 |

12 additional copies, 11 new names, no removals. All six active decklists remain byte-identical. No incoming Rat deck or suggested Wick swaps allocated; Borg remains disassembled. Lutri remains the separate local Rule 0 companion. Regular basic lands remain unrestricted for deckbuilding. No Oracle catalogue or separate exact-Grixis tracker refresh.

Audit: `python3 scripts/audit_physical_collection.py --check`. Prior live state frozen under [December 5 pre-update snapshot](2026-12-05/live_state_before_mail_update/).

## Historical December 4 evening record

**December 4, 2026 — evening update.** [Master inventory](2026-12-04/evening_update/Every_Card_we_own_IRL.csv) · [Reconciliation](updates/2026-12-04_evening_collection_reconciliation.json) · [Available pool](current_available.csv) · [Live status](current_status.json)

| Metric | Before evening update | Current |
| --- | ---: | ---: |
| Owned copies | 1,657 | 1,833 |
| Distinct names | 962 | 1,052 |
| Active decks | 5 | 6 |
| Reserved | 421 | 521 |
| Available copies | 1,236 | 1,312 |
| Available names | 758 | 772 |
| Pending proxies | 0 | 0 |

176 additional copies, 90 new names, no removals. Y'shtola assembled; Xander and Dihada updated from exact owner-approved CSVs. Korvold and both Pauper decks unchanged. Borg remains disassembled. Lutri is counted separately as a local Rule 0 companion, not officially legal as a Commander companion. Regular basics unrestricted for building. No proposed Mishra deck allocated. No Oracle catalogue refresh or exact Grixis tracker refresh.

## Active decks

- [Xander_EDH_IRL.csv](2026-12-04/evening_update/Cory_s_IRL_Lord_Xander_EDH_approved_v2.csv) — 101 cards
- [Dihada_EDH_IRL.csv](current_decks/Dihada_EDH_IRL.csv) — 100 cards
- [Korvold_Jund_EDH_IRL.csv](current_decks/Korvold_Jund_EDH_IRL.csv) — 100 cards
- [MonoRed_Pauper_IRL.csv](current_decks/MonoRed_Pauper_IRL.csv) — 60 cards
- [MonoBlack_Infect_Pauper_IRL.csv](current_decks/MonoBlack_Infect_Pauper_IRL.csv) — 60 cards
- [Yshtola_EDH_IRL.csv](current_decks/Yshtola_EDH_IRL.csv) — 100 cards

## Approved revisions

- [Xander two swaps](updates/2026-12-04_xander_owner_approved_upgrade_v2.json)
- [Dihada three swaps](updates/2026-12-04_dihada_owner_approved_upgrade.json)
- [Exact archive members](2026-12-04/evening_update/decks/manifest.json)
- [Frozen previous live state](2026-12-04/live_state_before_evening_update/)

Audit: `python3 scripts/audit_physical_collection_2026_12_04.py --check`.

## Historical pre-evening record

**December 4, 2026 — Orzhov Borg disassembled.** [Owner-confirmed release](updates/2026-12-04_borg_disassembly.json), [available pool](current_available.csv), [live status](current_status.json), [authoritative inventory](2026-12-04/Every_Card_we_own_IRL.csv).

| Metric | Before disassembly | Current |
| --- | ---: | ---: |
| Recorded owned copies | 1,657 | 1,657 |
| Distinct names | 962 | 962 |
| Active decks | 6 | 5 |
| Reserved cards | 521 | 421 |
| Available cards | 1,136 | 1,236 |
| Available names | 712 | 758 |
| Pending proxies | 0 | 0 |

All 100 Borg cards returned to the pool, including 17 Plains and 16 Swamps. Historical deck source and exact pre-disassembly state preserved. All five other decklists unchanged. Owner reports extra regular basic lands of every color; unrestricted for deckbuilding, but exact new quantities not recorded. No hypothetical Grixis deck is reserved. Lutri remains separate local Rule 0 companion. Current audit: `python3 scripts/audit_physical_collection_2026_12_04.py --check`.

## Active decks

- [Xander_EDH_IRL.csv](2026-12-04/live_state_before_xander_upgrade/current_decks/Xander_EDH_IRL.csv)
- [Dihada_EDH_IRL.csv](current_decks/Dihada_EDH_IRL.csv)
- [Korvold_Jund_EDH_IRL.csv](current_decks/Korvold_Jund_EDH_IRL.csv)
- [MonoRed_Pauper_IRL.csv](current_decks/MonoRed_Pauper_IRL.csv)
- [MonoBlack_Infect_Pauper_IRL.csv](current_decks/MonoBlack_Infect_Pauper_IRL.csv)

## Historical pre-disassembly record

**As of December 4, 2026:** [authoritative inventory](2026-12-04/Every_Card_we_own_IRL.csv), [manifest](2026-12-04/manifest.json), [reconciliation](updates/2026-12-04_collection_reconciliation.json), [December 3 six-deck archive](2026-12-03/decks/manifest.json) with [December 4 owner-approved Xander override](2026-12-04/Cory_s_IRL_Lord_Xander_EDH_approved.csv), [available pool](current_available.csv), [live status](current_status.json).

| Metric | Dec 1 published | Dec 4 |
| --- | ---: | ---: |
| Owned copies | 1,630 | **1,657** |
| Distinct names | 944 | **962** |
| Active deck slots | 521 | 521 |
| Physical reserved | 512 | **521** |
| Pending proxies | 9 | **0** |
| Available copies | 1,118 | **1,136** |
| Available names | 695 | **712** |

27 additional copies, 18 new names, zero removals. All six decks are physically covered simultaneously. Xander's December 4 owner-confirmed nine-swap upgrade is now live ([exact approval and reconciliation](updates/2026-12-04_xander_owner_approved_upgrade.json)). Mindcrank, Maddening Cacophony, Deadly Rollick, Diabolic Revelation, Gandalf, Marchesa, Karlach, Thought Scour and Oscorp Industries are reserved; the nine removed cards return to the available pool. The five other decks are byte-identical. Lutri is a separate local Rule 0 companion. No sideboards supplied. The earlier same-day live state is frozen under [live_state_before_xander_upgrade](2026-12-04/live_state_before_xander_upgrade/). No new Oracle catalogue or exact-Grixis tracker refresh. Current check: `python3 scripts/audit_physical_collection_2026_12_04.py --check`.

## Current decks

- [Xander_EDH_IRL.csv](2026-12-04/Cory_s_IRL_Lord_Xander_EDH_approved.csv) — 101 cards
- [Dihada_EDH_IRL.csv](current_decks/Dihada_EDH_IRL.csv) — 100 cards
- [Korvold_Jund_EDH_IRL.csv](current_decks/Korvold_Jund_EDH_IRL.csv) — 100 cards
- [Locutus_Orzhov_Borg_EDH_IRL.csv](current_decks/Locutus_Orzhov_Borg_EDH_IRL.csv) — 100 cards
- [MonoRed_Pauper_IRL.csv](current_decks/MonoRed_Pauper_IRL.csv) — 60 cards
- [MonoBlack_Infect_Pauper_IRL.csv](current_decks/MonoBlack_Infect_Pauper_IRL.csv) — 60 cards

## Previous published state (historical)

**As of December 1, 2026:** [authoritative inventory](2026-12-01/Every_Card_we_own_IRL.csv), [manifest](2026-12-01/manifest.json), [reconciliation](updates/2026-12-01_collection_reconciliation.json), [available pool](current_available.csv), [live status](current_status.json).

| Metric | Nov 30 published (five decks) | Dec 1 |
| --- | ---: | ---: |
| Owned copies | 1,617 | **1,630** |
| Distinct names | 934 | **944** |
| Active deck slots | 461 | 521 |
| Physical reserved | 452 | **512** |
| Pending Mono-Red proxies | 9 | **9** |
| Available copies | 1,165 | **1,118** |
| Available names | 696 | **695** |

13 additional copies, 10 new names, zero removals. Latest [Nov 30 six-deck archive](2026-11-30/decks/manifest.json) adds Mono-Black Infect Control, 60/60 owned; no sideboard reserved. [Dec 1 Xander export](2026-12-01/Cory_s_IRL_Lord_Xander_EDH.csv) supersedes its prior source with 14 owner-confirmed swaps. Remaining five decks match the Nov 30 archive. Lutri remains a separate local companion. No recommended future changes adopted. Historical Oracle catalogue remains dated Nov 8; separate exact-Grixis tracker not updated.

Current audit: `python3 scripts/audit_physical_collection_2026_12_01.py --check`; historic audits use frozen live-state copies.

## Previous published state (historical)

**As of November 30, 2026:** [authoritative inventory](2026-11-30/Every_Card_we_own_IRL.csv), [manifest](2026-11-30/manifest.json), [reconciliation](updates/2026-11-30_collection_reconciliation.json), [current available pool](current_available.csv), [live status](current_status.json).

| Metric | Nov 29 reconciled | Nov 30 |
| --- | ---: | ---: |
| Owned copies | 1,584 | **1,617** |
| Distinct names | 906 | **934** |
| Active deck slots | 461 | 461 |
| Physical reserved | 448 | **452** |
| Pending Mono-Red proxies | 13 | **9** |
| Available copies | 1,136 | **1,165** |
| Available names | 669 | **696** |

33 additional copies, 28 new names, zero removals. Four Grab the Prize copies fill existing Mono-Red slots; remaining shortfalls: 4 Voldaren Epicure, 2 Fireblast, 2 Lava Dart, 1 Kessig Flamebreather. Latest [Nov 29 deck archive](2026-11-29/decks/manifest.json) has one Xander change: Gandalf, Goblins' Bane // Flameshape in, Test of Priorities out. This is synchronization of the supplied source, not a new recommendation. The previous Nov 29 published state counted 670 available names; the exact archive gives 669. [Correction event](updates/2026-11-29_xander_archive_sync.json). Proposed mono-black Pauper deck is not reserved. All other decks and historical records preserved.

## Previous published state (historical)

**As of November 29, 2026:** [authoritative inventory](2026-11-29/Every_Card_we_own_IRL.csv), [manifest](2026-11-29/manifest.json), [available pool](current_available.csv), [live status](current_status.json).

| Metric | Nov 25 corrected | Nov 28 | Nov 29 |
| --- | ---: | ---: | ---: |
| Owned copies | 1,470 | 1,483 | **1,584** |
| Distinct names | 844 | 857 | **906** |
| Active deck slots | 461 | 461 | 461 |
| Physical reserved | 448 | 448 | 448 |
| Pending Mono-Red proxies | 13 | 13 | 13 |
| Available copies | 1,022 | 1,035 | **1,136** |
| Available names | 610 | 621 | **670** |

November 28: [source snapshot](2026-11-28/) and [reconciliation](updates/2026-11-28_collection_reconciliation.json). Fourteen Grixis cards added; Dáin Ironfoot absent; Balrog was already removed from the Nov 25 corrected live inventory. Korvold updated to the owner-supplied archive; four other decks unchanged relative to the prior repository live state.

November 29: [reconciliation](updates/2026-11-29_collection_reconciliation.json). Owner reports buying 100 bulk cards; exact CSV shows 101 additional copies across 49 previously absent names. No removals or deck changes. No assumed correction.

## Active decks

| Deck | Slots |
| --- | ---: |
| [Lord Xander](2026-11-30/decks/Cory_s_IRL_Lord_Xander_EDH.csv) | 100 + separate Lutri companion |
| [Dihada](current_decks/Dihada_EDH_IRL.csv) | 100 |
| [Korvold](current_decks/Korvold_Jund_EDH_IRL.csv) | 100 |
| [Locutus](current_decks/Locutus_Orzhov_Borg_EDH_IRL.csv) | 100 |
| [Mono-Red Madness](current_decks/MonoRed_Pauper_IRL.csv) | 60 (9 proxies currently; 13 at Nov 29) |

Lord Xander explicitly retained; proposed Zevlor lists are not approved replacements. Lutri is locally allowed as a companion outside the 100, not officially legal as a Commander companion. Mono-Black Devotion remains disassembled. Prior snapshots and approved 62-deck encyclopedia are unchanged. November 25 live state preserved under [live_state](2026-11-25/live_state/); historic Dihada approval and Balrog sale events retained. Historical owned-card Oracle catalogue dated November 8 is not current.

Verification: `python3 scripts/audit_physical_collection_2026_11_30.py --check`, `python3 scripts/audit_physical_collection.py --check`, `python3 scripts/audit_physical_collection_2026_11_29.py --check`, `python3 -m unittest tests/test_physical_collection.py`.
