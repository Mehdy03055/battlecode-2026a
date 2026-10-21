// Cambridge Battlecode: download match summaries for scripts/meta (generated 20261021-1750).
// Paste in the browser console on https://2026a.battlecode.co.uk while signed in, keep the tab open.
// Follows the download budget (1200/h, burst 100). Saves summaries-newmaps-partN.bin every 300 summaries (and the rest
// in summaries-newmaps.bin) in your Downloads; then run: python scripts/meta/meta.py import "~/Downloads/summaries-newmaps*.bin"
(async () => {
  const ids = ["98af49f7-0490-4250-9789-0a2893d5283c", "ea16e639-ffdf-4b53-9351-ffe57858acaf", "135be72c-2838-4f66-9b12-6256c87f3309", "71cd8974-d669-4056-adb9-84d2aaede24b", "76a1c225-7402-478e-8aa1-c066c73cacd1", "27f02444-786e-4f08-8257-c9822e1087c2", "8b5ef28b-8772-46f2-aaed-c4e56500adad", "3e0b723a-2269-4aad-bcc8-d6caeba27e69", "02448c46-6205-4794-b0ac-28831f61389d", "e32d8b07-6b3c-41cc-9f2d-29756a594ca2", "e0deae60-026f-4137-999c-84ed714ef7c8", "e2dddf55-b769-451b-a718-87590be75e93", "a0469693-d44c-4042-8ccd-6a192acfe90c", "22250054-a42a-4821-9f80-647a2d0d8362", "4856f97f-b645-4031-83d3-633dc1643b54", "560d4a7a-5f1b-46fb-9e53-72787e61cd9c", "b6c45365-7bc2-4ab6-a6f5-ce3ed4c2f5ab", "21f15b0e-3b01-44b0-b452-f011faf49949", "e719e947-3bc8-49df-990d-169201fef1b7", "30d2a9db-6123-4e55-b1da-99cff243e6df", "a46d0c86-e567-4a6b-90d8-f5f828fd47e8", "5350a3af-4db4-4c17-84d0-bf17d3d59685", "f43e938d-ff25-4af4-8958-bc5aefc2899c", "035a1253-de0e-4c0e-b7b0-94cd3daa28d5", "556c128b-b11c-4fd0-b9cb-fa56f7bed850", "62359047-9309-428d-96ad-3faf6fe93f89", "350b876d-40d9-4ed7-b8ba-c96be9c4a042", "256837b2-b169-44cb-b3b7-fb9332da779b", "3999645f-56a3-40c6-aea6-4c36aac93834", "6703e240-99c6-4b7a-9bc4-136c95f45216", "f67ae203-046f-407e-97c7-1a0cc7348152", "c2b71011-6eb9-4687-a813-7e7e1265e1f7", "2193955b-90b7-482c-923d-bbf2deab12e0"];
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
        if (++unauthorized >= 4) { console.log('Not signed in: sign in, then paste the script again.'); if (parts.length) save('summaries-newmaps.bin'); return; }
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
    if ((i + 1) % 300 === 0 && parts.length) { const name = `summaries-newmaps-part${(i + 1) / 300}.bin`; save(name); parts.length = 0;
      console.log(`saved ${name} in your Downloads (allow multiple downloads if Chrome asks)`); }
    await sleep(remaining !== null && +remaining <= 3 ? 3100 : 200);
  }
  if (parts.length) { save('summaries-newmaps.bin'); console.log('saved summaries-newmaps.bin in your Downloads'); }
  console.log(`done: ${ok} summaries, ${missing} unavailable. Import every saved file: python scripts/meta/meta.py import "~/Downloads/summaries-newmaps*.bin"`);
})();
