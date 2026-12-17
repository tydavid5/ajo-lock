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
	testing.SetOriginSend(chain.Coins{})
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
	asUser(alice)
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

func setupStarted(cur realm, t *testing.T, name string, contribution int64, seats int, window int64) int {
	reset()
	members := []address{alice, bob, carol, dave}
	id := createCircle(alice, name, contribution, seats, window)
	for i := 1; i < seats; i++ {
		join(members[i], id)
	}
	start(alice, id)
	return id
}

func pay(cur realm, who address, id int, amount int64) {
	testing.IssueCoins(realmAddr(), chain.Coins{{Denom: "ugnot", Amount: amount}})
	contribute(who, id, chain.Coins{{Denom: "ugnot", Amount: amount}})
}

func TestCreateBoundsAndName(cur realm, t *testing.T) {
	reset()
	asUser(alice)
	expectPanic(t, "empty name", "name must", func() { createCircle(alice, "  ", 100, 3, 50) })
	expectPanic(t, "long name", "name must", func() { createCircle(alice, strings.Repeat("a", 61), 100, 3, 50) })
	expectPanic(t, "markdown name", "not allowed", func() { createCircle(alice, "[x](http://evil)", 100, 3, 50) })
	expectPanic(t, "newline name", "not allowed", func() { createCircle(alice, "a\nb", 100, 3, 50) })
	expectPanic(t, "zero contribution", "safe bound", func() { createCircle(alice, "x", 0, 3, 50) })
	expectPanic(t, "negative contribution", "safe bound", func() { createCircle(alice, "x", -5, 3, 50) })
	expectPanic(t, "huge contribution", "safe bound", func() { createCircle(alice, "x", maxContribution+1, 3, 50) })
	expectPanic(t, "one seat", "seats must", func() { createCircle(alice, "x", 100, 1, 50) })
	expectPanic(t, "too many seats", "seats must", func() { createCircle(alice, "x", 100, 51, 50) })
	expectPanic(t, "window small", "window must", func() { createCircle(alice, "x", 100, 3, 9) })
	expectPanic(t, "window huge", "window must", func() { createCircle(alice, "x", 100, 3, maxWindowBlocks+1) })
	id := createCircle(alice, "  Trimmed name  ", maxContribution, 50, maxWindowBlocks)
	if get(id).Name != "Trimmed name" {
		t.Fatalf("name not trimmed: %q", get(id).Name)
	}
	if CircleCount() != 1 || TotalHeld() != 0 {
		t.Fatalf("count or held wrong")
	}
}

func TestJoinLeaveAndOrganizerPowers(cur realm, t *testing.T) {
	reset()
	asUser(alice)
	id := CreateCircle(cross(cur), "Join circle", 100, 3, 50)
	expectPanic(t, "duplicate join", "already a member", func() { join(alice, id) })
	asUser(bob)
	Join(cross(cur), id)
	expectPanic(t, "organizer leave", "must cancel", func() { leaveBeforeStart(alice, id) })
	expectPanic(t, "nonmember leave", "only members", func() { leaveBeforeStart(dave, id) })
	leaveBeforeStart(bob, id)
	if len(get(id).Members) != 1 {
		t.Fatalf("leave did not remove seat")
	}
	// Bob can rejoin after leaving, seat order is join order again.
	asUser(bob)
	if seat := Join(cross(cur), id); seat != 1 {
		t.Fatalf("rejoin seat %d", seat)
	}
	asUser(carol)
	Join(cross(cur), id)
	expectPanic(t, "join full", "full", func() { join(dave, id) })
	expectPanic(t, "non organizer start", "only the organizer", func() { start(bob, id) })
	asUser(alice)
	Start(cross(cur), id)
	expectPanic(t, "start twice", "already started", func() { start(alice, id) })
	expectPanic(t, "leave after start", "order is frozen", func() { leaveBeforeStart(bob, id) })
	expectPanic(t, "cancel after start", "only an open", func() { cancelBeforeStart(alice, id) })
	expectPanic(t, "bad circle id", "not found", func() { join(dave, 99) })
	expectPanic(t, "negative circle id", "not found", func() { join(dave, -1) })
}

func TestContributeGuards(cur realm, t *testing.T) {
	id := setupStarted(cur, t, "Pay guards", 100, 3, 50)
	expectPanic(t, "nonmember pay", "only members", func() {
		contribute(dave, id, chain.Coins{{Denom: "ugnot", Amount: 100}})
	})
	expectPanic(t, "underpay", "exactly", func() {
		contribute(alice, id, chain.Coins{{Denom: "ugnot", Amount: 99}})
	})
	expectPanic(t, "overpay", "exactly", func() {
		contribute(alice, id, chain.Coins{{Denom: "ugnot", Amount: 101}})
	})
	expectPanic(t, "zero pay", "exactly", func() { contribute(alice, id, chain.Coins{}) })
	expectPanic(t, "wrong denom", "exactly", func() {
		contribute(alice, id, chain.Coins{{Denom: "uatom", Amount: 100}})
	})
	expectPanic(t, "multi coin", "exactly", func() {
		contribute(alice, id, chain.Coins{{Denom: "ugnot", Amount: 50}, {Denom: "ugnot", Amount: 50}})
	})
	if get(id).Held != 0 || TotalHeld() != 0 {
		t.Fatalf("refused payments changed held")
	}
	pay(cur, alice, id, 100)
	if get(id).Held != 100 || TotalHeld() != 100 {
		t.Fatalf("held accounting wrong")
	}
	// Late payment after deadline is refused, refund is the only exit.
	testing.SetHeight(1000)
	expectPanic(t, "late pay", "deadline has passed", func() {
		contribute(bob, id, chain.Coins{{Denom: "ugnot", Amount: 100}})
	})
}

