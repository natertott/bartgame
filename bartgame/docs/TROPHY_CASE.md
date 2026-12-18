# The Drain Trophy Case

Face the cabinet on the north bank and press **A**. Its four tabs record
milestones, item discoveries, creature encounters and Trading Cards. Locked
milestones explain the goal. Undiscovered items, creatures and cards share a
sealed case that keeps their names and artwork hidden.

| Input | Browse | Inspect |
| --- | --- | --- |
| Up / Down | Move one row | Scroll longer notes |
| Left / Right | Jump five rows | Previous / next exhibit |
| L / R | Previous / next tab | Switch tab and return to its index |
| A | Inspect the highlighted exhibit | |
| B | Return to the Drain | Return to the highlighted row |
| Select | Toggle All entries / Found only | |
| Start | Open Run Options | |

Under **Run Options**, **Save expedition** writes the current gear and route to the cartridge. **Continue** resumes that journey in the Drain. The case remembers discoveries across expeditions.

## Item discoveries

**All profiles have 80 item exhibits.** Finding any version of an item opens
its shared page. A ten-arrow bundle and a loose arrow both count toward the
same discovery. Bloom still receives the amount shown on the pickup.

The Forest Map, Forest Astrolabe, Cream Map and Cream Astrolabe each
have a page. Find them in separate chests in the region they describe.
An old map or compass discovery counts toward the matching Forest page.

### Adding a region

Every explorable region has two local discoveries. The Drain is a hub.
Interiors and trials belong to their parent region. An Astrolabe can be
found first and marks features in rooms the player already knows.

1. Append the region to `REGIONAL_TOOL_PAIRS` in `src/area_tools.h`.
   Keep existing slots in save order. The Forest retains its original
   flags. The next eight pairs use two bytes in the run save, one for
   Maps and one for Astrolabes. The Pack and Satchel read this table.
2. Append the Map and Astrolabe IDs together before `JI_COUNT` and add
   their entries to `sRegionalItems`. Give each a regional name and
   acquisition text in `tools/player_item_catalog.py`. Regenerate the
   catalog and append the two records to the review sheet. Journal IDs
   from 160 onward use reserved space after the creature records.
3. Give each tool a distinct, reachable chest in the area's generator
   and fallback layout. Call `area_tool_collect` from those chests only.
   Keep the pair out of shared rewards and vendors. Use `area_tool_owned`
   with the atlas's region for outlines and markers.
4. Test both discovery orders, independent regional effects, and a save
   and reload in `tools/regional_tools_native.py`. The host check
   `python3 tools/regional_capacity_host.py` exercises the journal with
   all nine planned pairs.

The **Four Seals** and **Golden Fusion** pages show a piece Bloom has found.
Finding the first piece in each set adds one discovery. The contract and statue gate
still require their individual pieces. Check the pause menu for current
gear, bottle contents and quest items.

Old discoveries unlock the corresponding shared pages. Retired rewards stay
out of the index and progress total, even on an older save. See the
[item catalogue](items/PLAYER_ITEM_CATALOG.md) for every page, variant and
retired record.

## Reference study

| Reference | Observed interface | BARTGAME application |
| --- | --- | --- |
| *Super Smash Bros. Brawl* | The Trophy Gallery offers a collection list with pictures and series grouping, then individual trophy views with descriptions. The Challenges screen uses closed windows and gives conditions for adjacent rewards. | Give the browse screen a preview beside the rows, open a separate full-notes view, and distinguish a known milestone objective from a sealed discovery. [Trophy Gallery](https://www.smashbros.com/wii/en_us/gamemode/various/various05.html) · [Challenges](https://www.smashbros.com/wii/en_us/gamemode/various/various22.html) |
| *Metroid Prime* | The GameCube manual shows the inventory and Log Book as adjacent screens, uses shoulder buttons to change screens and A to access data. The *Trilogy* manual shows information types leading to a list and an explanation. | Put category buttons on L/R and reserve A for the individual exhibit. Keep the category, focus and counts visible while browsing. [GameCube manual, pp. 24–25](https://csassets.nintendo.com/noaext/image/private/t_KA_PDF/GCN_Metroid_Prime?_a=DATC1RAAZAA0) · [Trilogy manual, Logbook](https://csassets.nintendo.com/noaext/image/private/t_KA_PDF/Wii_Metroid_Prime_Trilogy?_a=DATC1RAAZAA0) |
| *Super Smash Bros. for Wii U* | The manual assigns the Control Pad or stick to menu movement, A to select and B to cancel. | Keep the D-pad for movement and A/B for inspect and back at the physical case. [Electronic manual, Navigating Menus](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/wii_u_6/super_smash_bros__for_wii_u/ElectronicManual_WiiU_SuperSmashBrosForWiiU_EN.pdf) |
| *Kirby and the Forgotten Land* | The developers describe collectible figures that reward play with short descriptions of the world, characters and items. | The case displays BARTGAME's own sprites and card illustrations with useful combat facts, unlock conditions or short lore. [Nintendo developer interview, chapter 4](https://www.nintendo.com/en-gb/News/2022/March/Ask-the-Developer-Vol-4-Kirby-and-the-Forgotten-Land-2187039.html) |

The original 240×160 backdrop uses oxidized wood, wine-dark fabric and worn
brass. A gold pointer and a quiet row highlight show focus. An illuminated
plinth carries the current exhibit, with more space for text in inspection.
The browser keeps the selected entry on a five-row page. Inspection keeps
that selection on return and allows longer descriptions to scroll. Run
Options is a secondary action in the index, and B backs out to the case.

## Records and saves

The case records 14 milestones from gameplay, including the Grail, summit and
Four Seals endings, all four trades, the Golden Rope victory, and completing the
card collection. Rank and challenge qualifications use the actual profile
requirements. Items and creatures read the existing discovery journal. Cards
stay discovered after a trade or a new run, while inspection shows how many
copies Bloom currently holds.

The Trophy Case reads the existing profile and journal records. Prior saves
can recover held cards and cards proven by completed trades. Older generic
wins still count toward rank and First Victory. Route-specific trophies are
earned when the game records that route. If a prior save contains an unclaimed
paid bed reward, Continue places it in Bloom's satchel.

The Billious Peddler and the Wizard retain their places. The Forest and Cream
ladders still work, and regional traders stay in their respective areas.

[Native mGBA views and release verification](https://github.com/natertott/bartgame/blob/b6ca1120432adecd80692e108bf6153d2fe21006/art-review/trophy-case/README.md)
