#!/usr/bin/env python3
"""Meta per map of Cambridge Battlecode 2026a: drafts, items, strategies, teleports.

    python scripts/meta/meta.py catalog --hours 12 --min-rating 1700   # public: ranked matches, drafts, results
    python scripts/meta/meta.py fetch --cookie-file work/meta/cookie.txt --limit 600   # summaries (signed in)
    python scripts/meta/meta.py console --limit 600    # or: a script to paste in the browser console
    python scripts/meta/meta.py import ~/Downloads/summaries-*.bin   # .bin from the console, .zip, .camstat
    python scripts/meta/meta.py build                   # -> work/meta/meta.html (+ meta_feed.json, meta_feed.h)
    python scripts/meta/meta.py update --cookie-file work/meta/cookie.txt   # catalog + fetch + build
    python scripts/meta/meta.py sync "C:\\Dev\\battlecode-meta-data"   # team: share through a private GitHub repository

Standard library only (Python 3.9+). Everything is written under work/meta/ (ignored by git).
See scripts/meta/README.md.
"""
import argparse
import glob
import gzip
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import api  # noqa: E402
from camstat import SummaryError, decode_raw  # noqa: E402
from features import FEATURES_VERSION, extract  # noqa: E402
from store import WORK, Store  # noqa: E402

UUID_LEN = 36


def iso(dt):
    return dt.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')


def since_from(args):
    if getattr(args, 'since', None):
        return args.since
    return iso(datetime.now(timezone.utc) - timedelta(hours=args.hours))


# ---- catalog (public) ---------------------------------------------------------------------------

def cmd_catalog(args, store=None, client=None):
    store = store or Store()
    client = client or api.Client()
    since = since_from(args)
    print(f'catalog: finished {",".join(args.kinds)} groups since {since}, both teams rated >= {args.min_rating}')
    kept = scanned = 0
    for kind in args.kinds:
        cursor, pages = None, 0
        while True:
            groups, cursor = client.groups(kind=kind, before=cursor)
            pages += 1
            stop = False
            for g in groups:
                if g['createdAt'] < since:
                    stop = True
                    break
                scanned += 1
                ratings = [s.get('ratingBefore') for s in g['sides']]
                ours = args.our_team and any(args.our_team.lower() in (s.get('teamName') or '').lower() for s in g['sides'])
                if not ours:
                    if kind == 'ranked' and min((r or 0) for r in ratings) < args.min_rating:
                        continue
                    if args.team and not any(args.team.lower() in (s.get('teamName') or '').lower() for s in g['sides']):
                        continue
                store.add_group(g)
                kept += 1
            if pages % 40 == 0:
                print(f'  {kind}: {pages} pages, {scanned} groups scanned, {kept} kept (at {groups[-1]["createdAt"] if groups else "?"})')
                store.commit()
            if stop or not cursor or (args.max_pages and pages >= args.max_pages):
                break
    store.commit()
    todo = store.groups_without_detail(args.min_rating if 'ranked' in args.kinds else 0, since, args.our_team)
    if args.max_groups:
        todo = todo[:args.max_groups]
    print(f'{scanned} groups scanned, {kept} kept; fetching {len(todo)} group details')

    def one(gid):
        try:
            return client.group_detail(gid)
        except Exception as e:  # keep going: a group can be retried by the next run
            print('  detail failed', gid, e)
            return None
    done = 0
    try:
        with ThreadPoolExecutor(args.workers) as ex:
            for d in ex.map(one, todo):
                if d:
                    store.add_detail(d)
                    done += 1
                    if done % 100 == 0:
                        store.commit()
                        print(f'  {done}/{len(todo)} details')
    finally:
        store.commit()
    print('catalog:', store.counts())


# ---- summaries ----------------------------------------------------------------------------------

def ingest(store, mid, data, keep_raw=True):
    """Store one summary and its features. Returns True when the summary decoded."""
    try:
        raw = decode_raw(data)
    except SummaryError as e:
        print(f'  bad summary {mid}: {e}')
        return False
    store.save_summary(mid, data, keep_raw=keep_raw)
    store.save_features(mid, FEATURES_VERSION, extract(data, raw))
    return True


