package ajolock

import (
	"chain"
	"chain/banker"
	"strings"
	"testing"
)

var (
	alice = address("g1ajolockalice00000000000000000000000000")
	bob   = address("g1ajolockbob0000000000000000000000000000")
	carol = address("g1ajolockcarol00000000000000000000000000")
	dave  = address("g1ajolockdave000000000000000000000000000")
)

func reset() {
	circles = nil
	nextID = 0
	testing.SetHeight(100)
}

func asUser(who address) {
	testing.SetOriginCaller(who)
	testing.SetRealm(testing.NewUserRealm(who))
}

func realmAddr() address {
	return chain.PackageAddress("gno.land/r/dev/ajolock")
}

func balance(cur realm, who address) int64 {
	return banker.NewBanker(banker.BankerTypeRealmSend, cur).GetCoin(who, "ugnot")
}

func sendCoins(amount int64) {
	testing.IssueCoins(realmAddr(), chain.Coins{{Denom: "ugnot", Amount: amount}})
	testing.SetOriginSend(chain.Coins{{Denom: "ugnot", Amount: amount}})
}

func expectPanic(t *testing.T, name string, want string, fn func()) {
	t.Helper()
	defer func() {
		r := recover()
		if r == nil {
			t.Fatalf("%s: expected panic %q, got none", name, want)
		}
		if !strings.Contains(r.(string), want) {
			t.Fatalf("%s: panic %q does not contain %q", name, r, want)
		}
	}()
	fn()
}

func TestFullRotationPaysFrozenOrder(cur realm, t *testing.T) {
	reset()
	asUser(alice)
	id := CreateCircle(cross(cur), "Test circle", 100, 3, 50)
	asUser(bob)
	Join(cross(cur), id)
	asUser(carol)
	Join(cross(cur), id)
	asUser(alice)
	Start(cross(cur), id)
	members := []address{alice, bob, carol}
	for round := 0; round < 3; round++ {
		for _, m := range members {
			asUser(m)
			sendCoins(100)
			Contribute(cross(cur), id)
		}
		asUser(dave)
		got := Release(cross(cur), id)
		if got != members[round] {
			t.Fatalf("round %d paid %s, want %s", round, got, members[round])
		}
		if balance(cur, members[round]) != 300 {
			t.Fatalf("round %d recipient balance %d, want 300", round, balance(cur, members[round]))
		}
	}
	c := get(id)
	if c.State != stateFinished || c.Held != 0 || c.Released != 900 {
		t.Fatalf("final state %s held %d released %d", c.State, c.Held, c.Released)
	}
}

func TestCheatAttemptsRefused(cur realm, t *testing.T) {
	reset()
	asUser(alice)
	id := CreateCircle(cross(cur), "Cheat circle", 100, 3, 50)
	asUser(bob)
	Join(cross(cur), id)
	// Start before full is refused.
	expectPanic(t, "start not full", "not full", func() { start(alice, id) })
	asUser(carol)
	Join(cross(cur), id)
	asUser(alice)
	Start(cross(cur), id)
	// Join after start is refused, order stays frozen.
	expectPanic(t, "join after start", "order is frozen", func() { join(dave, id) })
	// Wrong amount is refused.
	expectPanic(t, "wrong amount", "exactly the contribution", func() {
		contribute(alice, id, chain.Coins{{Denom: "ugnot", Amount: 99}})
	})
	// Two members pay, early release is refused.
	asUser(alice)
	sendCoins(100)
	Contribute(cross(cur), id)
	asUser(bob)
	sendCoins(100)
	Contribute(cross(cur), id)
	expectPanic(t, "early release", "pot is not full", func() { release(cur, id) })
	if get(id).Held != 200 {
		t.Fatalf("held changed after refused release: %d", get(id).Held)
	}
	// Double pay is refused.
	expectPanic(t, "double pay", "already paid", func() {
		contribute(alice, id, chain.Coins{{Denom: "ugnot", Amount: 100}})
	})
	// Missed payment is visible in Render.
	if !strings.Contains(Render("0"), "missed so far") {
		t.Fatalf("render does not show missed payments")
	}
	// Complete the round, release once, second release refused.
	asUser(carol)
	sendCoins(100)
	Contribute(cross(cur), id)
	asUser(bob)
	got := Release(cross(cur), id)
	if got != alice {
		t.Fatalf("paid %s, want alice", got)
	}
	expectPanic(t, "double release", "pot is not full", func() { release(cur, id) })
	if balance(cur, alice) != 300 {
		t.Fatalf("alice balance %d, want exactly one pot", balance(cur, alice))
	}
	c := get(id)
	if c.Members[0] != alice || c.Members[1] != bob || c.Members[2] != carol {
		t.Fatalf("order changed: %v", c.Members)
	}
}

func TestRefundStuckRound(cur realm, t *testing.T) {
	reset()
	asUser(alice)
	id := CreateCircle(cross(cur), "Stuck circle", 100, 3, 50)
	asUser(bob)
	Join(cross(cur), id)
	asUser(carol)
	Join(cross(cur), id)
	asUser(alice)
	Start(cross(cur), id)
	asUser(alice)
	sendCoins(100)
	Contribute(cross(cur), id)
	asUser(bob)
	sendCoins(100)
	Contribute(cross(cur), id)
	// Refund before deadline is refused.
	expectPanic(t, "early refund", "deadline has not passed", func() { refundStuckRound(cur, alice, id) })
	testing.SetHeight(1000)
	RefundStuckRound(cross(cur), id)
	if balance(cur, alice) != 100 || balance(cur, bob) != 100 {
		t.Fatalf("refunds wrong: alice %d bob %d", balance(cur, alice), balance(cur, bob))
	}
	c := get(id)
	if c.State != stateCancelled || c.Held != 0 {
		t.Fatalf("state %s held %d after refund", c.State, c.Held)
	}
}

func TestCancelBeforeStart(cur realm, t *testing.T) {
	reset()
	asUser(alice)
	id := CreateCircle(cross(cur), "Cancel me", 100, 2, 50)
	expectPanic(t, "non organizer cancel", "only the organizer", func() { cancelBeforeStart(bob, id) })
	asUser(alice)
	CancelBeforeStart(cross(cur), id)
	if get(id).State != stateCancelled {
		t.Fatalf("state %s, want cancelled", get(id).State)
	}
}
