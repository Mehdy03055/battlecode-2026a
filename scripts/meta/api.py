"""HTTP client for the Cambridge Battlecode 2026a site (standard library only).

Public endpoints (no sign-in): ladder, match groups, match details.
Signed-in endpoints (match summaries): need the browser's Cookie header, see README.md.
The client follows Retry-After on HTTP 429 and paces itself on the download budget headers.
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = 'https://2026a.battlecode.co.uk'
API = BASE + '/api/v1'
USER_AGENT = 'hidden-wolves-meta/1.0 (+https://github.com/Mehdy03055/battlecode-2026a)'


class AuthError(RuntimeError):
    pass


class Client:
    def __init__(self, cookie=None, verbose=True):
        self.cookie = cookie.strip() if cookie else None
        self.verbose = verbose
        self.download_remaining = None  # x-ratelimit-remaining of the 'download' budget
        self.download_window = None

    def log(self, *a):
        if self.verbose:
            print(*a, flush=True)

    def _request(self, url, accept='application/json', auth=False, tries=6):
        headers = {'User-Agent': USER_AGENT, 'Accept': accept}
        if auth:
            if not self.cookie:
                raise AuthError('This download needs a signed-in session: pass --cookie-file (see README.md).')
            headers['Cookie'] = self.cookie
        last = None
        unauthorized = 0
        for attempt in range(tries):
            req = urllib.request.Request(url, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    if r.headers.get('x-ratelimit-budget') == 'download':
                        self.download_remaining = _int(r.headers.get('x-ratelimit-remaining'))
                        self.download_window = _int(r.headers.get('x-ratelimit-window'))
                    return r.status, r.read(), r.headers
            except urllib.error.HTTPError as e:
                body = e.read()
                if e.code == 429:
                    wait = _retry_after(e.headers.get('Retry-After'), 30)
                    self.log(f'  HTTP 429 (rate limit), waiting {wait} s')
                    time.sleep(wait)
                    continue
                if e.code == 401:
                    # The site answers 401 for a few seconds now and then even with a valid session.
                    unauthorized += 1
                    if not auth or unauthorized >= 3:
                        raise AuthError('Not signed in (HTTP 401). Refresh the cookie: see README.md.')
                    time.sleep(20)
                    continue
                if e.code in (400, 403, 404):
                    return e.code, body, e.headers
                last = e
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                last = e
            time.sleep(min(30, 2 * (attempt + 1)))
        raise RuntimeError(f'request failed: {url} ({last})')

    def get_json(self, path, auth=False):
        status, body, _ = self._request(API + path, auth=auth)
        if status != 200:
            raise RuntimeError(f'HTTP {status} for {path}: {body[:200]!r}')
        return json.loads(body)

    # ---- public -------------------------------------------------------------------------------
    def ladder(self, page_size=50):
        teams, page = [], 1
        while True:
            d = self.get_json(f'/ladder?page={page}&pageSize={page_size}&category=all')
            teams += d['teams']
            if page >= d.get('pages', 1):
                return teams
            page += 1

    def groups(self, kind=None, before=None):
        """One page (25) of finished match groups, newest first. Returns (groups, next_cursor or None)."""
        q = 'scope=all&status=finished' + (f'&kind={kind}' if kind else '') + (f'&before={urllib.parse.quote(before)}' if before else '')
        d = self.get_json('/match-groups?' + q)
        return d['groups'], (d.get('next') if d.get('more') and d['groups'] else None)

    def group_detail(self, gid):
        return self.get_json(f'/match-groups/{gid}')

    # ---- signed in ----------------------------------------------------------------------------
    def me(self):
        return self.get_json('/me', auth=True)

    def summary(self, match_id):
        """Raw .camstat bytes of a match summary, or None when the site has none."""
        url = f'{API}/matches/{match_id}/summary'
        for _ in range(40):
            status, body, headers = self._request(url, auth=True)
            if status == 404:
                return None
            info = json.loads(body) if body else {}
            if status == 200 and info.get('status') == 'ready':
                st, data, _ = self._request(info['url'], accept='application/octet-stream')
                if st != 200:
                    raise RuntimeError(f'summary file HTTP {st} for {match_id}')
                if info.get('size') and len(data) != int(info['size']):
                    raise RuntimeError(f'incomplete summary for {match_id}')
                return data
            if status == 202:
                url = BASE + info['pollUrl'] if info.get('pollUrl', '').startswith('/') else url
                time.sleep(max(2, _int(headers.get('Retry-After')) or 2))
                continue
            raise RuntimeError(f'summary HTTP {status} for {match_id}: {body[:200]!r}')
        raise RuntimeError(f'summary never became ready for {match_id}')

    def pace_downloads(self):
        """Sleep so as to stay inside the hourly download budget (1200/h with a burst of 100)."""
        if self.download_remaining is not None and self.download_remaining <= 3:
            window = self.download_window or 3600
            time.sleep(window / 1200 + 0.1)


def _int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _retry_after(v, default):
    n = _int(v)
    return max(1, min(3600, n)) if n is not None else default


def read_cookie(path=None):
    """Cookie header from --cookie-file, or the BC_COOKIE environment variable."""
    if path:
        with open(path, encoding='utf-8') as fh:
            text = fh.read().strip()
        if text.lower().startswith('cookie:'):
            text = text[7:].strip()
        return text or None
    return os.environ.get('BC_COOKIE') or None