def cmd_fetch(args, store=None, client=None):
    store = store or Store()
    cookie = api.read_cookie(args.cookie_file)
    client = client or api.Client(cookie=cookie)
    me = client.me()
    team = (me.get('currentTeam') or {}).get('name')
    print(f'signed in as {me.get("displayName")} ({team})')
    todo = store.missing_summaries(since=since_from(args) if args.since or args.hours else '', min_rating=args.min_rating,
                                   kinds=args.kinds, limit=args.limit, our_team=args.our_team)
    print(f'{len(todo)} summaries to download (download budget: 1200 per hour, burst 100)')
    t0 = time.time()
    ok = 0
    try:
        for i, mid in enumerate(todo, 1):
            data = client.summary(mid)
            if data is None:
                store.save_summary(mid, None)
            elif ingest(store, mid, data, keep_raw=not args.no_raw):
                ok += 1
            if i % 20 == 0:
                store.commit()
                rate = i / max(1, time.time() - t0) * 3600
                print(f'  {i}/{len(todo)} ({ok} ok, {rate:.0f}/h, budget left {client.download_remaining})')
            client.pace_downloads()
    finally:
        store.commit()
    print('fetch:', store.counts())


CONSOLE_JS = r"""// Cambridge Battlecode: download match summaries for scripts/meta (generated __DATE__).
// Paste in the browser console on https://2026a.battlecode.co.uk while signed in, keep the tab open.
// Follows the download budget (1200/h, burst 100). Saves __STEM__-partN.bin every 300 summaries (and the rest
// in __OUT__) in your Downloads; then run: python scripts/meta/meta.py import "~/Downloads/__STEM__*.bin"
(async () => {
  const ids = __IDS__;
  const sleep = ms => new Promise(s => setTimeout(s, ms));
  const parts = []; let ok = 0, missing = 0, remaining = null;
  const save = name => {
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(parts)); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
  };
  for (let i = 0; i < ids.length; i++) {
    let url = `/api/v1/matches/${ids[i]}/summary`;
    for (let tries = 0, unauthorized = 0; tries < 40; tries++) {
      const r = await fetch(url, {headers: {Accept: 'application/json'}});
      remaining = r.headers.get('x-ratelimit-remaining') ?? remaining;
      if (r.status === 429) { const w = +(r.headers.get('retry-after') || 30); console.log(`429: waiting ${w} s`); await sleep(1000 * w); continue; }
      if (r.status === 401) {  // happens for a few seconds now and then, even signed in
        if (++unauthorized >= 4) { console.log('Not signed in: sign in, then paste the script again.'); if (parts.length) save('__OUT__'); return; }
        await sleep(20000); continue;
      }
      if (r.status === 404) { missing++; break; }
      const j = await r.json();
      if (r.status === 202 && j.pollUrl) { url = j.pollUrl; await sleep(2000); continue; }
      if (j.status !== 'ready') { missing++; break; }
      const b = new Uint8Array(await fetch(j.url, {credentials: 'omit'}).then(x => x.arrayBuffer()));
      parts.push(new TextEncoder().encode(ids[i] + b.length.toString(16).padStart(8, '0')), b); ok++;
      break;
    }
    if ((i + 1) % 25 === 0) console.log(`${i + 1}/${ids.length}: ${ok} summaries, budget left ${remaining}`);
    if ((i + 1) % 300 === 0 && parts.length) { const name = `__STEM__-part${(i + 1) / 300}.bin`; save(name); parts.length = 0;
      console.log(`saved ${name} in your Downloads (allow multiple downloads if Chrome asks)`); }
    await sleep(remaining !== null && +remaining <= 3 ? 3100 : 200);
  }
  if (parts.length) { save('__OUT__'); console.log('saved __OUT__ in your Downloads'); }
  console.log(`done: ${ok} summaries, ${missing} unavailable. Import every saved file: python scripts/meta/meta.py import "~/Downloads/__STEM__*.bin"`);
})();
"""


