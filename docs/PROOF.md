# Ajo Lock proof, Onyx testnet

Anyone who has done ajo knows the weak point. One person collects the money, and everybody else has to trust them to pay the right member at the right time. This page lists the real testnet transactions from the audit pass. Testnet only, no real money.

Live audited realm: https://onyx.testnets.gno.land/r/g1q48tdud7qygundfna8ll99g54e7rp4qtzha62t/ajolock

Realm path: `gno.land/r/g1q48tdud7qygundfna8ll99g54e7rp4qtzha62t/ajolock`

Audit matrix: 53 real Onyx transactions, 32 succeeded and 21 were refused as expected. That count includes two honest setup misses, a deploy attempt at a mismatched package path and a create call before package approval finished. Every other refusal below is a cheat or guard case the realm was meant to reject.

| # | Step | Result | Height | Transaction |
| --- | --- | --- | --- | --- |
| 1 | Deploy attempt at mismatched path ajolock2 refused (package name does not match path element) | refused | 1916328 | https://rpc.onyx.testnets.gno.land/tx?hash=0xb8215065f06b43d8839218bf230c39e6ae188cac23b5c0ee17cacecd02589480 |
| 2 | Fund audited realm deployer | success | 1916332 | https://rpc.onyx.testnets.gno.land/tx?hash=0xf65c55bfb2a67f5d8d74decbe7bf70e3b5392a68f1e0b46b6c9be6216ab07ca7 |
| 3 | Deploy audited realm | success | 1916333 | https://rpc.onyx.testnets.gno.land/tx?hash=0xbc8aa3bed0841066ef32798e1deb093349f288abe759a94597e60b2fbebbbeaa |
| 4 | Fund member4 throwaway key | success | 1916337 | https://rpc.onyx.testnets.gno.land/tx?hash=0x776de481f80b08f10a58bc100349fafd096425cf91b821a9ba7f9d47acafaac3 |
| 5 | Create before package approval refused (package approval pending) | refused | 1916338 | https://rpc.onyx.testnets.gno.land/tx?hash=0xe0f4b0158fa92d253755a1dcfa65c191008e93e08c600dd063a98c495b06179e |
| 6 | Create Demo Ajo circle 0 | success | 1916347 | https://rpc.onyx.testnets.gno.land/tx?hash=0x8a80212d7a786d4a7fbccd51d1933e2e8f31e0e2b501239900ff443d1a471bf9 |
| 7 | Duplicate join refused (already a member) | refused | 1916348 | https://rpc.onyx.testnets.gno.land/tx?hash=0x81088860b3441713777be9aa4c1d98975300af17effcbf38b8ae4faf08847abc |
| 8 | Join seat 1 | success | 1916349 | https://rpc.onyx.testnets.gno.land/tx?hash=0xf0d896ce823f0eaf6cd27b24bb18475bdf58394112306c7eff3efac7e9927262 |
| 9 | Leave before start | success | 1916350 | https://rpc.onyx.testnets.gno.land/tx?hash=0xa7e1a32db2e77e7e367c98b2bf09cfc868049666a78b983cd497302a55a5c47d |
| 10 | Rejoin seat 1 | success | 1916351 | https://rpc.onyx.testnets.gno.land/tx?hash=0x920fcdc520f8b5d6f3e30165259be5459e7f53903667263ce4bb961ad4b9ff20 |
| 11 | Join seat 2 | success | 1916352 | https://rpc.onyx.testnets.gno.land/tx?hash=0x8cdbd02cc26cd6e8531ef04446fdc7462aa8f5715391a7f98f9510e0a0feacd9 |
| 12 | Join full circle refused (circle is full) | refused | 1916353 | https://rpc.onyx.testnets.gno.land/tx?hash=0xe605f07fac67e3da4bf2096ada0a3ab01eaa7eafdf8c6cf9dbe540b594a1abe0 |
| 13 | Start by non organizer refused (only the organizer can start) | refused | 1916354 | https://rpc.onyx.testnets.gno.land/tx?hash=0x7f5ae2f792df4d6e0802957e6551a20e614078d680199ee41039af6737b6bc9d |
| 14 | Start circle 0, order freezes | success | 1916355 | https://rpc.onyx.testnets.gno.land/tx?hash=0xc5a19b5e0ffe0df381ad85051b10b7c1b7840786c78a07870b3d4cd1ccab8eac |
| 15 | Join after start refused (circle is not open for joining, order is frozen) | refused | 1916356 | https://rpc.onyx.testnets.gno.land/tx?hash=0xe5a1d1c9e97a34af561957a1d17c6af50275d369da5cb9e08a04bc788622766e |
| 16 | Underpay refused (send exactly the contribution in ugnot) | refused | 1916357 | https://rpc.onyx.testnets.gno.land/tx?hash=0x76ccb54be561721d9ed181419a998a0905b3b0929b56c298d962867fb45dd012 |
| 17 | Overpay refused (send exactly the contribution in ugnot) | refused | 1916358 | https://rpc.onyx.testnets.gno.land/tx?hash=0x98b62a1f69bf658917a731dc27da70986b6d77f271eb0e0a735ea1207cf52313 |
| 18 | Nonmember contribution refused (only members can contribute) | refused | 1916359 | https://rpc.onyx.testnets.gno.land/tx?hash=0x7ebd2532fe76fe484d9e8532f3dcbfbad61b8f57fca2b626022a2a0f7e1f1468 |
| 19 | Seat 0 contributes round 1 | success | 1916360 | https://rpc.onyx.testnets.gno.land/tx?hash=0xf6d12e310192a06c2e2b6b5965b2e2ee7b2bc96b0a203fcd3312e3f59459a873 |
| 20 | Double contribution refused (already paid this round) | refused | 1916361 | https://rpc.onyx.testnets.gno.land/tx?hash=0xb020ae2fa763147005eb5d2447151d453e5e4778b06a6851dda07249bf1fb89c |
| 21 | Early release refused (pot is not full yet, release refused) | refused | 1916362 | https://rpc.onyx.testnets.gno.land/tx?hash=0x91f2615df99af7c6d93384b1622d549bc5d481f62dc215e6ed94872637ed456d |
| 22 | Seat 1 contributes round 1 | success | 1916363 | https://rpc.onyx.testnets.gno.land/tx?hash=0x957f9e74f753b9272833305ffa3ec89c4aebe1b8e38d7d2175b341b4192d0555 |
| 23 | Seat 2 contributes round 1 | success | 1916364 | https://rpc.onyx.testnets.gno.land/tx?hash=0xd2cf29fff0792f6806a93c60601b98e70abd6644a91bc0edefcb6b07659103fb |
| 24 | Release with attached coins refused (do not attach coins to this call) | refused | 1916365 | https://rpc.onyx.testnets.gno.land/tx?hash=0x248e3f54151d33f85dfd14844fdb5333aad3cd9aab15271e9a3320724116fc2a |
| 25 | Release 300000 ugnot to seat 0 only | success | 1916366 | https://rpc.onyx.testnets.gno.land/tx?hash=0xc155c7eab7bc907d8f276fed749b2f65359ea6446b7c2150734b16f2617ea55c |
| 26 | Double release refused (pot is not full yet, release refused) | refused | 1916367 | https://rpc.onyx.testnets.gno.land/tx?hash=0x726cfba3e0af36c3885dce5c8dd380732b89621919a121a7e60a7fb01bb2b88e |
| 27 | Seat 0 contributes round 2, seats 1 and 2 missed so far | success | 1916368 | https://rpc.onyx.testnets.gno.land/tx?hash=0x7cd4ed44efa2f56034bd4aee50b632d9fdbb9be09e6a390ed73d60ac304ddfe1 |
| 28 | Create refund circle 1 | success | 1916369 | https://rpc.onyx.testnets.gno.land/tx?hash=0xc27c6abf25e47fa8b53fee8612cf9556c37990f8fd13362d0a7836682fe62bc4 |
| 29 | Refund circle join seat 1 | success | 1916370 | https://rpc.onyx.testnets.gno.land/tx?hash=0x6626030757cb0828fca1a9cf9a777e6b9141a79a9e681f64515ec221df6b6492 |
| 30 | Refund circle join seat 2 | success | 1916371 | https://rpc.onyx.testnets.gno.land/tx?hash=0x442bdf995ac5912915745d932bcec749bca3ac1d7f007c290a29b933426dc124 |
| 31 | Refund circle start | success | 1916372 | https://rpc.onyx.testnets.gno.land/tx?hash=0x5e9148a4def41a06d22fc3bd8e2a6519329683d14a11713d6c2d2b1bf00005f4 |
| 32 | Refund circle seat 0 pays | success | 1916373 | https://rpc.onyx.testnets.gno.land/tx?hash=0xe29f31565bc2dbd4dd5dc621f19353bf4916ae933a2dea2607d7e85565331b78 |
| 33 | Refund circle seat 1 pays | success | 1916374 | https://rpc.onyx.testnets.gno.land/tx?hash=0x85d478cd76502e0644f002916c14c72b12adcdff42be4ab5b1aaf4e370d84233 |
| 34 | Early refund refused (round deadline has not passed yet) | refused | 1916375 | https://rpc.onyx.testnets.gno.land/tx?hash=0xe0362eae57f5f6a49c3c2fcf26ad46c2774a76492524aec85b8c51f76e3aaed8 |
| 35 | Late contribution after deadline refused (round deadline has passed, refund the stuck round instead) | refused | 1916384 | https://rpc.onyx.testnets.gno.land/tx?hash=0x2074c1e27c4f991fc471b73fb6f475e22640eac8247665d2259b503d2aaf5678 |
| 36 | Refund stuck round to payers, circle closes | success | 1916385 | https://rpc.onyx.testnets.gno.land/tx?hash=0xd7c3133a6c2197af6f5590db2403a671e92b4b48b9efd2e951aa1fcbfde23f35 |
| 37 | Second refund refused (circle is not running) | refused | 1916386 | https://rpc.onyx.testnets.gno.land/tx?hash=0x8492c71876787344a0874f9aa454af9978c96c0455b3a005ea6bbf95851e932d |
| 38 | Release after refund refused (circle is not running) | refused | 1916387 | https://rpc.onyx.testnets.gno.land/tx?hash=0x14cc5b2734c4308c5472910ddf2fe7d4023ffefe2823a7070830a2b758818a85 |
| 39 | Create finish circle 2 | success | 1916388 | https://rpc.onyx.testnets.gno.land/tx?hash=0xd754578cc4bb470bbcc20bb9da9a264c7aa009955cc1995e6226398ef5804024 |
| 40 | Cancel by non organizer refused (only the organizer can cancel before start) | refused | 1916389 | https://rpc.onyx.testnets.gno.land/tx?hash=0x894675bd48fd5f509aa83be822d4059b36a633da647108ece8821a241516f611 |
| 41 | Finish circle join seat 1 | success | 1916390 | https://rpc.onyx.testnets.gno.land/tx?hash=0x47a6f566971932a3ab472e91340d5618768b1406e898f4b673a47e927894979c |
| 42 | Finish circle start | success | 1916391 | https://rpc.onyx.testnets.gno.land/tx?hash=0x9ffd9daf419982f1a2c4ffcf57d3add9bcf422390a03422562816ef5ff37ea05 |
| 43 | Finish round 1 seat 0 pays | success | 1916392 | https://rpc.onyx.testnets.gno.land/tx?hash=0x5716fa57ff0d6212abeea856b1ce0fe03fbb22ab45884538b11fd641e47339c4 |
| 44 | Finish round 1 seat 1 pays | success | 1916393 | https://rpc.onyx.testnets.gno.land/tx?hash=0x31105046a68bb3c8123c5be08c56ed578bbe3a3a540de0982ffc593ba12891d0 |
| 45 | Finish release to seat 0 | success | 1916394 | https://rpc.onyx.testnets.gno.land/tx?hash=0xf872edad9cee6f042fd2818132452a8a2b7580031e70e5639085e8935fc750bd |
| 46 | Finish round 2 seat 0 pays | success | 1916395 | https://rpc.onyx.testnets.gno.land/tx?hash=0x351d64e175aea632e4f319752d82f268eac0fc80c3a93e4f84c5213606120efc |
| 47 | Finish round 2 seat 1 pays | success | 1916396 | https://rpc.onyx.testnets.gno.land/tx?hash=0x152d38f1467278440e3d476a5e2f782121389b4cc187a985291f7b4b43498a76 |
| 48 | Finish release to seat 1, circle finished | success | 1916397 | https://rpc.onyx.testnets.gno.land/tx?hash=0x2a0eec91aa5514aad55cc553c602dad4cf200f48193bc883e3936a15110c4600 |
| 49 | Contribution after finish refused (circle is not running) | refused | 1916398 | https://rpc.onyx.testnets.gno.land/tx?hash=0x8820f33b4a2fa1e33980d5f2f4b44bb37718fbb0144a733c468e6b4bfaac2d99 |
| 50 | Create cancel circle 3 | success | 1916399 | https://rpc.onyx.testnets.gno.land/tx?hash=0x0ff2477b9b135f8a42bb2771cf022c97750562ef049d44c759c43b70d514f8ef |
| 51 | Cancel before start | success | 1916400 | https://rpc.onyx.testnets.gno.land/tx?hash=0xd9f9c11c33d333a0249f5e6b6275788e3db0c8d915f8e01ca418bd1edb8075c7 |
| 52 | Huge contribution refused (contribution must be positive and within the safe bound) | refused | 1916401 | https://rpc.onyx.testnets.gno.land/tx?hash=0x7994333f5f58735384e225a2d2f7b785021409330e62dc35b8b56d459eb27d2c |
| 53 | One seat circle refused (seats must be between 2 and 50) | refused | 1916402 | https://rpc.onyx.testnets.gno.land/tx?hash=0x7864302a684a452dc3be0a304f689bcc1a6a7390b6156d9f1d7c5ff7133965d6 |

