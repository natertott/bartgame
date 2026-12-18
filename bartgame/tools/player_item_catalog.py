#!/usr/bin/env python3
"""Generate the audited player-item report from stable current item metadata.

Acquisition annotations below are a source audit, not a runtime collection
claim. Update them when award paths change; a grant API alone is not a path.
"""
from __future__ import annotations

import ast
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/items"
STRING = r'"(?:\\.|[^"\\])*"'


def read(name):
    return (ROOT / name).read_text()


def line(name, needle):
    for n, text in enumerate(read(name).splitlines(), 1):
        if needle in text:
            return n
    raise ValueError((name, needle))


def ref(name, needle, label=None):
    return f'[{label or name}](../../{name}#L{line(name, needle)})'


def enums(text, start):
    block = text.split(start, 1)[1].split('};', 1)[0]
    block = re.sub(r'/\*.*?\*/', '', block, flags=re.S)
    values, previous = {}, -1
    for entry in block.split(','):
        entry = entry.strip()
        if not entry:
            continue
        parts = entry.split('=', 1)
        name = parts[0].strip()
        if not re.fullmatch(r'[A-Z][A-Z0-9_]+', name):
            raise ValueError(entry)
        if len(parts) == 1:
            value = previous + 1
        else:
            tokens = parts[1].strip().split('+')
            value = sum(values[t.strip()] if t.strip() in values else int(t.strip(), 0) for t in tokens)
        values[name] = previous = value
    return values


def journal_changes(ids, jid):
    """Read the same stable ID → page mapping as the game. None means retired."""
    def raw(expr):
        if expr.startswith('JI_LEGACY_BASE+'):
            return jid['JI_LEGACY_BASE'] + ids[expr.split('+')[1]]
        return jid[expr]

    changes = {}
    rows = re.sub(r'/\*.*?\*/', '', read('src/item_catalog.inc'), flags=re.S)
    for line_text in rows.splitlines():
        row = ''.join(line_text.partition('//')[0].split())
        if not row:
            continue
        merge = re.fullmatch(r'MERGE_ITEM\(([^,]+),([^,]+)\)', row)
        retire = re.fullmatch(r'RETIRE_ITEM\(([^,]+)\)', row)
        if not (merge or retire):
            raise ValueError(line_text)
        source = raw((merge or retire)[1])
        assert source not in changes, line_text
        changes[source] = raw(merge[2]) if merge else None
    return changes


# These routes were traced outside the shared reward pool, including .inc files.
DIRECT = {
    'LI_MAP': ('Earlier map discoveries share the Forest Map page. Only a Forest chest grants the map.', 'src/game.c', 'case CHEST_MAP:'),
    'LI_COMPASS': ('Earlier compass discoveries share the Forest Astrolabe page. Only a Forest chest grants it.', 'src/game.c', 'case CHEST_ASTROLABE:'),
    'LI_SMITH_SWORD': ('Starting equipment linked to Sword ownership.', 'src/player.c', 'void player_new_game'),
    'LI_SHIELD': ('Starting equipment linked to Bark Shield ownership.', 'src/player.c', 'void player_new_game'),
    'LI_BOTTLE2': ('Further Glass Bottle awards add the second vessel.', 'src/legacy_items.c', 'if(item==LI_BOTTLE1&&previously_owned)'),
    'LI_BOTTLE3': ('Further Glass Bottle awards add the third vessel.', 'src/legacy_items.c', 'if(item==LI_BOTTLE1&&previously_owned)'),
    'LI_BOTTLE4': ('Further Glass Bottle awards add the fourth vessel.', 'src/legacy_items.c', 'if(item==LI_BOTTLE1&&previously_owned)'),
    'LI_BOTTLE_WATER': ('Fill an equipped empty bottle beside water or in the shallows.', 'src/legacy_items.c', 'gLegacyInventory.bottles[slot]=LI_BOTTLE_WATER'),
    'LI_BOTTLE_HALF_MILK': ('Drink the first serving of Fresh Milk.', 'src/legacy_items.c', 'gLegacyInventory.bottles[slot]=content==LI_BOTTLE_MILK'),
    'LI_EARTH_ELEMENT': ('Collect the final reward from the Four-Seal contract.', 'src/handoff_events.c', 'legacy_item_spawn(LI_EARTH_ELEMENT'),
    'LI_FIRE_ELEMENT': ('First completed step of the optional Four-Seal contract.', 'src/handoff_events.c', 'if(step<3){give(LI_FIRE_ELEMENT+step)'),
    'LI_WATER_ELEMENT': ('Second completed step of the optional Four-Seal contract.', 'src/handoff_events.c', 'if(step<3){give(LI_FIRE_ELEMENT+step)'),
    'LI_WIND_ELEMENT': ('Third completed step of the optional Four-Seal contract.', 'src/handoff_events.c', 'if(step<3){give(LI_FIRE_ELEMENT+step)'),
    'LI_BIG_KEY': ('Physical pickup in a generated regional mechanism interior, pattern1.', 'src/handoff_objects.c', 'sObj.pattern==1&&'),
    'LI_RUPEE20': ('Regional mechanism or traversal reward.', 'src/handoff_mobility.c', 'legacy_item_grant(LI_RUPEE20'),
    'LI_BOMBS5': ('Sold by the Billious Peddler in the Drain.', 'src/npc.c', 'legacy_item_grant(LI_BOMBS5'),
    'LI_ARROWS10': ('Sold by the Billious Peddler in the Drain.', 'src/npc.c', 'legacy_item_grant(LI_ARROWS10'),
    'LI_ARROWS5': ('Emergency refill in regional mechanism interior pattern10 when bow-owned and out of arrows.', 'src/handoff_objects.c', 'sObj.pattern==10&&'),
    'LI_FAIRY': ('Catch one in a bottle at a fairy well or after defeating a Spark.', 'src/legacy_enemies.c', 'if(f==LF_SPARK) legacy_item_spawn(LI_FAIRY'),
}

