#pragma once
#include "common.h"
#include <array>
#include <cstdint>
#include <vector>
#include <map>
#include <string>

// Static description of a physical camp group plus what this champion
// last observed about it. Vision is not shared, so each bot keeps its own.
struct Group {
    bc::map::camp_group obj;
    std::vector<vec2> spawns;
    std::vector<float> baseHp, baseStr;
    bc::bitboard tiles;
    vec2 center{0, 0};
    int gems = 0, gold = 0, respawn = 40, n = 0;
    float hp = 0, str = 0;
    bool mono = false;
    int nElk = 0;
    float maxStr = 0;  // strongest member: groups of elks at most are worn down in waves (tune-recall)
    int dHome = 9999, dEnemy = 9999, dAltar = 9999;

    // 0 unknown (assumed alive), 1 alive, 2 reward available, 3 respawning
    int status = 0;
    int respawnAt = 0, seen = -1000, rallyFail = -1000, stuckFail = -1000;
    std::vector<float> memberHp;
    explicit Group(bc::map::camp_group g);
    float aliveHp() const;
    float aliveStr() const;
    float killDamage(float dps, bool fresh) const;
    bool wolves() const { return nElk == 0 && !mono && maxStr > 0 && maxStr <= 20.0f; }  // tune-wolf
};

// Snapshot of a visible camp. Handles stay valid; values are refreshed
// after our own actions because a killed camp can no longer be queried.
struct CampView {
    bc::camp unit;
    vec2 pos;
    float hp, maxHp, str;
    int group;
    int range = 3;       // the camp's attack range (elk 4, monolith 5): only the retreat uses it (tune-recall)
    bool awake = false;  // engine state (tune-recall): a damaged camp keeps its damage once asleep
};

struct Sighting {
    vec2 pos;
    int round;
};

struct Enemy {
    bc::champion unit;
    vec2 pos;
    float hp, maxHp, str, focus;
    int range, gems;
    bool linked;  // enemy Cassi: her death takes Issac too
    bc::champion_type kind;
};

// Shared memory: bytes 0..5 one per body (target + 1, 0x80 = capturing,
// 0x7F = unavailable), byte 6 squad target + 1, byte 7 capture announcement.
class Bot {
public:
    void turn();

private:
    // Static map knowledge.
    bool ready = false;
    bool wolfMap = false;  // tune-wolf: tactics().wolfPairs, read once at init
    int W = 0, H = 0, rank = 0, bodies = 0;
    bc::champion_type type{};
    bool ranged = false, focusMain = false, isTavi = false, isVarg = false, melee = true;
    bc::bitboard terrain, altarGoals, homeTiles;
    std::vector<vec2> altars;
    std::vector<Group> groups;
    std::vector<std::int16_t> lookup;  // spawn tile -> group * 16 + member
    std::vector<bc::champion> allies;
    std::vector<bc::champion_type> allyTypes;
    bc::distance_field homeField, altarField, enemyField;
    vec2 homeCenter{0, 0}, enemyCenter{0, 0};

    // Per-turn state.
    int round = 0;
    bool walked = false;
    bc::bitboard visible;
    std::vector<CampView> camps;
    std::vector<Enemy> enemies;
    std::vector<Enemy> campers;  // enemy champions on their own spawn: not fought, but they can hit us
    std::vector<bc::champion> visAllies;
    std::vector<Sighting> sightings;
    std::array<std::uint8_t, 8> mem{};

    // Persistent intent.
    int target = -1, lastSelect = -100, stuck = 0, captureGroup = -1;
    int lastAction = 0, lastGems = 0, lastAnnounce = 0, rallyWait = 0, rallyGroup = -1;
    bool recovering = false, typeKnown = true;
    vec2 lastPos{-1, -1};

