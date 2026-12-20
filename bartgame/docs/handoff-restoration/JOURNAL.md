# Discovery catalogue

The Drain Trophy Case lists **63 item pages and 84 creatures**. The item
journal stores 148 IDs. The first 24 cover the original items, the
next 118 are legacy slots and IDs 142–145 retain historical gold pieces.
The Cream Map and Cream Astrolabe use IDs 146 and 147 in the existing
20-byte bitset. The Forest Map and Forest Astrolabe keep IDs 9 and 10.
The current run checks Forest ownership in its original player flags and
Cream ownership in two formerly reserved inventory bytes. These store
separate Map and Astrolabe masks, with one bit per additional region.
The [item catalogue](../items/PLAYER_ITEM_CATALOG.md) lists every saved ID
and the corresponding page.

The [page table](../../src/item_catalog.inc) merges 31 IDs, including the
hidden lit-lamp state, and retires 53, including five hidden slots. The
empty slot stays reserved. The same page count applies to new and
returning profiles. The item menu and Trophy Case read different facts.
A discovery survives a new run even when the item has been consumed or
the current run has no matching equipment.

## Discovery and save compatibility

Each raw discovery sets its own save bit. The journal builds a second bitset
in memory for the visible pages when loading a profile or recording a find.
A single discovered variant reveals its page. Additional variants never
increase that page's contribution to the found count. Retired records stay
outside both the index and its progress total. The game never saves a list
position.

The [retired records](../items/PLAYER_ITEM_CATALOG.md#retired-records) list
the changes on Continue. A saved quest or bottle can change independently
of the discovery history. The journal preserves the original item bits.

The complete catalogue uses 20 item-bit bytes and 12 enemy-bit bytes. Its two
64-byte JRN2 records occupy SRAM `0x7E40..0x7EBF`. Loading an earlier build's
JRN1 records at `0x7EC0..0x7EFF` copies all original discoveries and publishes a
new generation without modifying either source slot. Alternate slots, an
explicit size/version, checksums, bounds validation and magic written last
reject incomplete records. Appearance preferences begin at `0x7F00` and retain
their original bytes. A run reset never clears catalogue discoveries.

`journal_entry(page,id,out)` reads the metadata for an individual saved ID.
The Trophy Case uses `journal_list_id` to resolve visible rows and
`journal_page_seen` to check discovery. `journal_page_entry` returns the
display name, notes and preview in caller-owned storage. The Spatula and Quick
Flip keep the old tool and skill IDs, so both discoveries carry forward.
Guardian's Pact and Twin Locks track progress outside the item index.

The separate Trading Cards tab has 12 entries. It skips retired card IDs
10, 11, 14 and 15 in the original 16-slot record. Profile completion checks
the 12 active IDs. Trades keep their own completion flags.

`tools/journal_host_review.py` compiles the journal with production item
and enemy metadata against a private SRAM mapping. Its checks cover the raw
IDs, visible pages, high discovery bits, migration, generation wrap,
interrupted writes, invalid bounds and duplicate discoveries. The enemy lab
keeps discoveries in memory only.

## Additive run/profile isolation

The independent run extension keeps two 1,404-byte checksummed records within
reserved 4 KB slots at `0x4000` and `0x5000`, keyed to the unchanged base save's
checksum. A separate versioned 32-byte profile prefix uses two 128-byte slots at
`0x7D00` and `0x7D80`. Compile-time guards keep both ranges below the journal.
Loading an older complete run retains newer profile deaths, score, difficulty
and entitlement choices. If both profile records are lost, a valid run can
recover its profile prefix. Missing or invalid extension data seeds only the
new systems; the existing base Forest/inventory save layout remains intact.

`tools/run_extension_host_review.py` compiles the actual extension C with
production serialization types and graph generation. Its 1,479 production
checks plus 48,640 protected-byte checks cover every incomplete write prefix,
checksum/generation selection, malformed bounds, profile precedence/recovery,
seed matching and erasure isolation. LAB checks confirm no extension/profile
writes. Runtime-only initialization is explicitly stubbed; old base-save
migration and native hardware behavior still require integration evidence.


## Native verification

Run `python3 tools/journal_catalogue_native.py --bundle BUNDLE --out OUT --all-items`
against a matching ROM, map and asset header. The probe opens the cabinet
with a private, fully discovered profile and checks every visible item and
creature against the linked cartridge. It verifies the selected ID, preview
pixels and palette, frozen actors and terrain, and return to live play.
The fixture tests presentation and navigation. It does not measure whether
a player can earn each discovery.

## Earlier release evidence

Release 3 used a different index. Its ROM SHA-256 was
`b348cf4d628aee1abb9b71d8885a9f04094332c5252490ff2dd8f8e7cd0bf1b8`.
The earlier native catalogue probe passed 227 checks across 139 items and
84 enemies. The separate mobility review passed 32 input and profile checks,
including JRN1 migration, a hazard death, saving and a cold Continue that
preserved gilt, fusion, cache completion, prior discoveries and settings.