EXTRA = {
    'LI_BOMBS': 'Also the Forest seed trial and Cream trial1.',
    'LI_LANTERN_OFF': 'Also the Forest flame trial and Cream trial2.',
    'LI_ROCS_CAPE': 'Also the Forest petal trial and Cream trial3.',
    'LI_PACCI_CANE': 'Also Cream trial3, together with the cloak.',
    'LI_GRIP_RING': 'Also granted on first Cream entry.',
    'LI_BOW': 'Also Forest bow chests and Cream chests.',
    'LI_POWER_BRACELETS': 'Also original Root Gauntlet chests and Cream chests.',
    'LI_BOOMERANG': 'Also Cream chests and the Billious Peddler card trade.',
    'LI_GUST_JAR': 'Also Cream chests.',
    'LI_MOLE_MITTS': 'Also Cream chests.',
    'LI_PEGASUS_BOOTS': 'Also Cream chests.',
    'LI_FLIPPERS': 'Also Cream chests.',
    'LI_HEART_PIECE': 'Also original heart-piece rewards, quests, Cream chests and the Golden Rope card encounter.',
    'LI_RUPEE100': 'Also paid by the Moss Archivist and found in the cache their trade opens.',
    'LI_RUPEE200': 'Also guaranteed on defeating the Golden Rope from a card trade.',
    'LI_HEART_CONTAINER': 'Also original Forest chest/quest rewards.',
}

PREREQ = {
    'LI_REMOTE_BOMBS': 'Bombs owned.',
    'LI_LIGHT_ARROW': 'Thorn Bow owned.',
    'LI_ARROW_BUTTERFLY': 'Thorn Bow owned.',
    'LI_MAGIC_BOOMERANG': 'Boomerang owned.',
    'LI_BLUE_SWORD': 'Red Sword owned.',
    'LI_FOURSWORD': 'Requires Blue Sword in the random pool. Also awarded for completing Four Seals.',
    'LI_GREEN_SWORD': 'Requires Sword Beam. Available once per run.',
    'LI_BOMBBAG': 'Bombs owned and bag below upgrade3.',
    'LI_LARGE_QUIVER': 'Thorn Bow owned and quiver below upgrade3.',
    'LI_DIG_BUTTERFLY': 'Mole Mitts owned.',
    'LI_SWIM_BUTTERFLY': 'Flippers owned.',
    'LI_SKILL_DOWN_THRUST': 'Petal Cloak owned.',
    'LI_SKILL_GREAT_SPIN': 'Spin Attack learned.',
    'LI_SKILL_FAST_SPIN': 'Spin Attack learned.',
    'LI_SKILL_FAST_SPLIT': 'Requires Spin Attack and the Fourfold Sword.',
    'LI_SKILL_LONG_SPIN': 'Requires Spin Attack.',
}

