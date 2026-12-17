#!/bin/bash
# Deploy Ajo Lock to Onyx testnet and run a real demo circle.
# Needs the deployer key funded from https://faucet.gno.land first.
set -u
cd "$(dirname "$0")/.."
PW=$(cut -d= -f2 .env.local)
GK="./tools/gnokey.sh"
HOME_DIR="$PWD/.gnokey"
REMOTE="https://rpc.latest.testnets.gno.land:443"
CHAIN="onyx-1"
DEPLOYER="g1ys2tt2s0g6pt5c4hhprmuwzjw3hz8ccgad5hs6"
MEMBER2="g1dq7f7dpuwwyx46e9zf5rn9tzh8getzzp7cuaul"
MEMBER3="g1tm5usdsdftw7x5fau3dr0rqn9ynzup8e343h9s"
PKG="gno.land/r/$DEPLOYER/ajolock"
LOG="docs/deploy-log.txt"
mkdir -p docs
: > "$LOG"

run() {
  echo "== $1" | tee -a "$LOG"
  shift
  printf '%s\n' "$PW" | "$@" 2>&1 | tee -a "$LOG"
  echo "exit:$?" | tee -a "$LOG"
}

echo "Deployer balance:"
$GK query "bank/balances/$DEPLOYER" -remote "$REMOTE" | tee -a "$LOG"

# Prepare deploy package with matching module path, no test file.
rm -rf /tmp/ajolock-deploy
cp -r realm /tmp/ajolock-deploy
sed -i "s|gno.land/r/dev/ajolock|$PKG|" /tmp/ajolock-deploy/gnomod.toml
rm -f /tmp/ajolock-deploy/ajolock_test.gno

run "deploy realm" $GK maketx addpkg -home "$HOME_DIR" -insecure-password-stdin \
  -pkgpath "$PKG" -pkgdir /tmp/ajolock-deploy \
  -simulate skip -gas-fee 1000000ugnot -gas-wanted 60000000 \
  -chainid "$CHAIN" -remote "$REMOTE" deployer

echo "Waiting for package approval..."
sleep 20

run "fund member2" $GK maketx send -home "$HOME_DIR" -insecure-password-stdin \
  -to "$MEMBER2" -send 2000000ugnot \
  -simulate skip -gas-fee 100000ugnot -gas-wanted 10000000 \
  -chainid "$CHAIN" -remote "$REMOTE" deployer

run "fund member3" $GK maketx send -home "$HOME_DIR" -insecure-password-stdin \
  -to "$MEMBER3" -send 2000000ugnot \
  -simulate skip -gas-fee 100000ugnot -gas-wanted 10000000 \
  -chainid "$CHAIN" -remote "$REMOTE" deployer

call() {
  local label="$1" key="$2" func="$3"; shift 3
  run "$label" $GK maketx call -home "$HOME_DIR" -insecure-password-stdin \
    -pkgpath "$PKG" -func "$func" "$@" \
    -simulate skip -gas-fee 100000ugnot -gas-wanted 10000000 \
    -chainid "$CHAIN" -remote "$REMOTE" "$key"
}

call "create circle" deployer CreateCircle -args "Demo Ajo" -args 100000 -args 3 -args 100000
call "join member2" member2 Join -args 0
call "join member3" member3 Join -args 0
call "start circle" deployer Start -args 0
call "contribute deployer" deployer Contribute -args 0 -send 100000ugnot
call "cheat early release, expect refusal" deployer Release -args 0
call "contribute member2" member2 Contribute -args 0 -send 100000ugnot
call "contribute member3" member3 Contribute -args 0 -send 100000ugnot
call "release pot to seat 0" member2 Release -args 0
call "cheat double release, expect refusal" member2 Release -args 0
call "round 2 contribute deployer" deployer Contribute -args 0 -send 100000ugnot

echo "Realm page: https://onyx.testnets.gno.land/r/$DEPLOYER/ajolock" | tee -a "$LOG"
echo "Done. Log at $LOG"
