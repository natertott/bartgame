/* Build with cc -O2 -Isrc tools/host/cream_tools.c src/cream_world.c -o /tmp/cream-tools.
   Exercise the normal generator and force the certified graph independently.
   Search from an empty inventory. A winning path must be able to collect
   both items in one expedition before the summit encounter. */
#include "cream_world.h"
#include <stdio.h>

typedef struct { u8 node, tokens, tools; } State;

static int reachable(void) {
    u8 seen[CC_NODES][CC_TOKEN_ALL+1][4] = {0};
    State queue[CC_NODES*(CC_TOKEN_ALL+1)*4];
    int head=0, tail=1;
    queue[0]=(State){gCreamWorld.entry_node,0,0};
    seen[gCreamWorld.entry_node][0][0]=1;
    while (head<tail) {
        State s=queue[head++];
        if (s.node==gCreamWorld.goal_node) {
            if (s.tokens==CC_TOKEN_ALL && s.tools==3) return 1;
            continue;
        }
        for (int i=0;i<3;i++) {
            int prior=(1<<i)-1;
            if (s.node==gCreamWorld.reward_node[i] && (s.tokens&prior)==prior)
                s.tokens|=1<<i;
        }
        for (int i=0;i<2;i++) if (s.node==gCreamToolNodes[i]) s.tools|=1<<i;
        for (int i=0;i<cream_edge_count(s.node);i++) {
            const CreamEdge* e=cream_edge(s.node,i);
            if ((e->require & s.tokens)!=e->require || seen[e->target][s.tokens][s.tools]) continue;
            seen[e->target][s.tokens][s.tools]=1;
            queue[tail++]=(State){e->target,s.tokens,s.tools};
        }
    }
    return 0;
}

static int valid(void) {
    if (cream_cell(gCreamToolNodes[0])==cream_cell(gCreamToolNodes[1])) return 0;
    for (int i=0;i<2;i++) {
        int n=gCreamToolNodes[i];
        if (n>=CC_NODES || cream_cell(n)==cream_cell(gCreamWorld.entry_node)
            || cream_cell(n)==cream_cell(gCreamWorld.goal_node)) return 0;
        int content=gCreamWorld.content[n];
        if (gCreamWorld.stage[n]>3 || !(content&CC_CONTENT_CHEST) || (content&(CC_CONTENT_CACHE|CC_CONTENT_MISSION))) return 0;
    }
    return reachable();
}

int main(void) {
    for (int certificate=0;certificate<=1;certificate++) {
        int bad=0, fallbacks=0, stages[2][4]={{0}};
        for (unsigned seed=0;seed<4096;seed++) {
            int ok=certificate ? cream_generate_certified(seed) : cream_generate(seed);
            if (!ok || !valid()) {
                if (bad<6) printf("Failed seed %u, tools %u and %u\n",seed,gCreamToolNodes[0],gCreamToolNodes[1]);
                bad++;
                continue;
            }
            fallbacks+=gCreamWorld.fallback;
            for (int i=0;i<2;i++) stages[i][gCreamWorld.stage[gCreamToolNodes[i]]]++;
        }
        printf("%s %s, 4096 seeds, %d invalid, %d fallback\n",bad?"FAIL":"PASS",
               certificate?"certified Cream":"generated Cream",bad,fallbacks);
        for (int i=0;i<2;i++) printf("%s by stage  %d %d %d %d\n",i?"Astrolabe":"Map",
                                    stages[i][0],stages[i][1],stages[i][2],stages[i][3]);
        if (bad) return 1;
    }
    return 0;
}
