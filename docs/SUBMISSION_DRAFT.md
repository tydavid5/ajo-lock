# DoraHacks submission draft, pending 5 approval of redesigned app and new video

Status: not submitted. Do not submit until 5 approves the redesigned app, the new walkthrough video, and this exact text.

Project name: Ajo Lock

Tagline: The ajo pot should pay the right person, even if the person holding it changes their mind.

Description:
Anyone who has done ajo knows the weak point. One person collects the money, and everybody else has to trust that person to pay the right member at the right time. If they delay, spend it, or quietly change the order, the whole circle starts fighting.

Ajo Lock takes that trust out of one person's hands. People join in the order they will be paid. Once the circle starts, that order is locked in the Gno realm and nobody can rearrange it. Each round, members pay in the agreed amount. When the pot is complete, anyone can press release, but the money can only go to the member whose turn it is. There is no box to type another person's address, so there is nowhere to redirect it.

I tested the ways someone would try to cheat it on the real testnet, 53 transactions in all. Releasing early failed. Trying to release twice failed. Joining after the start failed. Paying too little, too much, as a nonmember, twice, or after the round deadline all failed. If somebody does not pay, everybody can see it. If a round gets stuck for too long, the people who paid that round can get their money back and the circle closes instead of trapping their funds. A stuck round refund and a full two seat rotation both ran on chain.

The demo circle is already live on Onyx testnet. It paid 300000 ugnot to the first seat, then moved to round two with the missed payments showing in public. You do not need a wallet to look around. Open the app, try the cheat tests, then check the live realm and the transactions yourself. The cheat test panel is a labelled local copy of the rules, while the circle state and proof transactions come from chain.

This is testnet only, so no real money is being held yet. Ajo Lock also cannot force somebody to pay from their bank account or wallet. What it does is make the order fixed, the pot visible, and the payout hard to divert. My next step is to run one real ajo group through a full testnet rotation, then report circles created, rounds finished, pots paid, missed rounds, and refunds at month 3 and month 6. I will not invent users before that happens.

Links:
- Live app: https://ajo-lock.vercel.app
- Realm: https://onyx.testnets.gno.land/r/g1q48tdud7qygundfna8ll99g54e7rp4qtzha62t/ajolock
- Repo: https://github.com/tydavid5/ajo-lock
- Demo video: PENDING_NEW_VIDEO_APPROVAL

Team: Taiwo John (5), solo.