def cmd_console(args, store=None):
    store = store or Store()
    todo = store.missing_summaries(since=since_from(args) if args.since or args.hours else '', min_rating=args.min_rating,
                                   kinds=args.kinds, limit=args.limit, our_team=args.our_team)
    stamp = datetime.now().strftime('%Y%m%d-%H%M')
    stem = f'summaries-{stamp}'
    js = (CONSOLE_JS.replace('__IDS__', json.dumps(todo)).replace('__OUT__', stem + '.bin').replace('__STEM__', stem)
          .replace('__DATE__', stamp))
    out = WORK / 'download_summaries.js'
    out.write_text(js, encoding='utf-8')
    print(f'{len(todo)} matches selected. Paste {out} in the browser console (signed in on '
          f'https://2026a.battlecode.co.uk), then: python scripts/meta/meta.py import ~/Downloads/{stem}*.bin')


def _iter_bin(data):
    i = 0
    while i + UUID_LEN + 8 <= len(data):
        mid = data[i:i + UUID_LEN].decode()
        size = int(data[i + UUID_LEN:i + UUID_LEN + 8], 16)
        i += UUID_LEN + 8
        yield mid, data[i:i + size]
        i += size


def _iter_inputs(paths):
    for p in paths:
        p = os.path.expanduser(p)
        if any(ch in p for ch in '*?['):  # Windows shells do not expand wildcards
            yield from _iter_inputs(sorted(glob.glob(p)))
            continue
        p = Path(p)
        if p.is_dir():
            yield from _iter_inputs(sorted(str(x) for x in p.rglob('*') if x.suffix in ('.zip', '.bin', '.camstat')))
            continue
        if p.suffix == '.zip':
            with zipfile.ZipFile(p) as z:
                for info in z.infolist():
                    name = Path(info.filename).name
                    if name.endswith('.camstat'):
                        mid = name.replace('match-', '').replace('.camstat', '')[-UUID_LEN:]
                        yield mid, z.read(info)
        elif p.suffix == '.bin':
            yield from _iter_bin(p.read_bytes())
        elif p.suffix == '.camstat':
            yield p.stem.replace('match-', '')[-UUID_LEN:], p.read_bytes()


def cmd_import(args, store=None):
    store = store or Store()
    ok = skipped = 0
    for i, (mid, data) in enumerate(_iter_inputs(args.paths), 1):
        if not args.all and store.match(mid) is None:
            skipped += 1
            continue
        if store.summary_status(mid) == 'ok' and not args.force:
            skipped += 1
            continue
        ok += ingest(store, mid, data, keep_raw=not args.no_raw)
        if i % 200 == 0:
            store.commit()
            print(f'  {i} read, {ok} imported')
    store.commit()
    print(f'import: {ok} imported, {skipped} skipped (already there, or not in the catalog: use --all)')
    print(store.counts())


SHARED_README = """Dossier partage de l'outil de meta (scripts/meta du depot battlecode-2026a).

- meta.html : l'interface, a jour au dernier "sync" de l'equipe. Double-cliquer pour l'ouvrir.
- meta_feed.json, meta_feed.h : le flux pour le bot.
- paquets/ : les resumes de matchs telecharges par chacun, avec les infos du catalogue.
  Ne pas les modifier, ni les renommer, ni les deplacer.
- catalogue/ : le catalogue de chacun (matchs, drafts, resultats), un fichier par membre.

Recuperer les donnees de l'equipe et partager les siennes (pull, commit et push compris) :
    python scripts/meta/meta.py sync "<chemin de ce dossier>"

Ne jamais mettre ici meta.sqlite (la base locale) ni cookie.txt (il donne acces a votre compte).
"""
BUNDLE_MAX = 1000


def _member_name(name):
    name = name or os.environ.get('USERNAME') or os.environ.get('USER') or 'membre'
    return re.sub(r'[^A-Za-z0-9_-]', '', name)[:20] or 'membre'


def _write_bundle(store, folder, mids, member):
    """One immutable ZIP: catalog rows (groups, matches) + the raw .camstat summaries."""
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    final = folder / f'{stamp}-{member}-{len(mids)}.zip'
    tmp = folder / (final.name + '.part')  # Google Drive and the other members never see a half-written bundle
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('catalog.json', json.dumps(store.export_rows(mids), separators=(',', ':')))
        for mid in mids:
            z.writestr(f'{mid}.camstat', store.load_summary(mid))
    os.replace(tmp, final)
    return final


GIT_IGNORE = "# Rebuilt by every member with meta.py sync: not shared through git.\nmeta.html\nmeta_feed.json\nmeta_feed.h\n*.part\n"