NO_ROUTE = {
    'LI_OCARINA': 'The starting Drain Cap returns Bloom to the Drain.',
    'LI_KINSTONE': 'Trading cards replaced ordinary shaped halves. Gold seals still use their own pieces.',
    'LI_KINSTONE_BAG': 'The card album replaced the shaped-half pouch.',
    'LI_BOTTLE_EMPTY': 'Glass Bottle awards supply empty vessels.',
    'LI_SHELLS': 'The single protective shell had no current source.',
    'LI_DUNGEON_MAP': 'The Forest Map now reveals rooms in the Blighted Forest.',
    'LI_SMALL_KEY': 'Ordinary Small Key pickups and chests remain available.',
    'LI_RUPEE1': 'Gilt pickups provide this amount.',
    'LI_RUPEE5': 'This separate 5-gilt award had no current source.',
    'LI_HEART': 'Ordinary Heart pickups still provide healing.',
    'LI_BOMBS10': 'This 10-seed refill had no current source.',
    'LI_BOMBS30': 'This 30-seed refill had no current source.',
    'LI_ARROWS30': 'This 30-arrow refill had no current source.',
    'LI_BOTTLE_BUTTER': 'An older bottle of butter becomes an empty vessel and keeps its assigned button.',
    'LI_BOTTLE_BLUE_POTION': 'An older Blue Potion becomes one serving of Fresh Milk with the same five-heart heal.',
    'LI_SKILL_DASH_ATTACK': 'Pegasus Boots still dash and break marked walls. Dashing no longer adds a sword hit.',
    'LI_SKILL_PERIL_BEAM': 'Low health alone no longer grants a beam. Enduring Blade still extends Sword Beam to any health.',
    'LI_SHELLS30': 'Saved shell counts remain intact. They no longer improve reward tiers or gilt drops.',
    'LI_QST_DOGFOOD': 'Removed the enemy movement speed penalty.',
    'LI_QST_MUSHROOM': 'Removed the enemy firing speed penalty.',
    'LI_PIE': 'Removed the extra knockback on Bloom.',
    'LI_UNUSED_SWORD': 'Removed the penalty to outgoing damage.',
    'LI_ORB_GREEN': 'Removed the periodic health drain.',
    'LI_ORB_BLUE': 'Removed the mosaic penalty that obscured the playfield.',
    'LI_ORB_RED': 'Removed the playfield dimming penalty.',
}

BASE = {
    'JI_SWORD': ('Equip on A, B or L', 'New-run starting equipment.', 'src/player.c', 'void player_new_game'),
    'JI_SHIELD': ('Equip on A, B or L', 'New-run starting equipment.', 'src/player.c', 'void player_new_game'),
    'JI_SHIELD_UPGRADED': ('Shield appearance/upgrade', 'Acquiring Mirror Shield changes the shield appearance.', 'src/legacy_items.c', 'case LI_MIRROR_SHIELD:'),
    'JI_BOMBS': ('Uses seeds', 'Forest seed trial, Cream trial1, or eligible reward pool.', 'src/game.c', 'void game_give_key_item'),
    'JI_LAMP': ('Equip on A, B or L', 'Forest flame trial, Cream trial2, or eligible reward pool.', 'src/game.c', 'void game_give_key_item'),
    'JI_CLOAK': ('Equip on A, B or L', 'Forest petal trial, Cream trial3, or eligible reward pool.', 'src/game.c', 'void game_give_key_item'),
    'JI_GAUNTLET': ('Passive strength', 'Forest gauntlet chest, Cream chest or eligible regional reward.', 'src/game.c', 'case CHEST_GAUNTLET:'),
    'JI_BOW': ('Uses arrows', 'Forest bow chest, Cream chest or eligible regional reward.', 'src/game.c', 'case CHEST_BOW:'),
    'JI_HUBCAP': ('Equip on A, B or L', 'In the pack at the start of every new run.', 'src/player.c', 'gPl.items2 = ITEM2_HUBCAP'),
    'JI_MAP': ('Passive map information', 'Open the dedicated map chest in the Blighted Forest.', 'src/game.c', 'case CHEST_MAP:'),
    'JI_ASTROLABE': ('Passive map information', 'Open the dedicated astrolabe chest in the Blighted Forest.', 'src/game.c', 'case CHEST_ASTROLABE:'),
    'JI_CREAM_MAP': ('Passive map information', 'Open the dedicated map chest in the Curdled Cream.', 'src/cream_runtime.c', 'if (!area_tool_collect(AREA_CREAM,kind))'),
    'JI_CREAM_ASTROLABE': ('Passive map information', 'Open the dedicated astrolabe chest in the Curdled Cream.', 'src/cream_runtime.c', 'if (!area_tool_collect(AREA_CREAM,kind))'),
    'JI_RELIC': ('Quest possession', 'Recover it in the Forest and return it to the Weeping Nun.', 'src/objects.c', 'case PK_RELIC:'),
    'JI_HEART_PIECE': ('Health progression', 'Chests, mystery rooms, NPC quests, exchange or reward pool.', 'src/game.c', 'case CHEST_HEART_PIECE:'),
    'JI_HEART_CONTAINER': ('Health progression', 'Forest chest, Nun quest or eligible regional reward.', 'src/game.c', 'case CHEST_HEART_CONTAINER:'),
    'JI_KEY': ('Consumable key counter', 'Key chests, quest drops and loose key pickups.', 'src/game.c', 'case ROLE_KEYCHEST:'),
    'JI_HEART': ('Immediate healing pickup', 'Ordinary enemy/cleared-object drop rolls.', 'src/objects.c', 'void drop_roll'),
    'JI_GILT': ('Currency counter', 'Ordinary enemy/cleared-object drop rolls.', 'src/objects.c', 'void drop_roll'),
    'JI_GILT_BIG': ('Currency pickup', 'Ordinary drops, placed hoards, quests and gilt chest awards.', 'src/objects.c', 'case PK_GILT_BIG:'),
    'JI_BOMB_PICKUP': ('Ammunition pickup', 'Ordinary drop rolls after Bombs are owned.', 'src/objects.c', 'case PK_BOMB:'),
    'JI_ARROW1': ('Ammunition pickup', 'Ordinary drop rolls after the Thorn Bow is owned.', 'src/objects.c', 'case PK_ARROW1:'),
    'JI_ARROW5': ('Ammunition pickup', 'Ordinary drop rolls after the Thorn Bow is owned.', 'src/objects.c', 'case PK_ARROW5:'),
    'JI_ARROW10': ('Ammunition pickup', 'Drops after finding the bow. The Billious Peddler sells ten for 10 gilt.', 'src/npc.c', 'static const ShopItem sShop'),
    'JI_GRAIL': ('Run-ending objective', 'Collect it from the defeated Forest Blight Heart to win.', 'src/objects.c', 'case PK_GRAIL:'),
    'JI_HEALING_PETAL': ('Immediate healing purchase', 'Buy from the Billious Peddler for 10 gilt. Heals 16 HP, or two hearts.', 'src/npc.c', 'player_heal(16)'),
}

