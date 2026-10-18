"""Small client for the public Battlecode 2026a API, with an on-disk cache for finished match groups.
Outputs (cache, JSON results, generated browser scripts) go to work/api/ (ignored by git)."""
import json, os, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

BASE = 'https://2026a.battlecode.co.uk/api/v1'
OUR_ID = '0de32b86-5bad-4f5a-be64-a729408f1f35'
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
HERE = os.path.join(ROOT, 'work', 'api')
os.makedirs(HERE, exist_ok=True)
CACHE = os.path.join(HERE, 'cache')
os.makedirs(CACHE, exist_ok=True)
CHAMPS = ['ryth', 'vesper', 'vendetta', 'cassi&issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']


def get(path, raw=False, tries=5):
    url = BASE + path
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'hidden-wolves-analysis'}), timeout=60) as r:
                data = r.read()
            return data if raw else json.loads(data)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if isinstance(e, urllib.error.HTTPError) and e.code in (400, 404):
                raise
            time.sleep(2 * (i + 1))
    raise RuntimeError('failed: ' + url)


def ladder():
    teams, page = [], 1
    while True:
        d = get(f'/ladder?page={page}&pageSize=50&category=all')
        teams += d['teams']
        if page >= d.get('pages', 1):
            return teams
        page += 1


def groups_since(team, since, max_groups=10 ** 6, kind=None):
    """Finished groups of a team created after `since` (aware datetime), newest first."""
    out, before = [], None
    while len(out) < max_groups:
        q = f'/match-groups?scope=all&team={team}&status=finished' + (f'&kind={kind}' if kind else '') + (f'&before={before}' if before else '')
        d = get(q)
        for g in d['groups']:
            if parse(g['createdAt']) < since:
                return out
            out.append(g)
        if not d.get('more') or not d['groups']:
            return out
        last = d['groups'][-1]
        before = f"{last['createdAt']}_{last['id']}"
    return out[:max_groups]


def group_detail(gid):
    f = os.path.join(CACHE, gid + '.json')
    if os.path.exists(f):
        with open(f, encoding='utf-8') as fh:
            return json.load(fh)
    d = get(f'/match-groups/{gid}')
    with open(f, 'w', encoding='utf-8') as fh:
        json.dump(d, fh)
    return d


def details(gids, workers=8):
    with ThreadPoolExecutor(workers) as ex:
        return list(ex.map(group_detail, gids))


def parse(ts):
    return datetime.fromisoformat(ts.replace('Z', '+00:00'))


def days_ago(n):
    return datetime.now(timezone.utc) - timedelta(days=n)


JS_TEMPLATE = r'''// Replay bundles need a signed-in session. Handles "status":"pending" bundles. Paste in the Chrome console on
// https://2026a.battlecode.co.uk while signed in. Polls pollUrl until the zip is ready; waits 30 s on HTTP 429.
(async () => {
  const ids = IDS;
  const sleep = ms => new Promise(s => setTimeout(s, ms));
  const parts = []; let ok = 0;
  for (let i = 0; i < ids.length; i++) {
    let url = '/api/v1/matches/' + ids[i] + '/bundle';
    for (let tries = 0; tries < 40; tries++) {
      const r = await fetch(url);
      if (r.status === 429) { console.log('429, waiting 30 s'); await sleep(30000); continue; }
      if (!r.ok) { console.log('HTTP', r.status, ids[i]); break; }
      const b = new Uint8Array(await r.arrayBuffer());
      if (b[0] === 0x50 && b[1] === 0x4b) {  // "PK": a zip, the replay is ready
        parts.push(new TextEncoder().encode(ids[i] + b.length.toString(16).padStart(8, '0')), b); ok++; break;
      }
      const j = JSON.parse(new TextDecoder().decode(b));
      if (j.pollUrl) url = j.pollUrl;
      console.log('pending', ids[i].slice(0, 8), '- retry in', (j.retryAfter || 2), 's');
      await sleep(1000 * Math.max(2, j.retryAfter || 2));
    }
    console.log(`${i + 1}/${ids.length} ok ${ok}`);
    await sleep(1500);
  }
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob(parts));
  a.download = 'OUTNAME';
  document.body.appendChild(a); a.click();
  console.log('done', ok, 'replays');
})();
'''


def download_js(ids, outname):
    """Browser-console script that downloads these match bundles into one OUTNAME file (split it with place_replays.py)."""
    return JS_TEMPLATE.replace('IDS', json.dumps(list(ids))).replace('OUTNAME', outname)
