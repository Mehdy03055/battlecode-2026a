// Replay bundles need a signed-in session. Handles "status":"pending" bundles. Paste in the Chrome console on
// https://2026a.battlecode.co.uk while signed in. Polls pollUrl until the zip is ready; waits 30 s on HTTP 429.
(async () => {
  const ids = ["02a1d990-9d62-41de-bc42-2831a04bf849", "e2e5241b-9cf7-4df7-849b-d8c2bee38a90", "26f65a90-61c9-489c-938e-3f8285c6b5cb", "84e83165-726b-4cfe-b863-bd014bf7c7a4", "06f3771d-e83f-4fc4-8dc9-a79e7de1d423", "cd998efa-8543-4718-8531-ca593ea39389", "8dce1a89-79d0-4a8c-9bc7-55ec7d974bba", "455c2df8-82aa-4217-b475-af6e877cbd7c", "f190c290-0140-488f-9376-8606534a8443", "b326b6b9-d8d1-46a9-b3bb-fc97eb225cf9", "96a34dd8-af14-437f-8120-d5e834d263bc", "c72c642a-670c-4114-8582-55d363df6149", "c5946e74-aa7f-46f2-a089-0e8e6ae941d5", "403920aa-7353-4a34-b659-ef87ce83b0f8", "c042a33b-d018-4764-a3d8-0bfb4704efa5", "d6241a10-879c-421f-8c37-178a5db7d1f9", "e29fe565-13e6-4c7d-9762-c0f4117bb580", "5941477b-b0c7-4201-92e9-b4a99bb3e886", "a360d65b-83af-4fb3-a185-66234dcac437", "fb6456be-1d91-4d42-a2b3-96be9495b21c", "51d787ad-5829-4e37-8bad-a946346b8b54", "9d8ef775-dd14-43bd-8298-68a68176cf58", "73331c44-2066-4259-b31f-005588dd9099", "60272793-d7ed-4ad0-9399-79c6e5eb5ebb", "737a9b56-9164-4dfa-bf42-c09d05e45852", "09f7c204-6648-44d1-a8da-4bc3072980ca", "725a7f2c-b063-4475-b65c-95976b653716", "78307eb8-aea5-4c15-b904-bc373fe14c4a", "8fe3189c-1b70-4839-8e30-d6b7a5bb5156", "54d23bb2-0078-45c7-8786-eab25e706838", "02b3d45a-c134-4385-84fd-8dadcd5624a1", "1ed5e3d6-ae9e-43e3-aaa7-a559dfedd20b", "a6f472b1-472f-4475-9f1c-f59b83ccec7c", "1dedd4b5-b20d-4088-84ab-d94c40b0ff4c", "fbf4943f-9408-4cf4-8d3c-5b7b32d0811f", "81933cea-620b-4fd1-875c-649194b0b8d8", "6381b2ac-82e5-472f-8966-c91a2c209f90", "0c16ef6e-3db3-4839-895e-49714ad07173", "cf3a5016-fb8d-452b-9a0a-7a53cf92a376", "f77670e3-f920-4c77-b28a-da8566e0bf71", "5d60cdf3-1f15-47a3-b7a4-11bb0512baa1", "f1a49bfb-db9e-4975-81dc-4e0057fffb36", "b282e9be-a911-4c73-9f4e-b46edf08e404", "20f2496a-25a1-413d-b1e6-480e97609d67", "2154d08d-abbd-44f5-82a4-63a676ddeb63", "59c7ab5f-6222-40ef-9737-299384384395", "54b5d974-ef84-49a2-8b0d-2288f4493a76", "fd14a3c9-cb29-44fd-bb54-7027f6b34e3d", "636d681c-f701-439a-851d-45167ce415d1", "b07d222d-7c8f-4ea3-a9fe-2d91af814e3a", "6b6bddf5-28e5-4766-bb5b-939a3a71758f", "c5cebf2d-c729-4d68-b2e6-861a5cb62020", "a741ce31-3c3a-46f6-8cf9-b1cff7c51281", "b47f220a-3901-4a07-bc82-fc010ce74ef3", "071fad00-889c-422d-a806-544352fdd430", "e91b0597-d686-46c4-b4f3-b135c03cba91", "e2fdf7cc-e4a5-40cc-be75-fbacbe6badbe", "81f77480-cde8-4b85-b79f-4fba57269a3c", "be2ce772-b1e9-4827-a499-2d7a4ccf1aa7", "31549236-6634-470d-8895-fc420728221c", "05ac6cbe-fb37-492f-a425-0f742632604a", "3f9677ba-7d40-4db5-87b6-f92c5989ddfb", "7abff6d4-df3b-43df-940d-397faa4e54d1", "803999a8-d0c0-4e18-a329-2fd87b59a961", "54401c00-de5e-42b9-b557-c5556b6af248", "32eb313c-4959-4d65-b029-ffb5b2be0b83", "b9c2e0d8-640c-4808-aa4f-85148755ca95", "45c39ed2-27ee-434c-871b-9e1ba5b69d5c", "26754082-3f36-4226-88bb-a4225b3708bf", "28f4cd22-00ff-48c8-9aa8-1863bb42bc09", "1ba06784-4362-4c82-b499-f6b0b0cdb425", "d4ae8649-f08d-44c0-b129-e418585d6c1e", "3b0e8870-a772-4df7-b2ba-de6757180073", "157b54e2-2024-43e5-923a-9f17560da4b7", "b58a5103-acd0-4234-b5b7-0e7c7ed4a342", "9ac8aee6-7c09-4921-b0e7-c201c0a56b61", "0fe160a2-e86a-4964-983b-d95715eb9006", "225a272a-f33c-4d16-97cd-0c4907ff1643", "5b04d51c-5766-482e-8415-16e80a3eec74", "f916ff9f-bac6-42ac-a650-c426ebae4846"];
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
  a.download = 'replays-v62.bin';
  document.body.appendChild(a); a.click();
  console.log('done', ok, 'replays');
})();
