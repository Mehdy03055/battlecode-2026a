// Paste in the browser console on https://2026a.battlecode.co.uk while signed in.
// Challenges the six top teams on two 5-map sets with the ACTIVE submission and
// leaves the new group ids in window.GROUPS (save them to docs/research/server-groups/<ver>groups.txt,
// then run python3 scripts/server_eval.py <ver>).
(async () => {
  const opts = await fetch('/api/v1/challenges').then(r => r.json());
  const ids = Object.fromEntries(opts.maps.map(m => [m.name, m.id]));
  const sets = [['collision', 'corners', 'elkring', 'expanse', 'interlock'], ['lanes', 'monolith', 'packs', 'rows', 'corners']]
    .map(s => s.map(n => ids[n]));
  const teams = ['ee83f5e5-bcad-4923-86b4-b79ea6083d2e', '1890540d-1ffc-4847-adbf-d0d08772f268', '2b3052da-5e86-47aa-ad3b-0148c668df18',
    '197f3952-fd35-499a-9a01-4abdf3196600', 'a162f0a7-d72e-4924-acf4-0acf8f2440eb', 'a4350547-b7a1-47b1-9031-4f7f084ad0d8'];
  window.GROUPS = [];
  for (const teamId of teams)
    for (const mapIds of sets) {
      const j = await fetch('/api/v1/challenges', { method: 'POST', credentials: 'same-origin',
        headers: { 'content-type': 'application/json' }, body: JSON.stringify({ teamId, mapIds }) }).then(r => r.json()).catch(() => null);
      if (j && j.groupId) window.GROUPS.push(j.groupId);
    }
  return window.GROUPS.join(' ');
})();