EFFECT = {
    'LI_GREEN_SWORD': 'Allows the learned Sword Beam to fire at any health. The blessing leaves the sword level unchanged.',
    'LI_RED_SWORD': 'Sets sword level to at least 2. Charged spin damage becomes 6. Ordinary sword cuts retain their base damage before other blessings.',
    'LI_BLUE_SWORD': 'Sets sword level to at least 3. Charged spin damage becomes 8. Ordinary sword cuts retain their base damage before other blessings.',
    'LI_FOURSWORD': 'Sets sword level4 and enables split-pad charging for up to three companions. They copy real attacks and activate clone mechanisms.',
    'LI_BOTTLE_WATER': 'Fill a vessel from water, then pour it on marked sprouts/features. Filling also records this discovery.',
    'LI_BOTTLE_HALF_MILK': 'Drink the second serving to recover 40 HP, or five hearts. Both uses share one Trophy Case entry.',
    'LI_CHARM_NAYRU': 'Award fills an empty vessel. Drink to activate run-long incoming-damage/4, rounded with a minimum of1.',
    'LI_CHARM_FARORE': 'Award fills an empty vessel. Drink to activate half incoming damage and1.5× outgoing damage for the run.',
    'LI_CHARM_DIN': 'Award fills an empty vessel. Drink to activate double outgoing damage for the run.',
    'LI_SKILL_LONG_SPIN': 'Doubles charged spin duration from34to68ticks after learning Spin Attack.',
    'LI_ARROW_BUTTERFLY': 'Cuts ordinary bow recovery from16to8ticks.',
    'LI_SKILL_FAST_SPIN': 'Lowers spin-charge threshold from80to40ticks.',
    'LI_SKILL_FAST_SPLIT': 'Lowers clone split-pad charge threshold from 80 to 40 ticks. Requires Fourfold Sword to produce companions.',
}


def normalize(text):
    # Keep prose readable when numeric source terms were authored compactly.
    text = re.sub(r'(?<=[A-Za-z])(?=\d)', ' ', text)
    text = re.sub(r'(?<=\d)(?=[A-Za-z])', ' ', text)
    return re.sub(r':(?=\d)', ': ', text)


