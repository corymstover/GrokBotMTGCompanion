# Physical Magic collection — live status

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
| [Lord Xander](current_decks/Xander_EDH_IRL.csv) | 100 + separate Lutri companion |
| [Dihada](current_decks/Dihada_EDH_IRL.csv) | 100 |
| [Korvold](current_decks/Korvold_Jund_EDH_IRL.csv) | 100 |
| [Locutus](current_decks/Locutus_Orzhov_Borg_EDH_IRL.csv) | 100 |
| [Mono-Red Madness](current_decks/MonoRed_Pauper_IRL.csv) | 60 (13 proxies) |

Lord Xander explicitly retained; proposed Zevlor lists are not approved replacements. Lutri is locally allowed as a companion outside the 100, not officially legal as a Commander companion. Mono-Black Devotion remains disassembled. Prior snapshots and approved 62-deck encyclopedia are unchanged. November 25 live state preserved under [live_state](2026-11-25/live_state/); historic Dihada approval and Balrog sale events retained. Historical owned-card Oracle catalogue dated November 8 is not current.

Verification: `python3 scripts/audit_physical_collection.py --check`, `python3 scripts/audit_physical_collection_2026_11_29.py --check`, `python3 -m unittest tests/test_physical_collection.py`.