def _git(folder, *args, check=True):
    try:
        r = subprocess.run(['git', '-C', str(folder), *args], capture_output=True, text=True)
    except FileNotFoundError:
        sys.exit('error: git not found. Install Git, or use a Google Drive folder instead (see README).')
    if check and r.returncode != 0:
        raise RuntimeError(f'git {" ".join(args)}: {(r.stderr or r.stdout).strip()}')
    return r


def _git_branch(folder):
    """(local branch, remote branch or None when the GitHub repository is still empty)."""
    local = _git(folder, 'symbolic-ref', '--short', 'HEAD', check=False).stdout.strip() or 'main'
    heads = _git(folder, 'ls-remote', '--heads', 'origin', check=False)
    if heads.returncode != 0:
        raise RuntimeError('cannot reach the GitHub repository: ' + (heads.stderr or heads.stdout).strip())
    remote = [line.split('refs/heads/')[-1] for line in heads.stdout.splitlines() if 'refs/heads/' in line]
    return local, (local if local in remote else remote[0]) if remote else None


def _git_pull(folder):
    local, remote = _git_branch(folder)
    if remote:
        r = _git(folder, 'pull', '--rebase', 'origin', remote, check=False)
        if r.returncode != 0:
            raise RuntimeError('git pull failed: ' + (r.stderr or r.stdout).strip())
    return local, remote


def _git_push(folder, message):
    _git(folder, 'add', '-A')  # the data repository only holds paquets/, catalogue/, LISEZMOI.txt, .gitignore
    if not _git(folder, 'diff', '--cached', '--name-only').stdout.strip():
        return False
    _git(folder, 'commit', '-q', '-m', message)
    for attempt in range(4):
        local, remote = _git_branch(folder)
        r = _git(folder, 'push', '-q', 'origin', f'HEAD:{remote or local}', check=False)
        if r.returncode == 0:
            return True
        _git_pull(folder)  # someone pushed in between: their files never conflict with ours (one file per member)
    raise RuntimeError('git push failed: ' + (r.stderr or r.stdout).strip())