    void turnInner();
    const char* mode = "other";
    std::map<std::string, int> modeCount;  // debug builds only
    void init();
    void observe();
    void shop();
    void publish(int value);
    void publishTarget();
    void announceCapture(int group);
    float campDps(bc::champion_type t) const;
    float myCampDps() const;
    bool usable(int g) const;
    float myLife() const;
    int pickTarget(bool force);
    int squadTarget(bool force);
    int pickGroup(bool team, int exclude);
    bool farm(int g);
    bool capture(int g);
    bool deposit();
    bool expedition();
    int assistCell = -1, assistCommitUntil = -100, assistCooldown = -100;
    void dumpStep();
    int expSeen = -1;
    bool inExpedition = false;  // false = the way to the altar stayed blocked for a while: carry on farming instead
    bool fightEnemies();
    bool assist();
    bool fightBack();
    bool retreat();
    bool castAbilities(bool enemiesFirst, bool champsOnly = false);
    bool basicAttack(bool champsOnly = false);
    bool fallBack(vec2 pursuer);
    float localRatio(vec2 at, int rad) const;
    float prevHp = 0;
    // tune-prismsafe death trace: Prism's last 32 turns.
    struct PsRec { int round = -1, hp = 0, gems = 0, near = 0, closest = 99, kinds = 0; bool stun = false; const char* mode = ""; };
    std::array<PsRec, 32> psHist{};
    bool psAlive = false;
    void psRecord();
    void psDeath();
    vec2 stallPos{-9, -9};
    int stallSince = 0;
    int watchdogs = 0;
    int shardsBought = 0;
    std::array<vec2, 20> posHist{};
    int posHistN = 0, lastOscRound = -100;
    std::array<std::string, 8> modeHist{};
    int depositBlocked = 0, depositSkipUntil = -100;
    bool forceStepOk = true;
    bool deferredCapture = false, noSquadWrite = false;
    std::vector<int> planCycle;  // recorded squad route as group indices (maps/<map>.h)
    int captureSince = -100, captureStart = -100, captureWatched = -1;
    int lastFallback = -100;
    int fightUntil = -100, fleeUntil = -100;
    float stanceBias() const;
    int avoidUntil = -100;
    vec2 avoidAt{-100, -100};
    void markRetreat(vec2 threat);
    int cellSize = 8, cellCols = 13;
    void callAllies(vec2 at);
    vec2 cellCenter(int cell) const;
    int hurtRound = -100;
    // Shared focus target (tune-focus, E34): byte 6 = 250 + k, k the index of an enemy body in enemyIds (the handle ids of
    // every enemy champion, sorted: the same list for every ally, vision or not).
    std::vector<int> enemyIds;
    std::vector<bc::champion> enemyUnits;          // the same bodies, in the same order
    int lastContact = -100;                         // last round we were in contact with an enemy
    int focusId = -1;                               // handle id of the shared target this turn, or -1
    int focusCodeSeen = -1, focusCodeSince = -100;  // local age of the code in byte 6
    std::uint8_t squadMem = 0;                      // squad target (1..249) kept while a focus code holds byte 6
    std::array<int, 8> enemyLastSeen{};             // round each enemy index was last seen by us
    void updateFocus();
    bool prismBank(int gems, int teamGems, int dAltar) const;
    int focusIdx() const;                           // index of the shared target in `enemies`, or -1
    int chooseFocus() const;                        // enemy index k to share, or -1
    void writeByte6(std::uint8_t v);
    bool recallWatch = false;      // recalling at the last turn (trace R, tune-recall)
    float exitNeed(vec2 p) const;  // health needed to walk out of reach of the awake camps (tune-recall)
    bool woundedElk(int g) const;  // elk group damaged and still alive: the team comes back to it (tune-recall)
    int healWait = 0;  // turns spent waiting on the spawn to heal (one is enough: it heals to full at turn end)
    bool stepTo(const bc::bitboard& goals, bool allowDash, bool safe);
    // tune-pf: line of sight. Tiles that see `t` within `r` tiles (vision is symmetric shadowcasting over walls and bushes),
    // walkable, cached per (tile, radius). A Chebyshev ring also holds tiles behind a wall, from which nothing can be hit.
    bc::bitboard losWalls;
    std::map<int, bc::bitboard> sightCache;
    const bc::bitboard& sight(vec2 t, int r);
    bc::bitboard sightOr(vec2 t, int r);  // sight(), or the old ring when no tile sees t
    bool lastStepFar = false;                // the last stepTo found no route to any goal (walls, holes, camps in the way)
    int lastHere = -1, lastStepRound = -1;   // idle trace: route distance seen by the last stepTo, and its round
    char lastWhy = '?';                      // idle trace: why the last stepTo did not step (B occupied, D danger, N none)
    int noRouteUntil = -100;                 // no route to any altar tile until then: deposit() refuses at once
    float tileDanger(vec2 p) const;
    void refresh();
};
