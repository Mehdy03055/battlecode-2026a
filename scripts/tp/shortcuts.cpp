// Teleport-crystal shortcuts per map (sprint 2, 23/10). Reads docs/maps/v100/<map>.txt files (tune-mapdump format).
// A crystal lands up to 3 tiles away (Chebyshev), ignoring terrain, after a channel of 3 turn ends: a jump t -> t'
// saves walk(t, t') - COST rounds (COST = 4: 3 channel turns + 1, as in the bot).
// Routes: spawn -> group, group -> altar, altar -> group, group <-> its 3 nearest groups, spawn -> altar.
// For each route (S -> T): walk = d(S, T); best one-jump route = min over (t, t') of dS(t) + COST + dT(t').
//   "path" gain: t restricted to tiles on a shortest walking path (what a greedy walker that checks the 48 landings
//   around it each step finds); "opt" gain: any t.
// Usage: shortcuts G file.txt... ; prints one block per map.
#include <algorithm>
#include <cstring>
#include <cstdlib>
#include <cstdio>
#include <deque>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
static const int COST = 4, FAR = 1 << 29;
static int TOP = 5;
static bool campsWalk = false;  // CAMPS_WALK=1: camps of other groups do not block (killed)
struct P { int x, y; };
int W, H;
vector<string> g;
vector<char> walk;  // walkable and landable
int id(int x, int y) { return y * W + x; }
vector<int> bfs(const vector<int>& roots) {
    vector<int> d(W * H, FAR);
    deque<int> q;
    for (int r : roots) if (walk[r] && d[r]) { d[r] = 0; q.push_back(r); }
    while (!q.empty()) {
        int c = q.front(); q.pop_front();
        int cx = c % W, cy = c / W;
        for (int dx = -1; dx <= 1; ++dx) for (int dy = -1; dy <= 1; ++dy) {
            int x = cx + dx, y = cy + dy;
            if ((!dx && !dy) || x < 0 || y < 0 || x >= W || y >= H) continue;
            int n = id(x, y);
            if (!walk[n] || d[n] <= d[c] + 1) continue;
            d[n] = d[c] + 1; q.push_back(n);
        }
    }
    return d;
}
struct Route { string name; vector<int> S, T; };
struct Best { int gain = 0, t = -1, u = -1, walkLen = 0; };
int main(int argc, char** argv) {
    int G = atoi(argv[1]);
    if (getenv("TOP")) TOP = atoi(getenv("TOP"));
    campsWalk = getenv("CAMPS_WALK") != nullptr;
    for (int a = 2; a < argc; ++a) {
        ifstream f(argv[a]);
        string line, mapname = argv[a];
        mapname = mapname.substr(mapname.find_last_of('/') + 1); mapname = mapname.substr(0, mapname.size() - 4);
        getline(f, line);
        sscanf(line.c_str(), "MAP %dx%d", &W, &H);
        vector<vector<P>> groups; vector<int> ggems, ggold;
        g.clear();
        while (getline(f, line)) {
            if (line.rfind("group", 0) == 0) {
                vector<P> v; int gems = 0, gold = 0;
                sscanf(line.c_str(), "group %*d gems=%d gold=%d", &gems, &gold);
                size_t k = line.find(':');
                stringstream ss(line.substr(k + 1)); string tok;
                while (ss >> tok) { P p; sscanf(tok.c_str() + 2, "%d,%d", &p.x, &p.y); v.push_back(p); }
                groups.push_back(v); ggems.push_back(gems); ggold.push_back(gold);
            } else if ((int)line.size() == W && (int)g.size() < H && line.find(' ') == string::npos) g.push_back(line);
        }
        if ((int)g.size() != H) { fprintf(stderr, "%s: bad grid\n", argv[a]); continue; }
        walk.assign(W * H, 0);
        vector<int> spawnS, altarT;
        for (int y = 0; y < H; ++y) for (int x = 0; x < W; ++x) {
            char c = g[y][x];
            walk[id(x, y)] = !(c == '#' || c == 'o' || c == 'A' || c == 'E' || (!campsWalk && strchr("KGgWML", c)));
            if (c == 'S') spawnS.push_back(id(x, y));
        }
        auto ring = [&](const vector<P>& v, int r) {
            set<int> s;
            for (auto p : v) for (int dx = -r; dx <= r; ++dx) for (int dy = -r; dy <= r; ++dy) {
                int x = p.x + dx, y = p.y + dy;
                if (x >= 0 && y >= 0 && x < W && y < H && walk[id(x, y)]) s.insert(id(x, y));
            }
            return vector<int>(s.begin(), s.end());
        };
        vector<P> alts;
        for (int y = 0; y < H; ++y) for (int x = 0; x < W; ++x) if (g[y][x] == 'A') alts.push_back({x, y});
        altarT = ring(alts, 1);
        int ng = groups.size();
        vector<vector<int>> gt(ng);
        for (int i = 0; i < ng; ++i) gt[i] = ring(groups[i], 1);
        auto gname = [&](int i) { char b[64]; snprintf(b, 64, "g%d(%d,%d)", i, groups[i][0].x, groups[i][0].y); return string(b); };
        vector<Route> routes;
        for (int i = 0; i < ng; ++i) routes.push_back({"spawn->" + gname(i), spawnS, gt[i]});
        for (int i = 0; i < ng; ++i) if (ggems[i] > 0) routes.push_back({gname(i) + "->altar", gt[i], altarT});
        for (int i = 0; i < ng; ++i) routes.push_back({"altar->" + gname(i), altarT, gt[i]});
        routes.push_back({"spawn->altar", spawnS, altarT});
        vector<vector<int>> gd(ng);
        for (int i = 0; i < ng; ++i) gd[i] = bfs(gt[i]);
        for (int i = 0; i < ng; ++i) {
            vector<pair<int, int>> nb;
            for (int j = 0; j < ng; ++j) if (j != i) {
                int m = FAR; for (int t : gt[j]) m = min(m, gd[i][t]);
                nb.push_back({m, j});
            }
            sort(nb.begin(), nb.end());
            for (int k = 0; k < 3 && k < (int)nb.size(); ++k) routes.push_back({gname(i) + "->" + gname(nb[k].second), gt[i], gt[nb[k].second]});
        }
        // per route: best path gain and best opt gain
        struct Hit { int gain, opt, t, u; string route; int len; };
        vector<Hit> hits;
        int nroutes = 0;
        for (auto& r : routes) {
            if (r.S.empty() || r.T.empty()) continue;
            auto dS = bfs(r.S), dT = bfs(r.T);
            int L = FAR; for (int s : r.S) L = min(L, dT[s]);
            ++nroutes;
            Best bp, bo;
            for (int t = 0; t < W * H; ++t) {
                if (!walk[t] || dS[t] >= FAR) continue;
                int tx = t % W, ty = t / W;
                int bu = -1, bdu = FAR;
                for (int dx = -3; dx <= 3; ++dx) for (int dy = -3; dy <= 3; ++dy) {
                    int x = tx + dx, y = ty + dy;
                    if (x < 0 || y < 0 || x >= W || y >= H) continue;
                    int u = id(x, y);
                    if (!walk[u] || dT[u] >= bdu) continue;
                    bdu = dT[u]; bu = u;
                }
                if (bu < 0) continue;
                int len = dS[t] + COST + bdu;
                int gain = (L >= FAR ? 999 : L) - len;
                if (gain > bo.gain) bo = {gain, t, bu, L};
                bool onPath = L < FAR ? dS[t] + dT[t] == L : true;
                int pg = dT[t] >= FAR ? 999 : dT[t] - COST - bdu;  // greedy walker standing on t
                if (onPath && pg > bp.gain) bp = {pg, t, bu, L};
            }
            if (bp.gain >= G || bo.gain >= G)
                hits.push_back({bp.gain, bo.gain, bp.t >= 0 ? bp.t : bo.t, bp.t >= 0 ? bp.u : bo.u, r.name, L >= FAR ? -1 : L});
        }
        // cluster the jumps (path gains first)
        sort(hits.begin(), hits.end(), [](const Hit& a, const Hit& b) { return max(a.gain, 0) * 1000 + a.opt > max(b.gain, 0) * 1000 + b.opt; });
        struct Cl { int t, u, gain, opt; vector<string> routes; };
        vector<Cl> cls;
        auto ch = [&](int a, int b) { return max(abs(a % W - b % W), abs(a / W - b / W)); };
        int pathRoutes = 0;
        for (auto& h : hits) {
            if (h.gain >= G) ++pathRoutes;
            bool done = false;
            for (auto& c : cls) if (ch(c.t, h.t) <= 3 && ch(c.u, h.u) <= 3) { c.routes.push_back(h.route); c.gain = max(c.gain, h.gain); c.opt = max(c.opt, h.opt); done = true; break; }
            if (!done) cls.push_back({h.t, h.u, h.gain, h.opt, {h.route}});
        }
        int pathCl = 0; for (auto& c : cls) if (c.gain >= G && c.gain < 999) ++pathCl;
        set<string> jumpOnly;  // groups no walking route reaches (holes and walls; camps of other groups count as walls)
        for (auto& h : hits) if (h.len < 0) { auto k = h.route.find("->"); string a = h.route.substr(0, k), b = h.route.substr(k + 2);
            if (a.rfind("spawn", 0) == 0 || a.rfind("altar", 0) == 0) jumpOnly.insert(b); }
        printf("== %s %dx%d groups=%d routes=%d | routes gaining >= %d on the walking path: %d (any detour: %zu) | shortcuts: %d on path (%zu with detours)\n",
               mapname.c_str(), W, H, ng, nroutes, G, pathRoutes, hits.size(), pathCl, cls.size());
        if (!jumpOnly.empty()) { printf("  jump-only groups (no walking route):"); for (auto& j : jumpOnly) printf(" %s", j.c_str()); printf("\n"); }
        int shown = 0;
        for (auto& c : cls) {
            if (c.gain >= 999 || c.opt >= 900) continue;
            if (shown++ >= TOP) break;
            printf("  gain %3d (opt %3d)  (%d,%d) -> (%d,%d)  routes %zu:", c.gain, c.opt, c.t % W, c.t / W, c.u % W, c.u / W, c.routes.size());
            for (size_t k = 0; k < c.routes.size() && k < 4; ++k) printf(" %s", c.routes[k].c_str());
            if (c.routes.size() > 4) printf(" ...");
            printf("\n");
        }
    }
}