def cmd_sync(args, store=None):
    """Share summaries with the team through a shared folder: a clone of a private GitHub repository
    (pull, commit and push are done here) or a folder synced by Google Drive for desktop."""
    store = store or Store()
    path = args.shared or store.get('shared_folder')
    if not path:
        sys.exit('error: give the shared folder once, e.g. meta.py sync "C:\\Dev\\battlecode-meta-data"')
    shared = Path(os.path.expanduser(path))
    if not shared.exists():
        if not shared.parent.exists():
            sys.exit(f'error: {shared.parent} not found: check the path.')
        shared.mkdir()
    store.put('shared_folder', str(shared))
    use_git = (shared / '.git').exists() and not args.no_git
    print(f'shared folder: {shared}' + (' (git)' if use_git else ''))
    if use_git:
        try:
            _git_pull(shared)
        except RuntimeError as e:
            sys.exit(f'error: {e}')
        if not (shared / '.gitignore').exists():
            (shared / '.gitignore').write_text(GIT_IGNORE, encoding='utf-8')
    bundles = shared / 'paquets'
    bundles.mkdir(exist_ok=True)
    if not (shared / 'LISEZMOI.txt').exists():
        (shared / 'LISEZMOI.txt').write_text(SHARED_README, encoding='utf-8')

    # 1. Summaries waiting in the Downloads folder (from the console script).
    if not args.no_downloads:
        downloads = Path(os.path.expanduser(args.downloads))
        files = sorted(downloads.glob('summaries-*.bin')) if downloads.is_dir() else []
        if files:
            print(f'1. {len(files)} file(s) summaries-*.bin in {downloads}')
            cmd_import(argparse.Namespace(paths=[str(f) for f in files], all=False, force=False, no_raw=False), store)

    # 2. The others' catalogs (drafts and results of every match they know), then their bundles of summaries.
    catalogs = shared / 'catalogue'
    catalogs.mkdir(exist_ok=True)
    member = _member_name(args.name or store.get('member_name'))
    store.put('member_name', member)
    seen_cat = store.get('synced_catalogs', {})
    for c in sorted(catalogs.glob('*.json.gz')):
        stamp = f'{c.stat().st_size}-{int(c.stat().st_mtime)}'
        if c.name == f'{member}.json.gz' or seen_cat.get(c.name) == stamp:
            continue
        try:
            before = store.counts()['matches']
            store.import_rows(json.loads(gzip.decompress(c.read_bytes())))
            seen_cat[c.name] = stamp
            store.put('synced_catalogs', seen_cat)
            store.commit()
            print(f'2. catalogue/{c.name}: {store.counts()["matches"] - before} new matches')
        except (OSError, ValueError, EOFError) as e:
            print(f'2. catalogue/{c.name} skipped for now ({e}): Google Drive may still be downloading it')
    seen = store.get('synced_bundles', {})
    shared_ids, pulled = set(), 0
    for b in sorted(bundles.glob('*.zip')):
        try:
            with zipfile.ZipFile(b) as z:
                names = [n for n in z.namelist() if n.endswith('.camstat')]
                ids = {Path(n).stem for n in names}
                if seen.get(b.name) == b.stat().st_size:
                    shared_ids |= ids
                    continue
                store.import_rows(json.loads(z.read('catalog.json')))
                new = 0
                for name in names:
                    mid = Path(name).stem
                    if store.summary_status(mid) != 'ok':
                        new += ingest(store, mid, z.read(name))
                shared_ids |= ids
                seen[b.name] = b.stat().st_size
                store.put('synced_bundles', seen)
                store.commit()
                pulled += new
                print(f'2. {b.name}: {new} new summaries')
        except (zipfile.BadZipFile, KeyError, ValueError, OSError) as e:
            print(f'2. {b.name} skipped for now ({e}): Google Drive may still be downloading it')
    print(f'2. {pulled} summaries received from the team')

    # 3. Ours that nobody has shared yet, and our catalog (one file per member, rewritten when it grew).
    mine = [mid for mid in store.shareable_summaries() if mid not in shared_ids]
    for k in range(0, len(mine), BUNDLE_MAX):
        chunk = mine[k:k + BUNDLE_MAX]
        b = _write_bundle(store, bundles, chunk, member)
        seen[b.name] = b.stat().st_size
        store.put('synced_bundles', seen)
        store.commit()
        print(f'3. shared {len(chunk)} summaries in paquets/{b.name}')
    if not mine:
        print('3. no new summaries to share')
    counts = store.counts()
    if store.get('catalog_shared') != counts['matches'] or not (catalogs / f'{member}.json.gz').exists():
        tmp = catalogs / f'{member}.json.gz.part'
        tmp.write_bytes(gzip.compress(json.dumps(store.export_all_rows(), separators=(',', ':')).encode()))
        os.replace(tmp, catalogs / f'{member}.json.gz')
        store.put('catalog_shared', counts['matches'])
        print(f'3. shared our catalog ({counts["matches"]} matches) in catalogue/{member}.json.gz')
    store.commit()
    print(counts)
    if use_git:
        try:
            if _git_push(shared, f'meta: {member} +{len(mine)} summaries, catalog {counts["matches"]} matches'):
                print('3. pushed to GitHub')
        except RuntimeError as e:
            print(f'warning: {e}. Your files stay in {shared}: run sync again later to push them.')

    # 4. The team's interface, in the shared folder.
    if not args.no_build:
        cmd_build(args, store)
        out = Path(args.out).parent
        for name in ('meta.html', 'meta_feed.json', 'meta_feed.h'):
            shutil.copyfile(out / name, shared / name)
        print(f'4. interface for the team: {shared / "meta.html"}')


def cmd_status(args, store=None):
    store = store or Store()
    print(json.dumps(store.counts(), indent=1))
    rows = store.db.execute("SELECT map, COUNT(*) n, SUM(f.match_id IS NOT NULL) s FROM matches m "
                            "LEFT JOIN features f ON f.match_id=m.id GROUP BY map ORDER BY n DESC").fetchall()
    for r in rows:
        print(f'  {r["map"]:14} {r["n"]:6} matches, {r["s"] or 0:5} with summary')


def cmd_build(args, store=None):
    import build
    build.build(args, store or Store())