Final state read back from the realm after the matrix:

- Circle 0 Demo Ajo is started, 3 of 3 seats filled, pot held 100000 ugnot, total released 300000 ugnot, next payout seat 1 only, seat 0 paid round 2, seats 1 and 2 missed so far and shown publicly.
- Circle 1 Refund Check is cancelled after the stuck round refund, pot held 0, paid totals back to 0 after refunds.
- Circle 2 Finish Check is finished, total released 4000 ugnot across two rounds, both seats received one pot.
- Circle 3 Cancel Check is cancelled before start, pot held 0.
- TotalHeld read back by query: 100000 ugnot, which matches circle 0 held and zero held in every other circle.

Realm tests: 12 test functions pass with `gno test -v .` inside `realm`, and `gno lint .` is clean. They cover full rotation in frozen order, cheat refusals, creation bounds, name injection, join and leave before start, organizer powers, contribution guards, attached coin refusal, refund accounting, full pot refund refusal, finish guards, cancel guards, and the Render list cap.

Loopholes found in the audit and fixed before this deploy: contribution and window bounds against integer overflow, coins attached to non contribution calls trapping in the realm, contributions after the round deadline, refund paid total accounting, markdown and control characters in circle names, an unbounded Render list, state updates after coin sends, and no way for a member to leave before start. The old realm at the previous deployer address is superseded by this audited realm and is not linked as the live proof anymore.

Honest limits: testnet only, no real money held. Missed payment visibility does not force an offchain payment. A stalled circle refunds the current round and closes, past rounds stay paid. Coins sent directly to the realm address by a plain bank send cannot be refused by any realm and belong to no circle, so nobody should send coins to the realm address outside a Contribute call.
