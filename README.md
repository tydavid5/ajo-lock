# Ajo Lock

Anyone who has done ajo knows the weak point. One person collects the money, and everybody else has to trust that person to pay the right member at the right time. Ajo Lock locks the payout order when the circle starts, holds each round in a Gno realm, and releases only to the member whose turn it is.

Built for Gnome Tavern on Gno.land testnet (Onyx, chain `onyx-1`). Testnet only, no real money.

## Start here

| | |
| --- | --- |
| Live app | https://ajo-lock.vercel.app |
| Live realm | https://onyx.testnets.gno.land/r/g1q48tdud7qygundfna8ll99g54e7rp4qtzha62t/ajolock |
| Realm path | `gno.land/r/g1q48tdud7qygundfna8ll99g54e7rp4qtzha62t/ajolock` |
| Source | `realm/ajolock.gno` |
| Tests | `realm/ajolock_test.gno`, run `gno test -v ./realm` |

## Judge path, five minutes, no wallet

1. Open the live app and run the cheat tests. Early release, reorder, redirect, and double release are all refused. That section is a labelled local simulation of the realm rules.
2. Load live state in the app, or open the realm page. You will see the real circle, the frozen order, who paid, and who has missed so far.
3. Read `realm/ajolock.gno`. There is no reorder, withdraw, or redirect function. Release has no recipient parameter.
4. Check the proof table in the app for deploy and call transactions.

## How it works

The organizer creates a circle with a contribution amount, a seat count, and a per round deadline in blocks. Members join in order, and seat order is payout order. Members can leave before start, since no contributions exist yet. When the circle is full, the organizer starts it and the order freezes.

Each round, every member contributes exactly the contribution in ugnot. Anyone can call Release once the pot is full, and it pays only the member whose turn it is. The turn then advances, so the same round cannot pay twice.

Contributions after the round deadline are refused. If a round misses its deadline with an incomplete pot, any member can trigger RefundStuckRound. Members who paid that round get their contribution back and the circle closes. Past rounds already paid stay paid. Before start, the organizer can cancel, and no contributions have been taken yet.

Missed payments are public. The realm Render page lists every seat, whether they paid this round, their total paid, and whether they received a pot.

## Why Gno is load bearing

The guardrail is the realm state itself. The frozen order, the held pot, and the turn pointer live on chain, and the only money movement functions are Release to the fixed seat and RefundStuckRound back to the payers. Remove the realm and the organizer is holding the pot again, which is the original problem.

## Proof

Realm tests cover a full three member rotation paying in frozen order, cheat refusals for start before full, join after start, wrong amount, early release, double pay, and double release, a stuck round refund after the deadline, and cancel before start.

Live on Onyx testnet. Deploy at height 1914931, tx `71c699f984197fdafba5189e5403a761e2453a58058fe70be11290f0a58cd5b2`. Demo circle released 300000 ugnot to seat 0 at height 1914948, early release and double release cheats were refused on chain at heights 1914945 and 1914949. Full table in `docs/PROOF.md` and in the app proof section.

## How this maps to judging

| Criterion | Proof |
| --- | --- |
| Technical quality, 40 percent | Realm invariants and cheat tests: frozen order, exact pot accounting, no double release, refund after deadline |
| User appeal, 20 percent | Real ajo pain, no wallet judge path, phone first page, missed payments public |
| Creativity, 20 percent | Not generic escrow, the frozen rotation is the guardrail and Release has no recipient parameter |
| Docs and demo, 20 percent | Start here table, judge path, proof, demo video, limits |
| Retention | One real ajo group trial on testnet first, then report circles created, rounds completed, and missed rounds at month 3 and month 6. No users invented |

## Retention plan

First trial is one real ajo group running a full rotation on testnet. Next ships are member invite links and a circle history page. Usage reported at month 3 and month 6: circles created, rounds completed, pots released, missed rounds, refunds. Numbers only from realm state.

## Honest limits

Testnet only, contributions in ugnot. The realm stops diversion and makes missing visible, it cannot force a member to pay a future round. A stalled circle refunds the current round and closes, so members who already received a pot keep it and later seats lose their turn. That trade is stated plainly instead of hidden.

## Build and run

Install the Gno toolchain v1.8.1, then:

```sh
gno test -v ./realm
gno lint ./realm
```

Deploy to Onyx testnet with a funded throwaway key:

```sh
gnokey maketx addpkg \
  -pkgpath gno.land/r/<your-address>/ajolock \
  -pkgdir ./realm \
  -gas-fee 1000000ugnot -gas-wanted 50000000 \
  -chainid onyx-1 -remote https://rpc.onyx.testnets.gno.land:443 \
  <key-name>
```

The module path in `realm/gnomod.toml` must match the package path you deploy under. Test files are not part of the deployed package.

The frontend is a single static file at `web/index.html`. Serve it with any static host.