def cmd_update(args):
    store = Store()
    cmd_catalog(args, store)
    if api.read_cookie(args.cookie_file):
        cmd_fetch(args, store)
    else:
        print('no cookie: skipping summaries (see README.md, or use the console command)')
    cmd_build(args, store)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    def window(p, hours=24, rating=1700):
        p.add_argument('--our-team', default='Hidden Wolves',
                       help='our team (part of its name): always collected, whatever its rating (default: Hidden Wolves)')
        p.add_argument('--hours', type=float, default=hours, help=f'look back this many hours (default {hours})')
        p.add_argument('--since', help='ISO date instead of --hours, e.g. 2026-10-18T00:00')
        p.add_argument('--min-rating', type=float, default=rating, help=f'both teams rated at least this (default {rating})')
        p.add_argument('--kinds', type=lambda s: s.split(','), default=['ranked'], help='ranked (default) or ranked,unranked')

    p = sub.add_parser('catalog', help='public API: match groups, maps, drafts, results, ratings')
    window(p, hours=12)
    p.add_argument('--team', help='only groups of this team (substring of its name)')
    p.add_argument('--max-pages', type=int, default=0)
    p.add_argument('--max-groups', type=int, default=0, help='at most this many group details (best rated first)')
    p.add_argument('--workers', type=int, default=4)
    p.set_defaults(func=cmd_catalog)

    for name, func, helptext in (('fetch', cmd_fetch, 'download summaries (needs --cookie-file or BC_COOKIE)'),
                                 ('console', cmd_console, 'write a browser-console script that downloads summaries')):
        p = sub.add_parser(name, help=helptext)
        window(p, hours=0, rating=0)
        p.add_argument('--limit', type=int, default=600, help='at most this many matches (default 600, best rated first)')
        if name == 'fetch':
            p.add_argument('--cookie-file', help='file holding the Cookie header of a signed-in browser (see README)')
            p.add_argument('--no-raw', action='store_true', help='keep only the extracted features, not the .camstat files')
        p.set_defaults(func=func)

    p = sub.add_parser('import', help='import summaries: .bin (console), .zip (Match Database), .camstat, folders')
    p.add_argument('paths', nargs='+')
    p.add_argument('--all', action='store_true', help='also matches missing from the catalog (no team names, no ratings)')
    p.add_argument('--force', action='store_true')
    p.add_argument('--no-raw', action='store_true')
    p.set_defaults(func=cmd_import)

    p = sub.add_parser('build', help='statistics -> work/meta/meta.html, meta_feed.json, meta_feed.h')
    import build
    build.add_arguments(p)
    p.set_defaults(func=cmd_build)

    p = sub.add_parser('update', help='catalog + fetch (if a cookie is configured) + build')
    window(p, hours=12)
    p.add_argument('--team')
    p.add_argument('--max-pages', type=int, default=0)
    p.add_argument('--max-groups', type=int, default=0)
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--cookie-file')
    p.add_argument('--limit', type=int, default=600)
    p.add_argument('--no-raw', action='store_true')
    build.add_arguments(p, defaults_only=True)
    p.set_defaults(func=lambda a: cmd_update(a))

    p = sub.add_parser('sync', help='team: share summaries through a GitHub repository clone (or a Google Drive folder)')
    p.add_argument('shared', nargs='?', help='clone of the data repository, e.g. "C:\\Dev\\battlecode-meta-data" (remembered)')
    p.add_argument('--name', help='your name in the shared file names (default: your Windows user name; remembered)')
    p.add_argument('--downloads', default='~/Downloads', help='where the console script saves its files (default ~/Downloads)')
    p.add_argument('--no-downloads', action='store_true', help='do not import summaries-*.bin from the Downloads folder')
    p.add_argument('--no-build', action='store_true', help='do not rebuild the interface')
    p.add_argument('--no-git', action='store_true', help='never run git, even when the shared folder is a git clone')
    build.add_arguments(p)
    p.set_defaults(func=cmd_sync)

    p = sub.add_parser('status', help='what is in the local database')
    p.set_defaults(func=cmd_status)

    for stream in (sys.stdout, sys.stderr):  # Windows consoles: never crash on a team name
        try:
            stream.reconfigure(errors='replace')
        except (AttributeError, ValueError):
            pass
    args = ap.parse_args(argv)
    try:
        args.func(args)
    except api.AuthError as e:
        sys.exit(f'error: {e}')
    except KeyboardInterrupt:
        sys.exit('interrupted: what was downloaded so far is kept, run the command again to continue')


if __name__ == '__main__':
    main()
