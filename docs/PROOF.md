# Ajo Lock proof, Onyx testnet

One person holding the ajo pot can delay, divert, or rewrite who gets paid next. This page lists the real testnet transactions behind the demo circle. Testnet only, no real money.

Live realm: https://onyx.testnets.gno.land/r/g1ys2tt2s0g6pt5c4hhprmuwzjw3hz8ccgad5hs6/ajolock

Realm path: `gno.land/r/g1ys2tt2s0g6pt5c4hhprmuwzjw3hz8ccgad5hs6/ajolock`

Deployer balance before deploy: 100000000ugnot, verified by RPC query after the faucet.

| Step | Height | Transaction |
| --- | --- | --- |
| Deploy realm | 1914931 | https://rpc.onyx.testnets.gno.land/tx?hash=0x71c699f984197fdafba5189e5403a761e2453a58058fe70be11290f0a58cd5b2 |
| Create circle Demo Ajo | 1914940 | https://rpc.onyx.testnets.gno.land/tx?hash=0x4a74386182d92eb0cc11c3bed1025974c9745b8a2307e81a39f9222e96871dca |
| Join seat 1 | 1914941 | https://rpc.onyx.testnets.gno.land/tx?hash=0xdb95697dcf925c4fe89d152202e63a5d6b8f0d917c0ade30d651e9070d63b939 |
| Join seat 2 | 1914942 | https://rpc.onyx.testnets.gno.land/tx?hash=0xccd686b5c8c38e816023acd2ee4742a88ad4e90d111fe2aaef5fe352df3a8fba |
| Start, order freezes | 1914943 | https://rpc.onyx.testnets.gno.land/tx?hash=0xb00cf9a0cf9967b71caceb723719925fa62e8485289e90fb0ed0cf1b54870317 |
| Seat 0 contributes 100000 ugnot | 1914944 | https://rpc.onyx.testnets.gno.land/tx?hash=0xf61f168771d52dfbbcef825c3359e3741286c9a6655d9e9a4df001209e55ffb7 |
| Cheat early release, refused on chain: pot is not full yet, release refused | 1914945 | https://rpc.onyx.testnets.gno.land/tx?hash=0x094aa7cca455dcfa3ddceb5b01fda2c7f7d452b7dffb8af27a7163ee2480c14b |
| Seat 1 contributes | 1914946 | https://rpc.onyx.testnets.gno.land/tx?hash=0xf077ee1b6ff4d38253c967b9f99f0fdaa029f14c7580a5001ca3d7624280f050 |
| Seat 2 contributes | 1914947 | https://rpc.onyx.testnets.gno.land/tx?hash=0xf7d6d1c0211d164fe889bfc0ca015105457f73b3be0915a75e4f048cc148d61d |
| Release 300000 ugnot to seat 0 only | 1914948 | https://rpc.onyx.testnets.gno.land/tx?hash=0x5414240d3fa17ee550131e5771408c6dd727ce6e41d06bdd8c51591d299b12f2 |
| Cheat double release, refused on chain: pot is not full yet, release refused | 1914949 | https://rpc.onyx.testnets.gno.land/tx?hash=0xf5eed36487256997db1de375ff4d7f79e4bca8d125276430aac9f9908e9d04d2 |
| Round 2 seat 0 contributes, seats 1 and 2 show missed so far | 1914950 | https://rpc.onyx.testnets.gno.land/tx?hash=0x90a36b0857a65bb94df81380c3bfc6af7b725d31f83b920f1afbe1ca41963554 |

Live state after the demo: circle started, 3 of 3 seats filled, pot held 100000 ugnot, total released 300000 ugnot, next payout seat 1 only, seat 0 paid round 2, seats 1 and 2 missed so far and shown publicly on the realm page.

Realm tests cover a full three member rotation paying in frozen order, cheat refusals for start before full, join after start, wrong amount, early release, double pay, and double release, a stuck round refund after the deadline, and cancel before start. Run `gno test -v ./realm`.

Honest limits: testnet only, no real money held. Missed payment visibility does not force an offchain payment. A stalled circle refunds the current round and closes, past rounds stay paid.
