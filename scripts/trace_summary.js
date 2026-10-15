// Paste into the browser console on 2026a.battlecode.co.uk (signed in).
// Set GROUPS to match-group ids; summarises our fight trace lines
// "F round type mode hp near closest acted [S]" from each match's diagnostics.
const GROUPS = window.GROUPS || [];
const CH = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi'];
async function stdoutOf(matchId) {
  const buf = new Uint8Array(await (await fetch(`/api/v1/matches/${matchId}/diagnostics`)).arrayBuffer());
  const dv = new DataView(buf.buffer);
  let off = 0, out = '';
  while (off + 30 < buf.length && dv.getUint32(off, true) === 0x04034b50) {
    const method = dv.getUint16(off + 8, true), csize = dv.getUint32(off + 18, true);
    const nlen = dv.getUint16(off + 26, true), xlen = dv.getUint16(off + 28, true);
    const name = new TextDecoder().decode(buf.slice(off + 30, off + 30 + nlen));
    const data = buf.slice(off + 30 + nlen + xlen, off + 30 + nlen + xlen + csize);
    if (name.endsWith('.stdout')) {
      if (method === 8) {
        const ds = new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
        out += await new Response(ds).text();
      } else out += new TextDecoder().decode(data);
    }
    off += 30 + nlen + xlen + csize;
  }
  return out;
}
async function summarise() {
  const per = {};
  for (const gid of GROUPS) {
    const g = await (await fetch(`/api/v1/match-groups/${gid}`)).json();
    for (const m of g.matches) {
      const text = await stdoutOf(m.id);
      for (const line of text.split('\n')) {
        if (!line.startsWith('F ')) continue;
        const [, round, type, mode, hp, near, closest, acted, stun] = line.trim().split(/\s+/);
        const k = CH[+type] || type;
        const p = per[k] ||= { turns: 0, acted: 0, stunned: 0, modes: {}, close: 0 };
        p.turns++; p.acted += +acted; p.stunned += stun === 'S' ? 1 : 0; p.close += +closest <= 3 ? 1 : 0;
        p.modes[mode] = (p.modes[mode] || 0) + 1;
      }
    }
  }
  return Object.entries(per).map(([k, p]) => `${k} turns=${p.turns} acted=${(100 * p.acted / p.turns).toFixed(0)}% stunned=${(100 * p.stunned / p.turns).toFixed(0)}% closeEnemy=${(100 * p.close / p.turns).toFixed(0)}% modes=` +
    Object.entries(p.modes).sort((a, b) => b[1] - a[1]).map(([m, n]) => `${m}:${(100 * n / p.turns).toFixed(0)}%`).join(',')).join('\n');
}
summarise();
