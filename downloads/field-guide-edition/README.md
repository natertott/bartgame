# BARTGAME · Field Guide Edition

[Get the complete Field Guide Edition](bartgame-field-guide-edition.zip) or [download the standalone GBA ROM](bartgame-field-guide.gba). Open the ROM in mGBA to play.

| In the box | Download |
| --- | --- |
| Game | [BARTGAME for Game Boy Advance](bartgame-field-guide.gba) |
| Instruction booklet | [44-page illustrated PDF](bartgame-instruction-booklet.pdf) |
| Front cover | [Full-size PNG](bartgame-cover.png) |
| Gameplay trailer | [720p MP4 with game audio](../../art-review/field-guide-release/gameplay-trailer.mp4) |
| Screenshots | [Gallery and individual 240×160 frames](../../art-review/field-guide-release/README.md) |
| Release verification | [Test results](verification.json) · [File checksums](SHA256SUMS.txt) |

Bloom begins in the Drain with a sword on **B** and a shield on **L**. Hold a direction and press **R** to roll. Use **A** to speak to the keepers, then take the left ladder into the Blighted Forest or the right ladder into The Curdled Cream. At the north-bank Trophy Case, **Start → Save expedition** keeps an unfinished run for Continue.

The booklet has a linked contents page, a controller diagram, techniques for combat and traversal, all three endings, the keepers and traders, illustrated records of all 127 current items and 84 creatures, the sixteen card designs, and a milestone checklist. The ZIP contains the ROM, booklet, cover, trailer, native screenshots and file hashes.

## What changed on the cartridge

- Bloom's walk speed rose from 1.25 to 1.5 pixels per update. A late sword or roll press carries into the next action. The Bellflower aims down a clear lane, and the Quill Moth folds its wings before a dive.
- The flower head and feet read across facings, poses and damage frames. The main Forest enemies have new telegraphs. Regional foes have individual material palettes and distinctive features such as the three wizard hoods. Cream tops catch a warm light above cool cliff faces. The Drain uses wet blue masonry and brass.
- Focused Forest generation reduces mandatory backtracking while leaving more optional rooms. The opening has four confirmations. Brief arrows show actual exits and the Wizard can read the live seal objective. A completed courier delivery pays immediately.
- Menu focus has a solid field, a bright outline and a consistent position. The Pack shows the selected tool on a plinth and Options previews the chosen style with the Peddler. Retired item records appear only for profiles that already discovered them.
- Upgraded bags and quivers retain their capacity at shops, pickups and caches. The Peddler honors the displayed discounted price and keeps your gilt when your pack is full. If you leave the Heart's clearing before taking the Grail, it is there when you return.

## Build and verification

The cartridge was built twice from `1efb7dacbfd656184cdd51e79406ecc036369ac5`. Both builds produced SHA-256 `ced159c67876b99a7cc728b4896b24040777d23cc7d381ec2c6a6b8b683b86e0`. The [verification report](verification.json) lists 806 passing mGBA assertions across the regional objectives, combat, cards, maps, shops and saves. Selected encounters use seeded starts or staged approach positions. The [capture record](../../art-review/field-guide-release/capture-provenance.json) identifies the inputs and setup used for the trailer and screenshots.
