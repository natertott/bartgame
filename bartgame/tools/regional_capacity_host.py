#!/usr/bin/env python3
"""Check the planned nine navigation pairs against the real journal serializer.

Extend only the journal ID and description tables in a temporary host build.
Copy an existing-format save, unlock all pairs and check the final pair alone.
"""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from journal_host_review import fixture, MAIN


TEST = r'''
    CHECK(JI_CREAM_MAP==146 && JI_COUNT==162 && sizeof(JournalRecord)==64);
    CHECK((u8*)rec.items-(u8*)&rec==12 && (u8*)rec.enemies-(u8*)&rec==32);
    write_v2(0,10,JI_CREAM_MAP,JOURNAL_ENEMY_COUNT-1);
    journal_init();
    CHECK(journal_items_found()==1 && journal_item_seen(JI_CREAM_MAP));
    CHECK(journal_enemies_found()==1 && journal_enemy_seen(JOURNAL_ENEMY_COUNT-1));
    gPl.items2=ITEM2_MAP|ITEM2_ASTROLABE;
    gLegacyInventory.region_tools[0]=gLegacyInventory.region_tools[1]=255;
    journal_note_owned();journal_init();
    CHECK(journal_items_found()==18 && journal_list_found(0)==18);
    CHECK(journal_item_seen(JI_MAP) && journal_item_seen(JI_ASTROLABE));
    for (i=JI_CREAM_MAP;i<JI_COUNT;i++) CHECK(journal_item_seen(i) && journal_page_seen(i));
    CHECK(journal_enemies_found()==1 && journal_enemy_seen(JOURNAL_ENEMY_COUNT-1));
    read_slot(&rec,sCurrentSlot);
    CHECK(rec.reserved[0]==3 && valid_slot(&rec));
    rec.reserved[0]|=4;rec.sum=journal_checksum(&rec);CHECK(!valid_slot(&rec));
    unchanged_outer();
    for (i=0;i<2;i++) {
        fresh();gLegacyInventory.region_tools[i]=128;
        journal_note_owned();journal_init();
        CHECK(journal_items_found()==1 && journal_item_seen(160+i));
        CHECK(!journal_enemies_found() && journal_page_seen(160+i));
        unchanged_outer();
    }
    printf("PASS nine regions, %d checks, %d protected bytes\n",checks,guard_checks);
    return 0;
}
'''


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cc', default='cc')
    args = p.parse_args()
    source = fixture()
    # Fill any unused regional slots in the test build only.
    table = 'static const JournalEntry sRegionalItems[] = {'
    start = source.index(table) + len(table)
    end = source.index('};', start)
    count = source[start:end].count('ENTRY(')
    assert 2 <= count <= 16 and count % 2 == 0
    source = source[:end] + '    {0},\n' * (16 - count) + source[end:]
    source, n = re.subn(r'\bJI_COUNT\s*\n\};', 'JI_COUNT = JI_CREAM_MAP + 16\n};', source, count=1)
    assert n == 1
    source += MAIN[:MAIN.index('    CHECK(journal_item_count()')] + TEST
    with TemporaryDirectory() as tmp:
        cfile = Path(tmp)/'capacity.c'
        exe = Path(tmp)/'capacity'
        cfile.write_text(source)
        subprocess.run([args.cc, '-std=gnu11', '-O2', '-DBART_ENEMY_LAB=0', str(cfile), '-o', str(exe)], check=True)
        subprocess.run([str(exe)], check=True)


if __name__ == '__main__':
    main()
