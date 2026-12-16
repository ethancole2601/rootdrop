# Deploy log — Rootdrop di Onyx (12 Des 2026)

- Faucet: 300 GNOT ke deployer `g1yh2fujd9xrjlcrju2vdtvmmqu3vurrcya8dte9`
  (account_number 8892).
- Deploy v1 `gno.land/r/g1yh2fujd9xrjlcrju2vdtvmmqu3vurrcya8dte9/rootdrop`
  height 1795362, tx `ucmuy8bRyCoHKDD/XH5gywoEurJju1qsoFAXyvUtVnw=`.
  Campaign demo 11 GNOT / 4 leaf ter-seed (tx
  `iJSUNRcfYjbIjcxd+nP3zMLxSqpnUtxtfO26pRuAH3I=`, height 1795560).
  **Cacat v1:** `Claim(..., proof []string)` tidak bisa dipanggil via
  MsgCall — `convertArgToGno` menolak slice selain `[]byte` (panic
  on-chain, klaim 0/4). v1 ditinggalkan, dana demo 11 GNOT testnet
  terkunci di sana (tidak bernilai).
- Fix: `Claim(..., proofCSV string)` comma-separated hex, test 4/4 PASS.
- Deploy v2 `gno.land/r/g1yh2fujd9xrjlcrju2vdtvmmqu3vurrcya8dte9/rootdrop2`
  height 1795719, tx `WAJy+rmh5Th+Umc0Ahu1Q50lAzqd2Z7tKR1WVnA3nMM=`.
  Live: https://onyx.testnets.gno.land/r/g1yh2fujd9xrjlcrju2vdtvmmqu3vurrcya8dte9/rootdrop2
- Campaign demo v2: 11 GNOT, 4 alokasi, root
  `885c2c9011aea2610ab2c5ef6a8182109860b3bf224e9ce866b921c8c6a0673b`,
  deadline height 2095362. Halaman:
  https://onyx.testnets.gno.land/r/g1yh2fujd9xrjlcrju2vdtvmmqu3vurrcya8dte9/rootdrop2:campaign/0
- Gas claimant: transfer 1 GNOT deployer→claimant
  `g1lw7t3mkll4wgllpgtmfuyauttsvkvtzg4sjkhj`, tx
  `Q3teisyWRyJrrUMpKsgra7B8hES/Vbz2Sd8NJx1Cvyg=`, height 1795603.
- **Klaim live sukses:** index 0, 5 GNOT ke claimant, claimed 1/4,
  5000000/11000000 ugnot di halaman campaign. Klaim ganda index sama
  ditolak on-chain: `rootdrop: allocation already claimed`
  (tx `oWP2LIY2YrjYXkKj/qXLUELvvuQj9AdTkjfP9rk5KkM=`).
- Saldo akhir: deployer 272263400 ugnot (272,26 GNOT, seq 8),
  claimant 6907000 ugnot (6,91 GNOT, seq 4).
- Catatan RPC: POST langsung dari Go/curl hang lewat egress proxy VM;
  GET jalan. Proxy lokal `demo/rpc_get_proxy.py` (127.0.0.1:26657)
  meneruskan POST via urllib (tembus ±1 dtk) dengan fallback GET.
  Broadcast tidak pernah di-retry proxy; setiap hasil tidak diketahui
  diverifikasi on-chain (sequence/saldo/halaman realm) sebelum lanjut.
- **Demo claim 16 Dec 2026:** fresh claim index 2, 2 GNOT, OK at
  height 1893188, tx `TW9wlw8VyVvxxFmIZQWrtNhKCaFltEQYXejWiY8LVL0=`.
  Campaign then showed claimed 2/4, 7000000/11000000 ugnot.
  Re-claiming index 2 was rejected by the realm:
  `rootdrop: allocation already claimed`. Recorded in the 2:30 demo
  video (`rootdrop-demo.mp4`).