def main():
    ids = enums(read('src/legacy_items.h'), 'enum LegacyItem {')
    jid = enums(read('src/journal.h'), 'enum {')
    changes = journal_changes(ids, jid)
    metadata = {}
    pattern = rf'\[(LI_\w+)\]\s*=\s*\{{({STRING}),({STRING}),([^\n]+?)\}},'
    for match in re.finditer(pattern, read('src/legacy_items_metadata.inc')):
        token, name, description, tail = match.groups()
        equip, category, tier, requirement, flags, frame = tail.split(',')
        metadata[token] = dict(name=ast.literal_eval(name), description=ast.literal_eval(description), equip=equip,
                               category=category, tier=int(tier), requirement=requirement, flags=flags, frame=int(frame))
    pool_text = read('src/handoff_events.c').split('static const Reward sRewards[]={', 1)[1].split('\n};', 1)[0]
    pool = {}
    for token, cats, tier, repeat in re.findall(r'\{([A-Z_0-9]+),([^,]+),(\d+),(\d+)\}', pool_text):
        pool.setdefault(token, []).append(dict(categories=cats, tier=int(tier), repeat=bool(int(repeat))))
    assert len(metadata) == ids['LI_COUNT']
    visible_legacy = {t for t, d in metadata.items() if 'LIF_HIDDEN' not in d['flags']}
    actual_no_route = visible_legacy - set(pool) - set(DIRECT)
    assert actual_no_route == set(NO_ROUTE), (actual_no_route, set(NO_ROUTE))
    archived = {token for token in visible_legacy if 'LIF_ARCHIVE' in metadata[token]['flags']}
    assert archived == actual_no_route
    assert not {'LI_COMPASS', 'LI_MAP'} & pool.keys(), 'Regional tools must stay out of shared reward pools.'
    entries = []
    base_pattern = rf'\[(JI_\w+)\]\s*=\s*ENTRY\(({STRING}),\s*({STRING}),([^\n]+)\),'
    for token, name, description, _ in re.findall(base_pattern, read('src/journal.c')):
        mode, acquire, path, needle = BASE[token]
        entries.append(dict(journal_id=jid[token], source_namespace='original', source_id=jid[token], source_token=token,
            name=ast.literal_eval(name), effect=ast.literal_eval(description), mode=mode, acquisition_status='available',
            acquisition=normalize(acquire), duplicate_of='', metadata_description=ast.literal_eval(description),
            source_ref=ref('src/journal.c', '['+token+']'), acquisition_ref=ref(path, needle)))
    regional = read('src/journal.c').split('sRegionalItems[', 1)[1].split('};', 1)[0]
    tools = re.findall(rf'ENTRY\(\s*({STRING}),\s*({STRING}),', regional)
    # Keep report order in lockstep with the run's saved bits, even when
    # regions are appended in a different order from their AREA_* values.
    regions = re.findall(rf'^\s*X\((\w+),\s*({STRING})\)', read('src/area_tools.h'), re.M)
    expected = [(f'JI_{region}_{kind.upper()}', ast.literal_eval(label)+' '+kind)
                for region, label in regions for kind in ('Map', 'Astrolabe')]
    assert len(tools) == len(expected) == jid['JI_COUNT'] - jid['JI_CREAM_MAP']
    for index, ((token, label), (name, description)) in enumerate(zip(expected, tools)):
        assert jid[token] == jid['JI_CREAM_MAP'] + index and ast.literal_eval(name) == label, (token, name)
        mode, acquire, path, needle = BASE[token]
        entries.append(dict(journal_id=jid[token], source_namespace='regional', source_id=jid[token], source_token=token,
            name=ast.literal_eval(name), effect=ast.literal_eval(description), mode=mode, acquisition_status='available',
            acquisition=acquire, duplicate_of='', metadata_description=ast.literal_eval(description),
            source_ref=ref('src/journal.c', name), acquisition_ref=ref(path, needle)))
    hidden = []
    for token, d in sorted(metadata.items(), key=lambda x: ids[x[0]]):
        raw = jid['JI_LEGACY_BASE'] + ids[token]
        if 'LIF_HIDDEN' in d['flags']:
            hidden.append(dict(source_token=token, legacy_id=ids[token], journal_id=raw, **d))
            continue
        if token in pool:
            tiers = sorted({x['tier'] for x in pool[token]})
            acquire = 'Eligible regional event/quest/cache rewards (pool tier'+('/'.join(map(str,tiers)))+').'
            if token in EXTRA:
                acquire += ' '+EXTRA[token]
            if token in PREREQ:
                acquire += ' '+PREREQ[token]
            if ids['LI_BOTTLE_MILK'] <= ids[token] <= ids['LI_CHARM_DIN']:
                acquire += ' Needs an empty owned vessel.'
            pool_start=read('src/handoff_events.c').index('static const Reward sRewards[]={')+len('static const Reward sRewards[]={')
            pool_line=read('src/handoff_events.c')[:pool_start+pool_text.index('{'+token+',')].count('\n')+1
            acquire_ref=f'[src/handoff_events.c](../../src/handoff_events.c#L{pool_line})'
            status = 'available'
        elif token in DIRECT:
            acquire, path, needle = DIRECT[token]
            acquire_ref = ref(path, needle)
            if token in ('LI_MAP', 'LI_COMPASS'):
                status = 'save_alias'
            else:
                status = 'available_content_state' if token in ('LI_BOTTLE_WATER','LI_BOTTLE_HALF_MILK') else 'available'
        else:
            acquire = NO_ROUTE[token]
            acquire_ref = ref('src/item_catalog.inc', 'RETIRE_ITEM(JI_LEGACY_BASE + '+token+')')
            status = 'defined_only_no_current_award'
        mode = 'Equip on A, B or L' if d['equip']!='EQ_NONE' else 'No equipment needed'
        if ids['LI_BOTTLE_EMPTY'] <= ids[token] <= ids['LI_CHARM_DIN']:
            mode = 'Use through a bottle' if token!='LI_BOTTLE_EMPTY' else 'Empty-vessel award alias'
        if token.startswith('LI_SKILL_'):
            mode = 'Learned passive action'
        effect = normalize(EFFECT.get(token, d['description']))
        if token in archived:
            mode, effect = 'Retired', 'No active effect.'
        entries.append(dict(journal_id=raw, source_namespace='legacy', source_id=ids[token], source_token=token,
            name=d['name'], effect=effect, mode=mode,
            acquisition_status=status, acquisition=normalize(acquire), duplicate_of='',
            metadata_description=d['description'], equip=d['equip'], category=d['category'], pool=pool.get(token,[]),
            source_ref=ref('src/legacy_items_metadata.inc', '['+token+']'), acquisition_ref=acquire_ref,
            requirement=d['requirement'], flags=d['flags'], tier=d['tier']))
    gold = read('src/journal.c').split('static const JournalEntry sGoldHalves', 1)[1].split('};', 1)[0]
    halves = re.findall(rf'\{{\s*({STRING}),\s*({STRING}),', gold)
    assert len(halves) == 4
    for i, token in enumerate(('HANDOFF_GOLD_FLOW','HANDOFF_GOLD_LEFT','HANDOFF_GOLD_MIDDLE','HANDOFF_GOLD_RIGHT')):
        name, detail = map(ast.literal_eval, halves[i])
        entries.append(dict(journal_id=jid['JI_GOLD_FLOW']+i, source_namespace='gold_half', source_id=0x100+i, source_token=token,
            name=name, effect=detail, mode='Seal key possession', acquisition_status='available',
            acquisition='Eligible tier 1 regional rewards for the optional gold seals.',
            duplicate_of='', metadata_description=detail, source_ref=ref('src/journal.c','static const JournalEntry sGoldHalves'),
            acquisition_ref=ref('src/handoff_events.c','{'+token+',')))
    entries.sort(key=lambda e:e['journal_id'])
    by_id = {e['journal_id']: e for e in entries + hidden}
    assert len(entries) + len(hidden) == jid['JI_COUNT']
    assert set(by_id) == set(range(jid['JI_COUNT']))
    assert changes.keys() <= by_id.keys()
    # Two sets share a heading regardless of which piece was discovered first.
    group_text = read('src/journal.c').split('sItemGroups[2][2] = {', 1)[1].split('};', 1)[0]
    groups = re.findall(rf'\{{\s*({STRING}),\s*({STRING})\s*\}}', group_text)
    assert len(groups) == 2
    group_ids = (jid['JI_LEGACY_BASE'] + ids['LI_EARTH_ELEMENT'], jid['JI_GOLD_FLOW'])
    for raw, (name, detail) in zip(group_ids, groups):
        by_id[raw]['page_name'] = ast.literal_eval(name)
        by_id[raw]['page_description'] = ast.literal_eval(detail)
    pages = {e['journal_id']: e for e in entries if e['journal_id'] not in changes}
    for i, entry in enumerate(pages.values(), 1):
        entry['visible_ordinal'] = i
        entry.setdefault('page_name', entry['name'])
    for raw, entry in by_id.items():
        canonical = changes.get(raw, raw if raw in pages else None)
        assert canonical is None or canonical in pages, (raw, canonical)
        status = 'page' if raw in pages else 'reserved'
        if raw in changes:
            status = 'merged' if canonical is not None else 'retired'
        entry.update(catalogue_status=status, canonical_journal_id=canonical,
                     canonical_token=pages[canonical]['source_token'] if canonical is not None else '')
        if status == 'merged':
            entry['duplicate_of'] = entry['canonical_token']
            entry['page_name'] = pages[canonical]['page_name']
        entry.setdefault('visible_ordinal', None)
    retired = {e['source_token'] for e in entries if e['catalogue_status']=='retired'}
    assert retired == archived, (retired, archived)
    summary = dict(raw_journal_slots=jid['JI_COUNT'], original_entries=jid['JI_BASE_COUNT'],
        legacy_slots_including_none=ids['LI_COUNT'], hidden_legacy_slots=len(hidden),
        visible_legacy_entries=sum(e['source_namespace']=='legacy' for e in pages.values()),
        gold_halves=len(halves), regional_entries=len(tools), visible_catalogue_entries=len(pages),
        merged_journal_ids=sum(v is not None for v in changes.values()),
        retired_journal_ids=sum(v is None for v in changes.values()),
        reserved_journal_ids=sum(e['catalogue_status']=='reserved' for e in hidden),
        current_acquisition_or_state_entries=sum(e['acquisition_status'].startswith('available') for e in entries),
        saved_map_aliases=sum(e['acquisition_status']=='save_alias' for e in entries),
        defined_only_visible_entries=0, fresh_profile_item_records=len(pages),
        archived_item_records=len(archived),
        unique_legacy_ids_in_reward_pool=len(set(pool)&set(metadata)), reward_pool_rows=sum(map(len,pool.values())))
    assert len(pages)==78+len(tools) and jid['JI_COUNT']==146+len(tools)
    assert (summary['merged_journal_ids'], summary['retired_journal_ids'], summary['reserved_journal_ids']) == (37, 27, 4)
    paths=['src/area_tools.h','src/area_tools.c','src/world.c','src/run_extension.c','src/item_catalog.inc','src/legacy_items.h','src/legacy_items.c','src/legacy_items_metadata.inc','src/journal.h','src/journal.c',
           'src/handoff_events.c','src/handoff_field.inc','src/handoff_objects.c','src/handoff_mobility.c',
           'src/cream_runtime.c','src/cream_world.c','src/objects.c','src/player.c','src/npc.c','src/game.c','src/regional_content.c',
           'src/enemy.c','src/trading_cards.c','src/card_traders.c']
    sources={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
    result=dict(audit_date='2026-12-18', method='Static current-source definitions and acquisition-path audit of the ordinary item journal.',
        summary=summary, entries=entries, hidden_legacy_slots=hidden,
        extra_available_effects=[dict(token='HANDOFF_FLEET',value=0x104,name='Fleet / Golden Croissant',
            acquisition='Complete five regional field waves.',storage='gHandoffState.food_mask bit HF_FLEET',
            effect='Grants brief protection on future room entry without a separate journal page.')],
        special_drop_codes=[dict(token='LI_KINSTONE_RED',value=0xFC,effect='Retired red-half code.'),
            dict(token='LI_KINSTONE_BLUE',value=0xFD,effect='Retired blue-half code.'),
            dict(token='LI_KINSTONE_GREEN',value=0xFE,effect='Retired green-half code.'),
            dict(token='LI_ENEMY_BEETLE',value=0xFF,effect='Spawns a beetle.')],
        source_sha256=sources)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'PLAYER_ITEM_CATALOG.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    fields=('visible_ordinal','journal_id','catalogue_status','canonical_journal_id','canonical_token','page_name','source_namespace','source_id','source_token','name','equip','category','requirement','flags','tier','mode','effect','acquisition_status','acquisition','duplicate_of','source_ref','acquisition_ref')
    with (OUT/'PLAYER_ITEM_CATALOG.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields,extrasaction='ignore',lineterminator='\n')
        writer.writeheader()
        for raw in range(jid['JI_COUNT']):
            entry = by_id[raw]
            if 'legacy_id' in entry:
                entry = dict(entry, source_namespace='legacy', source_id=entry['legacy_id'])
            writer.writerow(entry)
    write_markdown(entries,hidden,summary)
    print(json.dumps(summary,indent=2))


def write_markdown(entries, hidden, summary):
    pages = {e['journal_id']: e for e in entries if e['catalogue_status'] == 'page'}
    merged = [e for e in entries if e['catalogue_status'] == 'merged']
    retired = [e for e in entries if e['catalogue_status'] == 'retired']

    def name_link(e):
        return '[' + e['name'] + ']' + e['source_ref'].split(']', 1)[1]

    lines = ['# Player items and Trophy Case discoveries','',
        f"**{len(pages)} item pages** appear on both fresh and returning profiles. Bloom starts with Sword, Bark Shield and Drain Cap.",'',
        '[CSV](PLAYER_ITEM_CATALOG.csv) · [JSON with source hashes](PLAYER_ITEM_CATALOG.json) · [Review list](ITEM_REVIEW.csv)','',
        '| Count | What it means |','|---:|---|',
        f"|{summary['raw_journal_slots']}|Saved IDs, including {summary['original_entries']} original records, {summary['legacy_slots_including_none']} legacy slots, four gold halves and {summary['regional_entries']} additional regional tools.|",
        f"|{len(pages)}|Pages in the unfiltered item index.|",
        f"|{summary['merged_journal_ids']}|IDs grouped under another page, including the hidden lit-lamp state.|",
        f"|{summary['retired_journal_ids']}|Retired IDs, including {len(retired)} historical records and two hidden helpers.|",
        f"|{summary['reserved_journal_ids']}|Reserved values, including the empty slot.|",'',
        'Each region has its own Map and Astrolabe. Open their separate chests in that region. The Map reveals rooms and the Astrolabe adds markers. Each tool works only in its own region.','',
        'Look for the Forest Map early in the woods and the Forest Astrolabe farther from the entrance. In Curdled Cream, try the lower part of the climb for the Map and the first gate for the Astrolabe. Exact rooms vary with the seed. See the '+ref('src/world.c','static void place_field_roles','Forest placement')+' and '+ref('src/cream_world.c','static bool8 place_tool_chests','Cream placement')+' rules.','',
        'The journal keeps the original save IDs. Finding any variant reveals its shared page. A page records discovery across runs. To check equipment, bottle contents, ammunition or quest progress in this run, use the pause menu.','',
        '## Item index','',
        'The first column matches the full Trophy Case order, starting at 1. The ID is the permanent save number. The [variant table](#shared-pages) lists additional ways to discover these pages. For Four Seals and Golden Fusion the item in parentheses is the first piece in save order. Any piece reveals its page.','',
        '|#|ID|Page|Use or effect|Where to find it|','|---:|---:|---|---|---|']
    for e in pages.values():
        name = name_link(e)
        effect = e['mode'] + '. ' + e['effect']
        if 'page_description' in e:
            name = ref('src/journal.c', '"'+e['page_name']+'"', e['page_name'])
            effect = e['page_description']
            name += ' (' + name_link(e) + ')'
        lines.append(f"|{e['visible_ordinal']}|{e['journal_id']}|{name}|{effect}|{e['acquisition']} {e['acquisition_ref']}|")

    lines += ['', '## Shared pages','',
        'These variants share discoveries. Old map and compass IDs point to the Forest tools. Upgrades, doses, bundle sizes, gold pieces and contract steps still matter individually. The lit-lamp helper appears under internal slots below.','',
        '|Page|ID|Variant|Effect|How to obtain it|','|---|---:|---|---|---|']
    for e in sorted(merged, key=lambda v: v['canonical_journal_id']):
        page = pages[e['canonical_journal_id']]
        lines.append(f"|{page['visible_ordinal']} · {page['page_name']}|{e['journal_id']}|{name_link(e)}|{e['effect']}|{e['acquisition']} {e['acquisition_ref']}|")
    lines += ['', '## Retired records','',
        'Older saves keep these discovery IDs. They no longer count toward completion. The game excludes retired rewards from new runs and removes their effects on Continue. An old bottle keeps its button assignment.','',
        '|ID|Historical name|Source token|Reason|','|---:|---|---|---|']
    for e in retired:
        lines.append(f"|{e['journal_id']}|{name_link(e)}|`{e['source_token']}`|{e['acquisition']}|")

    lines += ['', '## Internal slots','',
        '|ID|Source token|Status|Meaning|','|---:|---|---|---|']
    reasons={'LI_NONE':'Empty slot.', 'LI_LANTERN_ON':'Lit state of the Grail Lamp.',
             'LI_TRY_PICKUP_OBJECT':'Unused pickup action.', 'LI_WALLET':'Unused purse. The gilt limit is already 999.'}
    for e in hidden:
        reason = reasons.get(e['source_token'], 'Reserved for save compatibility.')
        lines.append(f"|{e['journal_id']}|`{e['source_token']}`|{e['catalogue_status'].title()}|{reason}|")

    lines += ['', '## Related mechanics','',
        '- **Golden Croissant** grants brief protection on room entry after five regional field waves. The run tracks this blessing separately from the item journal. See '+ref('src/handoff_field.inc','give(HANDOFF_FLEET)')+'.',
        '- **Trading cards** have their own album. The three old colored-half drop codes (0xFC through 0xFE) are retired. Code 0xFF spawns a beetle.',
        '- **Bottles** hold water, fairies and drinks. Charms activate on drinking. Picolytes last 1,800 active ticks, about 30 seconds. Red favors hearts, orange favors hearts and gilt, yellow favors gilt, blue favors cards, green boosts all categories and white favors larger gilt drops.',
        '- **Capacity** rises from 30 to 50, 70 and 99 seeds, or from 50 to 65, 80 and 99 arrows. Existing stock above an old capacity is preserved.',
        '- **Sword skills** include Long Spin, which requires Spin Attack and doubles its duration from 34 to 68 ticks. Enduring Blade extends the learned Sword Beam to any health. Red and Blue Sword affect charged spin damage.',
        '- **Equipment** can bind to A, B or L. Passive skills and counters work without assignment. Carried world objects such as bushes and rocks stay outside the item index.','',
        '## Reproduce the audit','',
        f"The shared reward pool contains {summary['unique_legacy_ids_in_reward_pool']} distinct legacy IDs and four gold pieces across {summary['reward_pool_rows']} rows. Glass Bottle has two rows. Seed, choices, progression and optional entitlement settings affect availability.",'',
        'Run `python3 tools/player_item_catalog.py` from the game directory to rebuild the Markdown, CSV and JSON files. The generator checks the '+ref('src/item_catalog.inc','MERGE_ITEM','page mappings')+', '+ref('src/legacy_items_metadata.inc','const LegacyItemDef','item definitions')+' and '+ref('src/handoff_events.c','static const Reward sRewards','reward pool')+' against the annotated direct award paths. This is a source audit. Recheck the annotations when a reward path changes.','']
    (OUT/'PLAYER_ITEM_CATALOG.md').write_text('\n'.join(lines))


if __name__ == '__main__':
    main()
