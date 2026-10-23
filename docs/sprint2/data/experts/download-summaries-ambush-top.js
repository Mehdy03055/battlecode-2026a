// Cambridge Battlecode: download match summaries for scripts/meta (generated 20261021-2110).
// Paste in the browser console on https://2026a.battlecode.co.uk while signed in, keep the tab open.
// Follows the download budget (1200/h, burst 100). Saves summaries-ambush-top-partN.bin every 300 summaries (and the rest
// in summaries-ambush-top.bin) in your Downloads; then run: python scripts/meta/meta.py import "~/Downloads/summaries-ambush-top*.bin"
(async () => {
  const ids = ["3735612e-a91a-424b-bf0e-112695b74f34", "3713a68e-fa3b-40c8-b198-807ca2687b3c", "7632ba31-cf22-4646-97a5-ed2d5f6df2b8", "79414f9b-2c18-4bc2-b2b8-c0dda257665c", "4fbd957a-1fcd-4b9d-9441-fb66a1d87db9", "0b4b58a4-5024-4a8b-9ab1-e9fac7f06267", "75885213-ec87-4850-bfbf-242675505fab", "2902fb83-05f4-4e33-8931-bd1a55277172", "6a15e145-0fa7-49b3-8d59-269a0e7ab9d3", "e9d2ae28-7a99-4406-9eb2-07a209a7aaae", "5e49331b-27b4-465d-b6c2-2b5f5dd5d08f", "4f00b2de-564f-439e-b399-5446b012c092", "5f659c0a-dc78-42c4-9831-6a9163cee0c7", "9ab1250f-5e7f-4049-bf8f-d0b71690e71a", "493bf1e0-e211-460b-bd16-699692cc8734", "078facbc-3c8b-4a73-b454-a5cfadd9a02d", "74940925-1f69-4829-97cf-dc74d32d570c", "81097f74-863b-4cd8-9c6b-17e1a3c1a72e", "0fc97405-300b-4c0d-8f0b-9185d77bf140", "3b7f6d75-2ee1-45c2-9088-4c0b5f2811e8", "2a78805c-5a3b-463e-ba7b-a3d1214f6d95", "b5d2f277-7715-47d5-b59f-413e41412555", "73416428-114e-48c8-b1c7-3aa66ff2d1ae", "9aab0d0e-5e58-4683-80e6-79d643e291e2", "7c13f446-8cd9-4348-85dc-b6032c38485b", "e5f9639f-2d7f-4e73-aea7-2413778907be", "85f7c7a5-507a-452f-89fd-bf66c0b3ca1e", "53fc656d-16d0-44f3-a116-7532fff09c7d", "aef2b533-0922-4be1-bcd6-7c2b1ea4b139", "8b77fe23-b7c8-44b0-a94d-32f5b39db267", "23120a33-6453-4a26-a14b-61beccc6b100", "ae21090d-5402-487f-9717-b50d3a95f146", "722e4da9-e5bf-4be2-ad03-ad99c920aa94", "e97a968a-db62-40bd-9d81-0e474cee6452", "752534c5-62b3-4447-b8ef-f8d0f91212d0", "7a9dc00c-3ddc-422a-bc35-ab46f3773700", "cf06f830-b2ec-43c4-881a-7ced0959dedd", "2ed8f355-dbef-48e8-996e-d8e9fca0760f", "3bec21d3-267a-477e-9d0a-e6e07547aac1", "27feb06e-2f31-4e85-bb93-165ccd89fcdd", "a715019a-7911-4282-86df-2f2b633b42cc", "65e4434b-3012-411c-90dd-e85c25279ff0", "db896aaa-0311-48fd-af51-f62068cf1d22", "e54c367b-817c-43d7-9bc4-71c5fe09c86b", "dc82e138-bb39-4eb7-96f5-3f1bee2469dc", "3dee5f01-e0ea-427a-a81e-55d503014abe", "6117fc83-7f90-4354-a914-768956ab884a", "2e8fa200-183f-4050-9d5c-f7c39fbe9d43", "4f87d681-202f-406d-915c-5c19e683042d", "a048da78-d993-470d-a1df-a1f50e8038c8"];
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
        if (++unauthorized >= 4) { console.log('Not signed in: sign in, then paste the script again.'); if (parts.length) save('summaries-ambush-top.bin'); return; }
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
    if ((i + 1) % 300 === 0 && parts.length) { const name = `summaries-ambush-top-part${(i + 1) / 300}.bin`; save(name); parts.length = 0;
      console.log(`saved ${name} in your Downloads (allow multiple downloads if Chrome asks)`); }
    await sleep(remaining !== null && +remaining <= 3 ? 3100 : 200);
  }
  if (parts.length) { save('summaries-ambush-top.bin'); console.log('saved summaries-ambush-top.bin in your Downloads'); }
  console.log(`done: ${ok} summaries, ${missing} unavailable. Import every saved file: python scripts/meta/meta.py import "~/Downloads/summaries-ambush-top*.bin"`);
})();
