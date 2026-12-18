# Player items and Trophy Case discoveries

**80 item pages** appear on both fresh and returning profiles. Bloom starts with Sword, Bark Shield and Drain Cap.

[CSV](PLAYER_ITEM_CATALOG.csv) · [JSON with source hashes](PLAYER_ITEM_CATALOG.json) · [Review list](ITEM_REVIEW.csv)

| Count | What it means |
|---:|---|
|148|Saved IDs, including 24 original records, 118 legacy slots, four gold halves and 2 additional regional tools.|
|80|Pages in the unfiltered item index.|
|37|IDs grouped under another page, including the hidden lit-lamp state.|
|27|Retired IDs, including 25 historical records and two hidden helpers.|
|4|Reserved values, including the empty slot.|

Each region has its own Map and Astrolabe. Open their separate chests in that region. The Map reveals rooms and the Astrolabe adds markers. Each tool works only in its own region.

Look for the Forest Map early in the woods and the Forest Astrolabe farther from the entrance. In Curdled Cream, try the lower part of the climb for the Map and the first gate for the Astrolabe. Exact rooms vary with the seed. See the [Forest placement](../../src/world.c#L210) and [Cream placement](../../src/cream_world.c#L470) rules.

The journal keeps the original save IDs. Finding any variant reveals its shared page. A page records discovery across runs. To check equipment, bottle contents, ammunition or quest progress in this run, use the pause menu.

## Item index

The first column matches the full Trophy Case order, starting at 1. The ID is the permanent save number. The [variant table](#shared-pages) lists additional ways to discover these pages. For Four Seals and Golden Fusion the item in parentheses is the first piece in save order. Any piece reveals its page.

|#|ID|Page|Use or effect|Where to find it|
|---:|---:|---|---|---|
|1|0|[Sword](../../src/journal.c#L56)|Equip on A, B or L. Cut bushes and bat seeds back. Red and Blue upgrades raise spin damage to 6 and 8 HP.|New-run starting equipment. [src/player.c](../../src/player.c#L102)|
|2|1|[Bark Shield](../../src/journal.c#L57)|Equip on A, B or L. Hold it toward a threat. Blocks frontal bites and seeds. Your back stays exposed.|New-run starting equipment. [src/player.c](../../src/player.c#L102)|
|3|3|[Blightseeds](../../src/journal.c#L59)|Uses seeds. Tap to drop. Hold two seconds to throw four tiles. Cracks walls. Deals 8 HP to foes and spares you.|Forest seed trial, Cream trial 1, or eligible reward pool. [src/game.c](../../src/game.c#L372)|
|4|4|[Grail Lamp](../../src/journal.c#L60)|Equip on A, B or L. Burns webs and thorns; lights censers. Fire strips mummy wrappings and harms susceptible creatures.|Forest flame trial, Cream trial 2, or eligible reward pool. [src/game.c](../../src/game.c#L372)|
|5|5|[Petal Cloak](../../src/journal.c#L61)|Equip on A, B or L. Use while moving to leap a gap. Land on safe ground beyond the hole.|Forest petal trial, Cream trial 3, or eligible reward pool. [src/game.c](../../src/game.c#L372)|
|6|6|[Root Gauntlet](../../src/journal.c#L62)|Passive strength. Press R to lift boulders or pull heavy levers. Push heavy blocks without a copy.|Forest gauntlet chest, Cream chest or eligible regional reward. [src/game.c](../../src/game.c#L440)|
|7|7|[Thorn Bow](../../src/journal.c#L63)|Uses arrows. Fires along your facing. Each arrow costs one shot and deals 2 enemy HP.|Forest bow chest, Cream chest or eligible regional reward. [src/game.c](../../src/game.c#L419)|
|8|8|[Drain Cap](../../src/journal.c#L64)|Equip on A, B or L. Equip and use it to return to the Drain. The way home waits beneath your feet.|In the pack at the start of every new run. [src/player.c](../../src/player.c#L113)|
|9|9|[Forest Map](../../src/journal.c#L65)|Passive map information. Reveals every room of the Blighted Forest. Look for its Astrolabe to see treasures.|Open the dedicated map chest in the Blighted Forest. [src/game.c](../../src/game.c#L426)|
|10|10|[Forest Astrolabe](../../src/journal.c#L66)|Passive map information. Marks chests, the Heart and barriers in known rooms of the Blighted Forest.|Open the dedicated astrolabe chest in the Blighted Forest. [src/game.c](../../src/game.c#L430)|
|11|11|[The Relic](../../src/journal.c#L67)|Quest possession. A precious thing from another chamber. Return it to the Weeping Nun.|Recover it in the Forest and return it to the Weeping Nun. [src/objects.c](../../src/objects.c#L320)|
|12|12|[Piece of Heart](../../src/journal.c#L68)|Health progression. Four quarters grow one whole heart. A little life is still worth finding.|Chests, mystery rooms, NPC quests, exchange or reward pool. [src/game.c](../../src/game.c#L402)|
|13|13|[Heart Container](../../src/journal.c#L69)|Health progression. Adds one heart to maximum health. One whole player heart holds 8 HP.|Forest chest, Nun quest or eligible regional reward. [src/game.c](../../src/game.c#L434)|
|14|14|[Small Key](../../src/journal.c#L70)|Consumable key counter. Walk into a locked door to spend one key. A large keyhole shows its purpose.|Key chests, quest drops and loose key pickups. [src/game.c](../../src/game.c#L394)|
|15|15|[Heart](../../src/journal.c#L71)|Immediate healing pickup. A loose heart restores 8 HP: one whole player heart. Gather it by touch or sword.|Ordinary enemy/cleared-object drop rolls. [src/objects.c](../../src/objects.c#L342)|
|16|16|[Gilt](../../src/journal.c#L72)|Currency counter. Find 1, 10, 20, 50, 100 or 200 gilt. Carry up to 999. Spend it at the frog's market.|Ordinary enemy/cleared-object drop rolls. [src/objects.c](../../src/objects.c#L342)|
|17|18|[Blightseed Refill](../../src/journal.c#L74)|Ammunition pickup. Drops refill 3 seeds. The Peddler sells 5 for 25 gilt. You need a seed bag.|Ordinary drop rolls after Bombs are owned. [src/objects.c](../../src/objects.c#L313)|
|18|19|[Arrow](../../src/journal.c#L75)|Ammunition pickup. Collect 1, 5 or 10 shots for the Thorn Bow. Upgrade your quiver to carry more.|Ordinary drop rolls after the Thorn Bow is owned. [src/objects.c](../../src/objects.c#L327)|
|19|22|[The Grail](../../src/journal.c#L78)|Run-ending objective. The Heart releases this when it falls. Claim the Grail to finish the journey.|Collect it from the defeated Forest Blight Heart to win. [src/objects.c](../../src/objects.c#L326)|
|20|23|[Healing Petal](../../src/journal.c#L79)|Immediate healing purchase. The frog's preserved snack restores two hearts.|Buy from the Billious Peddler for 10 gilt. Heals 16 HP, or two hearts. [src/npc.c](../../src/npc.c#L460)|
|21|30|[Fourfold Sword](../../src/legacy_items_metadata.inc#L9)|Equip on A, B or L. Sets sword level 4 and enables split-pad charging for up to three companions. They copy real attacks and activate clone mechanisms.|Eligible regional event/quest/cache rewards (pool tier 2). Requires Blue Sword in the random pool. Also awarded for completing Four Seals. [src/handoff_events.c](../../src/handoff_events.c#L211)|
|22|32|[Remote Blightseeds](../../src/legacy_items_metadata.inc#L11)|Equip on A, B or L. Hold for up to two seconds to throw four tiles. Press again to detonate. Your blasts cannot hurt you.|Eligible regional event/quest/cache rewards (pool tier 1). Bombs owned. [src/handoff_events.c](../../src/handoff_events.c#L205)|
|23|34|[Light Arrow](../../src/legacy_items_metadata.inc#L13)|Equip on A, B or L. A swift, luminous arrow pierces enemies. Shares your ordinary arrow supply.|Eligible regional event/quest/cache rewards (pool tier 2). Thorn Bow owned. [src/handoff_events.c](../../src/handoff_events.c#L220)|
|24|35|[Boomerang](../../src/legacy_items_metadata.inc#L14)|Equip on A, B or L. Stun foes, hit switches and fetch pickups. The Magic upgrade adds a longer, steerable throw.|Eligible regional event/quest/cache rewards (pool tier 0). Also Cream chests and the Billious Peddler card trade. [src/handoff_events.c](../../src/handoff_events.c#L202)|
|25|38|[Mirror Shield](../../src/legacy_items_metadata.inc#L17)|Equip on A, B or L. A polished front reflects hostile shots, including beams that a wooden shield cannot turn.|Eligible regional event/quest/cache rewards (pool tier 2). [src/handoff_events.c](../../src/handoff_events.c#L219)|
|26|41|[Gust Jar](../../src/legacy_items_metadata.inc#L20)|Equip on A, B or L. Hold to vacuum dust, webs and loose things. Release a longer charge for a stronger gust.|Eligible regional event/quest/cache rewards (pool tier 1). Also Cream chests. [src/handoff_events.c](../../src/handoff_events.c#L207)|
|27|42|[Cane of Pacci](../../src/legacy_items_metadata.inc#L21)|Equip on A, B or L. A turning spell flips susceptible enemies and wakes spring holes.|Eligible regional event/quest/cache rewards (pool tier 2). Also Cream trial 3, together with the cloak. [src/handoff_events.c](../../src/handoff_events.c#L253)|
|28|43|[Mole Mitts](../../src/legacy_items_metadata.inc#L22)|Equip on A, B or L. Hold beside soft soil or a diggable wall to tunnel. Hard stone stays closed.|Eligible regional event/quest/cache rewards (pool tier 1). Also Cream chests. [src/handoff_events.c](../../src/handoff_events.c#L250)|
|29|45|[Pegasus Boots](../../src/legacy_items_metadata.inc#L24)|Equip on A, B or L. Hold to build speed, then dash. Cross sinking ground and shatter weakened walls.|Eligible regional event/quest/cache rewards (pool tier 1). Also Cream chests. [src/handoff_events.c](../../src/handoff_events.c#L248)|
|30|46|[Fire Rod](../../src/legacy_items_metadata.inc#L25)|Equip on A, B or L. Sends a fireball ahead. Lights torches, burns brush and melts marked ice.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L208)|
|31|52|[Glass Bottle](../../src/legacy_items_metadata.inc#L31)|Equip on A, B or L. An empty vessel. Further awards add the next of four vessels. Equip to catch or drink.|Eligible regional event/quest/cache rewards (pool tier 0/1). [src/handoff_events.c](../../src/handoff_events.c#L194)|
|32|58|[Fresh Milk](../../src/legacy_items_metadata.inc#L37)|Use through a bottle. Drink half to recover five hearts. A second half remains for later.|Eligible regional event/quest/cache rewards (pool tier 0). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L186)|
|33|60|[Red Potion](../../src/legacy_items_metadata.inc#L39)|Use through a bottle. Drink to restore all hearts, leaving the bottle empty.|Eligible regional event/quest/cache rewards (pool tier 1). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L196)|
|34|62|[Bottled Water](../../src/legacy_items_metadata.inc#L41)|Use through a bottle. Fill a vessel from water, then pour it on marked sprouts/features. Filling also records this discovery.|Fill an equipped empty bottle beside water or in the shallows. [src/legacy_items.c](../../src/legacy_items.c#L586)|
|35|63|[Mineral Water](../../src/legacy_items_metadata.inc#L42)|Use through a bottle. Pour warm mineral water to melt marked frost or feed a mineral sprout.|Eligible regional event/quest/cache rewards (pool tier 0). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L187)|
|36|64|[Bottled Fairy](../../src/legacy_items_metadata.inc#L43)|Use through a bottle. A bottled fairy restores health when released, or rescues a fallen Bloom.|Eligible regional event/quest/cache rewards (pool tier 2). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L199)|
|37|65|[Red Picolyte](../../src/legacy_items_metadata.inc#L44)|Use through a bottle. Drink to improve your odds of finding hearts for about 30 seconds.|Eligible regional event/quest/cache rewards (pool tier 0). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L188)|
|38|66|[Orange Picolyte](../../src/legacy_items_metadata.inc#L45)|Use through a bottle. Drink to improve your odds of finding gilt and hearts for about 30 seconds.|Eligible regional event/quest/cache rewards (pool tier 0). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L189)|
|39|67|[Yellow Picolyte](../../src/legacy_items_metadata.inc#L46)|Use through a bottle. Drink to improve your odds of finding gilt for about 30 seconds.|Eligible regional event/quest/cache rewards (pool tier 0). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L190)|
|40|68|[Green Picolyte](../../src/legacy_items_metadata.inc#L47)|Use through a bottle. Drink for more hearts, gilt, large purses and cards for about 30 seconds.|Eligible regional event/quest/cache rewards (pool tier 0). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L191)|
|41|69|[Blue Picolyte](../../src/legacy_items_metadata.inc#L48)|Use through a bottle. Drink to improve your odds of finding Trading Cards for about 30 seconds.|Eligible regional event/quest/cache rewards (pool tier 0). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L192)|
|42|70|[White Picolyte](../../src/legacy_items_metadata.inc#L49)|Use through a bottle. Drink to find more large gilt purses for about 30 seconds.|Eligible regional event/quest/cache rewards (pool tier 0). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L193)|
|43|71|[Charm Nayru](../../src/legacy_items_metadata.inc#L50)|Use through a bottle. Award fills an empty vessel. Drink to activate run-long incoming-damage/4, rounded with a minimum of 1.|Eligible regional event/quest/cache rewards (pool tier 2). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L233)|
|44|72|[Charm Farore](../../src/legacy_items_metadata.inc#L51)|Use through a bottle. Award fills an empty vessel. Drink to activate half incoming damage and 1.5× outgoing damage for the run.|Eligible regional event/quest/cache rewards (pool tier 2). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L234)|
|45|73|[Charm Din](../../src/legacy_items_metadata.inc#L52)|Use through a bottle. Award fills an empty vessel. Drink to activate double outgoing damage for the run.|Eligible regional event/quest/cache rewards (pool tier 2). Needs an empty owned vessel. [src/handoff_events.c](../../src/handoff_events.c#L235)|
|46|76|[Keen Edge](../../src/legacy_items_metadata.inc#L55)|No equipment needed. A run-long blessing: outgoing hits gain one damage.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L246)|
|47|77|[Broken Bargain](../../src/legacy_items_metadata.inc#L56)|No equipment needed. Supplies cost a quarter less, rounded down. No price exceeds 50 gilt.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L245)|
|48|79|[Farm Key](../../src/legacy_items_metadata.inc#L58)|No equipment needed. A trade keepsake. The matching quest gate recognizes this key.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L212)|
|49|81|[Ember Scripture](../../src/legacy_items_metadata.inc#L60)|No equipment needed. A run-long blessing: immunity to burning.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L239)|
|50|82|[Rime Scripture](../../src/legacy_items_metadata.inc#L61)|No equipment needed. A run-long blessing: immunity to freezing.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L240)|
|51|83|[Storm Scripture](../../src/legacy_items_metadata.inc#L62)|No equipment needed. A run-long blessing: immunity to electric shock.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L241)|
|52|84|[Graveyard Key](../../src/legacy_items_metadata.inc#L63)|No equipment needed. A trade keepsake. The matching quest gate recognizes this key.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L213)|
|53|85|[Gilt Trophy](../../src/legacy_items_metadata.inc#L64)|No equipment needed. A run-long blessing: defeated enemies drop gilt more often.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L242)|
|54|86|[Merciful Medal](../../src/legacy_items_metadata.inc#L65)|No equipment needed. A run-long blessing: defeated enemies drop hearts more often.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L244)|
|55|88|[Four Seals](../../src/journal.c#L391) ([Earth Element](../../src/legacy_items_metadata.inc#L67))|Earn all four proofs to finish the Four-Seal contract.|Collect the final reward from the Four-Seal contract. [src/handoff_events.c](../../src/handoff_events.c#L1174)|
|56|92|[Grip Bracelet](../../src/legacy_items_metadata.inc#L71)|No equipment needed. Lets Bloom grip marked rock faces in The Curdled Cream.|Eligible regional event/quest/cache rewards (pool tier 2). Also granted on first Cream entry. [src/handoff_events.c](../../src/handoff_events.c#L254)|
|57|94|[Flippers](../../src/legacy_items_metadata.inc#L73)|No equipment needed. Swim in deep water rather than drown. Press A while swimming to dive briefly.|Eligible regional event/quest/cache rewards (pool tier 1). Also Cream chests. [src/handoff_events.c](../../src/handoff_events.c#L251)|
|58|96|[Spin Attack](../../src/legacy_items_metadata.inc#L75)|Learned passive action. Hold the sword button through the swing to charge. Release for a circular slash.|Eligible regional event/quest/cache rewards (pool tier 0). [src/handoff_events.c](../../src/handoff_events.c#L221)|
|59|97|[Roll Attack](../../src/legacy_items_metadata.inc#L76)|Learned passive action. Time a sword press during a roll to thrust forward.|Eligible regional event/quest/cache rewards (pool tier 0). [src/handoff_events.c](../../src/handoff_events.c#L223)|
|60|99|[Rock Breaker](../../src/legacy_items_metadata.inc#L78)|Learned passive action. Your sword can now break small stones and pots it hits.|Eligible regional event/quest/cache rewards (pool tier 0). [src/handoff_events.c](../../src/handoff_events.c#L222)|
|61|100|[Sword Beam](../../src/legacy_items_metadata.inc#L79)|Learned passive action. Swing at full health to fire a beam. Enduring Blade lets you fire at any health.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L224)|
|62|101|[Great Spin](../../src/legacy_items_metadata.inc#L80)|Learned passive action. A charged spin reaches farther around you. Requires Spin Attack.|Eligible regional event/quest/cache rewards (pool tier 2). Spin Attack learned. [src/handoff_events.c](../../src/handoff_events.c#L226)|
|63|102|[Down Thrust](../../src/legacy_items_metadata.inc#L81)|Learned passive action. Hold the sword while falling from a cape jump to strike down.|Eligible regional event/quest/cache rewards (pool tier 2). Petal Cloak owned. [src/handoff_events.c](../../src/handoff_events.c#L225)|
|64|106|[Big Key](../../src/legacy_items_metadata.inc#L85)|No equipment needed. A ceremonial key. It opens a matching large-key gate without replacing ordinary keys.|Physical pickup in a generated regional mechanism interior, pattern 1. [src/handoff_objects.c](../../src/handoff_objects.c#L377)|
|65|115|[Collector's Nut](../../src/legacy_items_metadata.inc#L94)|No equipment needed. Defeated enemies drop trading cards more often for the rest of this run.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L243)|
|66|120|[Fairy](../../src/legacy_items_metadata.inc#L99)|No equipment needed. Restores four hearts, or can be caught in an empty bottle.|Catch one in a bottle at a fairy well or after defeating a Spark. [src/legacy_enemies.c](../../src/legacy_enemies.c#L1166)|
|67|125|[Large Bomb Bag](../../src/legacy_items_metadata.inc#L104)|No equipment needed. Upgrade the bag three times: 50, 70, then 99 blightseeds.|Eligible regional event/quest/cache rewards (pool tier 0). Bombs owned and bag below upgrade 3. [src/handoff_events.c](../../src/handoff_events.c#L203)|
|68|126|[Large Quiver](../../src/legacy_items_metadata.inc#L105)|No equipment needed. Upgrade the quiver three times: 65, 80, then 99 arrows.|Eligible regional event/quest/cache rewards (pool tier 0). Thorn Bow owned and quiver below upgrade 3. [src/handoff_events.c](../../src/handoff_events.c#L204)|
|69|128|[Heavy Brioche](../../src/legacy_items_metadata.inc#L107)|No equipment needed. A run-long blessing: sword knockback is doubled.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L236)|
|70|129|[Fleet Croissant](../../src/legacy_items_metadata.inc#L108)|No equipment needed. A run-long blessing: walking speed increases by half.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L237)|
|71|131|[Steadfast Cake](../../src/legacy_items_metadata.inc#L110)|No equipment needed. A run-long blessing: enemy hits cannot knock Bloom back.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L238)|
|72|136|[Arrow Butterfly](../../src/legacy_items_metadata.inc#L115)|No equipment needed. Cuts ordinary bow recovery from 16 to 8 ticks.|Eligible regional event/quest/cache rewards (pool tier 0). Thorn Bow owned. [src/handoff_events.c](../../src/handoff_events.c#L230)|
|73|137|[Dig Butterfly](../../src/legacy_items_metadata.inc#L116)|No equipment needed. A blessing that speeds the Mole Mitts and reveals richer buried rewards.|Eligible regional event/quest/cache rewards (pool tier 0). Mole Mitts owned. [src/handoff_events.c](../../src/handoff_events.c#L231)|
|74|138|[Swim Butterfly](../../src/legacy_items_metadata.inc#L117)|No equipment needed. A blessing that increases swimming speed.|Eligible regional event/quest/cache rewards (pool tier 0). Flippers owned. [src/handoff_events.c](../../src/handoff_events.c#L232)|
|75|139|[Fast Spin](../../src/legacy_items_metadata.inc#L118)|Learned passive action. Lowers spin-charge threshold from 80 to 40 ticks.|Eligible regional event/quest/cache rewards (pool tier 2). Spin Attack learned. [src/handoff_events.c](../../src/handoff_events.c#L227)|
|76|140|[Fast Split](../../src/legacy_items_metadata.inc#L119)|Learned passive action. Lowers clone split-pad charge threshold from 80 to 40 ticks. Requires Fourfold Sword to produce companions.|Eligible regional event/quest/cache rewards (pool tier 2). Requires Spin Attack and the Fourfold Sword. [src/handoff_events.c](../../src/handoff_events.c#L228)|
|77|141|[Long Spin](../../src/legacy_items_metadata.inc#L120)|Learned passive action. Doubles charged spin duration from 34 to 68 ticks after learning Spin Attack.|Eligible regional event/quest/cache rewards (pool tier 2). Requires Spin Attack. [src/handoff_events.c](../../src/handoff_events.c#L229)|
|78|142|[Golden Fusion](../../src/journal.c#L392) ([Flow Gold Half](../../src/journal.c#L104))|Use Flow at a gate. Bring the other three pieces to the statue seal.|Eligible tier 1 regional rewards for the optional gold seals. [src/handoff_events.c](../../src/handoff_events.c#L214)|
|79|146|[Cream Map](../../src/journal.c#L84)|Passive map information. Reveals every terrace in Curdled Cream. Its Astrolabe marks treasures and trials.|Open the dedicated map chest in the Curdled Cream. [src/cream_runtime.c](../../src/cream_runtime.c#L388)|
|80|147|[Cream Astrolabe](../../src/journal.c#L85)|Passive map information. Marks chests, trials and the summit on known terraces of Curdled Cream.|Open the dedicated astrolabe chest in the Curdled Cream. [src/cream_runtime.c](../../src/cream_runtime.c#L388)|

## Shared pages

These variants share discoveries. Old map and compass IDs point to the Forest tools. Upgrades, doses, bundle sizes, gold pieces and contract steps still matter individually. The lit-lamp helper appears under internal slots below.

|Page|ID|Variant|Effect|How to obtain it|
|---|---:|---|---|---|
|1 · Sword|25|[Sword](../../src/legacy_items_metadata.inc#L4)|A hopeful edge. Cuts brush, strikes enemies and turns marked switches.|Starting equipment linked to Sword ownership. [src/player.c](../../src/player.c#L102)|
|1 · Sword|27|[Red Sword](../../src/legacy_items_metadata.inc#L6)|Sets sword level to at least 2. Charged spin damage becomes 6. Ordinary sword cuts retain their base damage before other blessings.|Eligible regional event/quest/cache rewards (pool tier 1). [src/handoff_events.c](../../src/handoff_events.c#L209)|
|1 · Sword|28|[Blue Sword](../../src/legacy_items_metadata.inc#L7)|Sets sword level to at least 3. Charged spin damage becomes 8. Ordinary sword cuts retain their base damage before other blessings.|Eligible regional event/quest/cache rewards (pool tier 2). Red Sword owned. [src/handoff_events.c](../../src/handoff_events.c#L210)|
|2 · Bark Shield|37|[Bark Shield](../../src/legacy_items_metadata.inc#L16)|Hold to block bites and ordinary shots coming from the front.|Starting equipment linked to Bark Shield ownership. [src/player.c](../../src/player.c#L102)|
|3 · Blightseeds|31|[Blightseeds](../../src/legacy_items_metadata.inc#L10)|Tap to drop. Hold for two seconds to throw four tiles. Bursts on impact. Your blasts cannot hurt you.|Eligible regional event/quest/cache rewards (pool tier 0). Also the Forest seed trial and Cream trial 1. [src/handoff_events.c](../../src/handoff_events.c#L201)|
|4 · Grail Lamp|39|[Grail Lamp](../../src/legacy_items_metadata.inc#L18)|Burns webs and thorns; lights torches. Its flame also answers fire-vulnerable foes.|Eligible regional event/quest/cache rewards (pool tier 1). Also the Forest flame trial and Cream trial 2. [src/handoff_events.c](../../src/handoff_events.c#L252)|
|5 · Petal Cloak|44|[Petal Cloak](../../src/legacy_items_metadata.inc#L23)|A petal catches the air. Leap over gaps and water to reach safe ground.|Eligible regional event/quest/cache rewards (pool tier 1). Also the Forest petal trial and Cream trial 3. [src/handoff_events.c](../../src/handoff_events.c#L249)|
|6 · Root Gauntlet|93|[Root Gauntlet](../../src/legacy_items_metadata.inc#L72)|A passive strength. Lift heavy boulders and push heavy puzzle blocks without clones.|Eligible regional event/quest/cache rewards (pool tier 2). Also original Root Gauntlet chests and Cream chests. [src/handoff_events.c](../../src/handoff_events.c#L255)|
|7 · Thorn Bow|33|[Thorn Bow](../../src/legacy_items_metadata.inc#L12)|Fires a thorn arrow in the direction you face. Each shot costs one arrow.|Eligible regional event/quest/cache rewards (pool tier 0). Also Forest bow chests and Cream chests. [src/handoff_events.c](../../src/handoff_events.c#L200)|
|9 · Forest Map|95|[Forest Map](../../src/legacy_items_metadata.inc#L74)|Reveals the rooms of the Blighted Forest.|Earlier map discoveries share the Forest Map page. Only a Forest chest grants the map. [src/game.c](../../src/game.c#L426)|
|10 · Forest Astrolabe|105|[Forest Astrolabe](../../src/legacy_items_metadata.inc#L84)|Marks Forest chests, the Heart and barriers.|Earlier compass discoveries share the Forest Astrolabe page. Only a Forest chest grants it. [src/game.c](../../src/game.c#L430)|
|12 · Piece of Heart|123|[Heart Piece](../../src/legacy_items_metadata.inc#L102)|Four quarters make a heart container.|Eligible regional event/quest/cache rewards (pool tier 0). Also original heart-piece rewards, quests, Cream chests and the Golden Rope card encounter. [src/handoff_events.c](../../src/handoff_events.c#L185)|
|13 · Heart Container|122|[Heart Container](../../src/legacy_items_metadata.inc#L101)|Adds one full heart to maximum health and restores health.|Eligible regional event/quest/cache rewards (pool tier 2). Also original Forest chest/quest rewards. [src/handoff_events.c](../../src/handoff_events.c#L198)|
|16 · Gilt|17|[Purse of Gilt](../../src/journal.c#L73)|A dropped purse holds 10 gilt. Larger chest rewards may hold more. Carry up to 999.|Ordinary drops, placed hoards, quests and gilt chest awards. [src/objects.c](../../src/objects.c#L312)|
|16 · Gilt|110|[20 Gilt](../../src/legacy_items_metadata.inc#L89)|A gilt reward worth 20; carrying capacity remains 999.|Regional mechanism or traversal reward. [src/handoff_mobility.c](../../src/handoff_mobility.c#L310)|
|16 · Gilt|111|[50 Gilt](../../src/legacy_items_metadata.inc#L90)|A gilt reward worth 50; carrying capacity remains 999.|Eligible regional event/quest/cache rewards (pool tier 0). [src/handoff_events.c](../../src/handoff_events.c#L184)|
|16 · Gilt|112|[100 Gilt](../../src/legacy_items_metadata.inc#L91)|A gilt reward worth 100; carrying capacity remains 999.|Eligible regional event/quest/cache rewards (pool tier 1). Also paid by the Moss Archivist and found in the cache their trade opens. [src/handoff_events.c](../../src/handoff_events.c#L195)|
|16 · Gilt|113|[200 Gilt](../../src/legacy_items_metadata.inc#L92)|A gilt reward worth 200; carrying capacity remains 999.|Eligible regional event/quest/cache rewards (pool tier 2). Also guaranteed on defeating the Golden Rope from a card trade. [src/handoff_events.c](../../src/handoff_events.c#L197)|
|17 · Blightseed Refill|117|[5 Blightseeds](../../src/legacy_items_metadata.inc#L96)|A refill of 5 blightseeds, up to your bag capacity.|Sold by the Billious Peddler in the Drain. [src/npc.c](../../src/npc.c#L464)|
|18 · Arrow|20|[5 Arrows](../../src/journal.c#L76)|A small tied bundle adds five shots. A larger quiver holds more.|Ordinary drop rolls after the Thorn Bow is owned. [src/objects.c](../../src/objects.c#L328)|
|18 · Arrow|21|[10 Arrows](../../src/journal.c#L77)|A full bundle adds ten shots. The frog sells these once you have a bow.|Drops after finding the bow. The Billious Peddler sells ten for 10 gilt. [src/npc.c](../../src/npc.c#L418)|
|18 · Arrow|118|[5 Arrows](../../src/legacy_items_metadata.inc#L97)|A refill of 5 arrows, up to your quiver capacity.|Emergency refill in regional mechanism interior pattern 10 when bow-owned and out of arrows. [src/handoff_objects.c](../../src/handoff_objects.c#L378)|
|18 · Arrow|134|[10 Arrows](../../src/legacy_items_metadata.inc#L113)|A refill of 10 arrows, up to your quiver capacity.|Sold by the Billious Peddler in the Drain. [src/npc.c](../../src/npc.c#L468)|
|24 · Boomerang|36|[Magic Boomerang](../../src/legacy_items_metadata.inc#L15)|A longer flight you can steer with the direction buttons. Returns with loose pickups.|Eligible regional event/quest/cache rewards (pool tier 2). Boomerang owned. [src/handoff_events.c](../../src/handoff_events.c#L218)|
|25 · Mirror Shield|2|[Mirror Shield](../../src/journal.c#L58)|The polished shield reflects hostile shots and beams.|Acquiring Mirror Shield changes the shield appearance. [src/legacy_items.c](../../src/legacy_items.c#L130)|
|31 · Glass Bottle|53|[Second Bottle](../../src/legacy_items_metadata.inc#L32)|The second vessel. Equip to catch water or a fairy, or drink stored contents.|Further Glass Bottle awards add the second vessel. [src/legacy_items.c](../../src/legacy_items.c#L242)|
|31 · Glass Bottle|54|[Third Bottle](../../src/legacy_items_metadata.inc#L33)|The third vessel. Equip to catch water or a fairy, or drink stored contents.|Further Glass Bottle awards add the third vessel. [src/legacy_items.c](../../src/legacy_items.c#L242)|
|31 · Glass Bottle|55|[Fourth Bottle](../../src/legacy_items_metadata.inc#L34)|The fourth vessel. Equip to catch water or a fairy, or drink stored contents.|Further Glass Bottle awards add the fourth vessel. [src/legacy_items.c](../../src/legacy_items.c#L242)|
|32 · Fresh Milk|59|[Fresh Milk](../../src/legacy_items_metadata.inc#L38)|Drink the second serving to recover 40 HP, or five hearts. Both uses share one Trophy Case entry.|Drink the first serving of Fresh Milk. [src/legacy_items.c](../../src/legacy_items.c#L604)|
|55 · Four Seals|89|[Fire Element](../../src/legacy_items_metadata.inc#L68)|One of four elemental proofs earned through the optional Four-Seal contract.|First completed step of the optional Four-Seal contract. [src/handoff_events.c](../../src/handoff_events.c#L1199)|
|55 · Four Seals|90|[Water Element](../../src/legacy_items_metadata.inc#L69)|One of four elemental proofs earned through the optional Four-Seal contract.|Second completed step of the optional Four-Seal contract. [src/handoff_events.c](../../src/handoff_events.c#L1199)|
|55 · Four Seals|91|[Wind Element](../../src/legacy_items_metadata.inc#L70)|One of four elemental proofs earned through the optional Four-Seal contract.|Third completed step of the optional Four-Seal contract. [src/handoff_events.c](../../src/handoff_events.c#L1199)|
|61 · Sword Beam|26|[Enduring Blade](../../src/legacy_items_metadata.inc#L5)|Allows the learned Sword Beam to fire at any health. The blessing leaves the sword level unchanged.|Eligible regional event/quest/cache rewards (pool tier 1). Requires Sword Beam. Available once per run. [src/handoff_events.c](../../src/handoff_events.c#L247)|
|78 · Golden Fusion|143|[Left Gold Half](../../src/journal.c#L104)|The left half of the golden statue seal. Bring left, middle and right halves together at the statue seal.|Eligible tier 1 regional rewards for the optional gold seals. [src/handoff_events.c](../../src/handoff_events.c#L215)|
|78 · Golden Fusion|144|[Middle Gold Half](../../src/journal.c#L104)|The middle half of the golden statue seal. All three statue halves are needed for the final cache.|Eligible tier 1 regional rewards for the optional gold seals. [src/handoff_events.c](../../src/handoff_events.c#L216)|
|78 · Golden Fusion|145|[Right Gold Half](../../src/journal.c#L104)|The right half of the golden statue seal. Fuse it with its left and middle companions at the annex.|Eligible tier 1 regional rewards for the optional gold seals. [src/handoff_events.c](../../src/handoff_events.c#L217)|

## Retired records

Older saves keep these discovery IDs. They no longer count toward completion. The game excludes retired rewards from new runs and removes their effects on Continue. An old bottle keeps its button assignment.

|ID|Historical name|Source token|Reason|
|---:|---|---|---|
|29|[Dull Edge](../../src/legacy_items_metadata.inc#L8)|`LI_UNUSED_SWORD`|Removed the penalty to outgoing damage.|
|47|[Home Ocarina](../../src/legacy_items_metadata.inc#L26)|`LI_OCARINA`|The starting Drain Cap returns Bloom to the Drain.|
|48|[Rot Orb](../../src/legacy_items_metadata.inc#L27)|`LI_ORB_GREEN`|Removed the periodic health drain.|
|49|[Blur Orb](../../src/legacy_items_metadata.inc#L28)|`LI_ORB_BLUE`|Removed the mosaic penalty that obscured the playfield.|
|50|[Dim Orb](../../src/legacy_items_metadata.inc#L29)|`LI_ORB_RED`|Removed the playfield dimming penalty.|
|56|[Empty Bottle](../../src/legacy_items_metadata.inc#L35)|`LI_BOTTLE_EMPTY`|Glass Bottle awards supply empty vessels.|
|57|[Butter Bottle](../../src/legacy_items_metadata.inc#L36)|`LI_BOTTLE_BUTTER`|An older bottle of butter becomes an empty vessel and keeps its assigned button.|
|61|[Blue Potion](../../src/legacy_items_metadata.inc#L40)|`LI_BOTTLE_BLUE_POTION`|An older Blue Potion becomes one serving of Fresh Milk with the same five-heart heal.|
|78|[Restless Morsel](../../src/legacy_items_metadata.inc#L57)|`LI_QST_DOGFOOD`|Removed the enemy movement speed penalty.|
|80|[Hasty Mushroom](../../src/legacy_items_metadata.inc#L59)|`LI_QST_MUSHROOM`|Removed the enemy firing speed penalty.|
|87|[Ward Shell](../../src/legacy_items_metadata.inc#L66)|`LI_SHELLS`|The single protective shell had no current source.|
|98|[Dash Attack](../../src/legacy_items_metadata.inc#L77)|`LI_SKILL_DASH_ATTACK`|Pegasus Boots still dash and break marked walls. Dashing no longer adds a sword hit.|
|103|[Peril Beam](../../src/legacy_items_metadata.inc#L82)|`LI_SKILL_PERIL_BEAM`|Low health alone no longer grants a beam. Enduring Blade still extends Sword Beam to any health.|
|104|[Area Map](../../src/legacy_items_metadata.inc#L83)|`LI_DUNGEON_MAP`|The Forest Map now reveals rooms in the Blighted Forest.|
|107|[Small Key](../../src/legacy_items_metadata.inc#L86)|`LI_SMALL_KEY`|Ordinary Small Key pickups and chests remain available.|
|108|[1 Gilt](../../src/legacy_items_metadata.inc#L87)|`LI_RUPEE1`|Gilt pickups provide this amount.|
|109|[5 Gilt](../../src/legacy_items_metadata.inc#L88)|`LI_RUPEE5`|This separate 5-gilt award had no current source.|
|116|[Shaped Half](../../src/legacy_items_metadata.inc#L95)|`LI_KINSTONE`|Trading cards replaced ordinary shaped halves. Gold seals still use their own pieces.|
|119|[Heart](../../src/legacy_items_metadata.inc#L98)|`LI_HEART`|Ordinary Heart pickups still provide healing.|
|121|[Lucky Shells](../../src/legacy_items_metadata.inc#L100)|`LI_SHELLS30`|Saved shell counts remain intact. They no longer improve reward tiers or gilt drops.|
|127|[Half Pouch](../../src/legacy_items_metadata.inc#L106)|`LI_KINSTONE_BAG`|The card album replaced the shaped-half pouch.|
|130|[Feather Pie](../../src/legacy_items_metadata.inc#L109)|`LI_PIE`|Removed the extra knockback on Bloom.|
|132|[10 Blightseeds](../../src/legacy_items_metadata.inc#L111)|`LI_BOMBS10`|This 10-seed refill had no current source.|
|133|[30 Blightseeds](../../src/legacy_items_metadata.inc#L112)|`LI_BOMBS30`|This 30-seed refill had no current source.|
|135|[30 Arrows](../../src/legacy_items_metadata.inc#L114)|`LI_ARROWS30`|This 30-arrow refill had no current source.|

## Internal slots

|ID|Source token|Status|Meaning|
|---:|---|---|---|
|24|`LI_NONE`|Reserved|Empty slot.|
|40|`LI_LANTERN_ON`|Merged|Lit state of the Grail Lamp.|
|51|`LI_TRY_PICKUP_OBJECT`|Retired|Unused pickup action.|
|74|`LI_32`|Reserved|Reserved for save compatibility.|
|75|`LI_33`|Reserved|Reserved for save compatibility.|
|114|`LI_5A`|Reserved|Reserved for save compatibility.|
|124|`LI_WALLET`|Retired|Unused purse. The gilt limit is already 999.|

## Related mechanics

- **Golden Croissant** grants brief protection on room entry after five regional field waves. The run tracks this blessing separately from the item journal. See [src/handoff_field.inc](../../src/handoff_field.inc#L373).
- **Trading cards** have their own album. The three old colored-half drop codes (0xFC through 0xFE) are retired. Code 0xFF spawns a beetle.
- **Bottles** hold water, fairies and drinks. Charms activate on drinking. Picolytes last 1,800 active ticks, about 30 seconds. Red favors hearts, orange favors hearts and gilt, yellow favors gilt, blue favors cards, green boosts all categories and white favors larger gilt drops.
- **Capacity** rises from 30 to 50, 70 and 99 seeds, or from 50 to 65, 80 and 99 arrows. Existing stock above an old capacity is preserved.
- **Sword skills** include Long Spin, which requires Spin Attack and doubles its duration from 34 to 68 ticks. Enduring Blade extends the learned Sword Beam to any health. Red and Blue Sword affect charged spin damage.
- **Equipment** can bind to A, B or L. Passive skills and counters work without assignment. Carried world objects such as bushes and rocks stay outside the item index.

## Reproduce the audit

The shared reward pool contains 67 distinct legacy IDs and four gold pieces across 72 rows. Glass Bottle has two rows. Seed, choices, progression and optional entitlement settings affect availability.

Run `python3 tools/player_item_catalog.py` from the game directory to rebuild the Markdown, CSV and JSON files. The generator checks the [page mappings](../../src/item_catalog.inc#L3), [item definitions](../../src/legacy_items_metadata.inc#L2) and [reward pool](../../src/handoff_events.c#L183) against the annotated direct award paths. This is a source audit. Recheck the annotations when a reward path changes.