func TestAttachedCoinsRefused(cur realm, t *testing.T) {
	reset()
	// Every non-contribution entry point calls assertNoSend first.
	// Public entry calls inside a closure lose origin context in the
	// test runner, so the guard is exercised directly here and with
	// a real attached-send transaction on testnet.
	testing.SetOriginSend(chain.Coins{{Denom: "ugnot", Amount: 1}})
	expectPanic(t, "attached coins", "do not attach", func() { assertNoSend() })
	testing.SetOriginSend(chain.Coins{})
	assertNoSend()
}

func TestRefundGuardsAndAccounting(cur realm, t *testing.T) {
	id := setupStarted(cur, t, "Refund guards", 100, 3, 50)
	pay(cur, alice, id, 100)
	pay(cur, bob, id, 100)
	testing.SetHeight(1000)
	expectPanic(t, "nonmember refund", "only members", func() { refundStuckRound(cur, dave, id) })
	beforeAlice := balance(cur, alice)
	beforeBob := balance(cur, bob)
	asUser(carol)
	RefundStuckRound(cross(cur), id)
	if balance(cur, alice)-beforeAlice != 100 || balance(cur, bob)-beforeBob != 100 {
		t.Fatalf("refund amounts wrong")
	}
	c := get(id)
	if c.Held != 0 || TotalHeld() != 0 || c.PaidTotal[0] != 0 || c.PaidTotal[1] != 0 {
		t.Fatalf("refund accounting wrong held %d paid %v", c.Held, c.PaidTotal)
	}
	expectPanic(t, "refund twice", "not running", func() { refundStuckRound(cur, alice, id) })
	expectPanic(t, "release after refund", "not running", func() { release(cur, id) })
	expectPanic(t, "pay after refund", "not running", func() {
		contribute(carol, id, chain.Coins{{Denom: "ugnot", Amount: 100}})
	})
}

func TestFullPotCannotRefundAndFinishGuards(cur realm, t *testing.T) {
	id := setupStarted(cur, t, "Finish guards", 100, 2, 50)
	pay(cur, alice, id, 100)
	pay(cur, bob, id, 100)
	testing.SetHeight(1000)
	expectPanic(t, "refund full pot", "release it instead", func() { refundStuckRound(cur, alice, id) })
	// Full pot can still release after the deadline.
	asUser(dave)
	if got := Release(cross(cur), id); got != alice {
		t.Fatalf("paid %s want alice", got)
	}
	testing.SetHeight(1010)
	pay(cur, alice, id, 100)
	pay(cur, bob, id, 100)
	asUser(dave)
	if got := Release(cross(cur), id); got != bob {
		t.Fatalf("paid %s want bob", got)
	}
	if get(id).State != stateFinished {
		t.Fatalf("state %s want finished", get(id).State)
	}
	expectPanic(t, "pay after finish", "not running", func() {
		contribute(alice, id, chain.Coins{{Denom: "ugnot", Amount: 100}})
	})
	expectPanic(t, "release after finish", "not running", func() { release(cur, id) })
	expectPanic(t, "refund after finish", "not running", func() { refundStuckRound(cur, alice, id) })
}

func TestCancelGuards(cur realm, t *testing.T) {
	reset()
	asUser(alice)
	id := CreateCircle(cross(cur), "Cancel guards", 100, 2, 50)
	CancelBeforeStart(cross(cur), id)
	expectPanic(t, "join cancelled", "not open", func() { join(bob, id) })
	expectPanic(t, "start cancelled", "already started or closed", func() { start(alice, id) })
	expectPanic(t, "release cancelled", "not running", func() { release(cur, id) })
	expectPanic(t, "pay cancelled", "not running", func() {
		contribute(alice, id, chain.Coins{{Denom: "ugnot", Amount: 100}})
	})
}

func TestRenderCapAndMissed(cur realm, t *testing.T) {
	reset()
	for i := 0; i < 25; i++ {
		createCircle(alice, "Circle", 100, 2, 50)
	}
	out := Render("")
	if !strings.Contains(out, "latest 20 of 25") {
		t.Fatalf("render cap note missing")
	}
	if strings.Count(out, "## Circle") != 20 {
		t.Fatalf("render listed %d circles", strings.Count(out, "## Circle"))
	}
	if !strings.Contains(Render("24"), "Circle 24") {
		t.Fatalf("numeric render failed")
	}
	if !strings.Contains(Render("99"), "not found") {
		t.Fatalf("bad render id not handled")
	}
}
