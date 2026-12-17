#!/usr/bin/env python3
"""Run the audited Ajo Lock realm through a real Onyx scenario matrix.
Throwaway testnet keys only. Password is read from .env.local and never printed.
"""
import base64, json, os, re, shutil, subprocess, sys, time, urllib.request
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
PW = (ROOT / ".env.local").read_text().strip().split("=", 1)[1]
GK = str(ROOT / "tools/gnokey.sh")
HOME = str(ROOT / ".gnokey")
REMOTE = "https://rpc.latest.testnets.gno.land:443"
CHAIN = "onyx-1"
DEPLOYER = "g1ys2tt2s0g6pt5c4hhprmuwzjw3hz8ccgad5hs6"
DEPLOYER2 = "g1q48tdud7qygundfna8ll99g54e7rp4qtzha62t"
MEMBER4 = "g1es4jqanael9capnfvr6gepn22wkteayqvl2s7h"
PKG = f"gno.land/r/{DEPLOYER2}/ajolock"
results = []

def height_now():
    u = urlparse(os.environ["https_proxy"])
    proxy = f"http://{u.username}:{u.password}@198.19.0.1:3128"
    op = urllib.request.build_opener(urllib.request.ProxyHandler({"https": proxy, "http": proxy}))
    d = json.load(op.open("https://rpc.onyx.testnets.gno.land/status", timeout=20))
    return int(d["result"]["sync_info"]["latest_block_height"])

def run(label, expect, argv):
    p = subprocess.run(argv, input=PW + "\n", capture_output=True, text=True, cwd=ROOT, timeout=180)
    out = p.stdout + p.stderr
    h = re.search(r"HEIGHT:\s+(\d+)", out)
    tx = re.search(r"TX HASH:\s+(\S+)", out)
    txhex = base64.b64decode(tx.group(1)).hex() if tx else ""
    ok = "OK!" in out
    err = ""
    m = re.search(r'format:"([^"]+)"', out)
    if m:
        err = m.group(1)
    elif not ok:
        err = out.strip().splitlines()[-1][:200] if out.strip() else "no output"
    status = "success" if ok else "refused"
    rec = {"label": label, "expect": expect, "status": status,
           "height": int(h.group(1)) if h else None, "hash": txhex, "error": err}
    results.append(rec)
    print(f"{len(results):02d} {status:7s} expect={expect:7s} h={rec['height']} {label} {err}", flush=True)
    if status != expect:
        print(out[-3000:])
        raise SystemExit(f"scenario mismatch: {label}")
    return rec

def call(label, expect, key, func, *args, send=None):
    argv = [GK, "maketx", "call", "-home", HOME, "-insecure-password-stdin",
            "-pkgpath", PKG, "-func", func]
    for a in args:
        argv += ["-args", str(a)]
    if send:
        argv += ["-send", send]
    argv += ["-simulate", "skip", "-gas-fee", "100000ugnot", "-gas-wanted", "10000000",
             "-chainid", CHAIN, "-remote", REMOTE, key]
    return run(label, expect, argv)

def main():
    if os.environ.get("RESUME"):
        results.extend([
            {"label": "Deploy attempt at mismatched path ajolock2 refused", "expect": "refused", "status": "refused", "height": 1916328, "hash": "b8215065f06b43d8839218bf230c39e6ae188cac23b5c0ee17cacecd02589480", "error": "package name does not match path element"},
            {"label": "Fund audited realm deployer", "expect": "success", "status": "success", "height": 1916332, "hash": "f65c55bfb2a67f5d8d74decbe7bf70e3b5392a68f1e0b46b6c9be6216ab07ca7", "error": ""},
            {"label": "Deploy audited realm", "expect": "success", "status": "success", "height": 1916333, "hash": "bc8aa3bed0841066ef32798e1deb093349f288abe759a94597e60b2fbebbbeaa", "error": ""},
            {"label": "Fund member4 throwaway key", "expect": "success", "status": "success", "height": 1916337, "hash": "776de481f80b08f10a58bc100349fafd096425cf91b821a9ba7f9d47acafaac3", "error": ""},
            {"label": "Create before package approval refused", "expect": "refused", "status": "refused", "height": 1916338, "hash": "e0f4b0158fa92d253755a1dcfa65c191008e93e08c600dd063a98c495b06179e", "error": "package approval pending"},
        ])
    else:
        # Deploy audited realm as ajolock2, old ajolock stays as labelled old proof.
        deploy_dir = Path("/tmp/ajolock2-deploy")
        if deploy_dir.exists():
            shutil.rmtree(deploy_dir)
        shutil.copytree(ROOT / "realm", deploy_dir)
        toml = deploy_dir / "gnomod.toml"
        toml.write_text(toml.read_text().replace("gno.land/r/dev/ajolock", PKG))
        (deploy_dir / "ajolock_test.gno").unlink()
        run("Fund audited realm deployer", "success",
            [GK, "maketx", "send", "-home", HOME, "-insecure-password-stdin",
             "-to", DEPLOYER2, "-send", "10000000ugnot", "-simulate", "skip",
             "-gas-fee", "100000ugnot", "-gas-wanted", "10000000",
             "-chainid", CHAIN, "-remote", REMOTE, "deployer"])
        run("Deploy audited realm", "success",
            [GK, "maketx", "addpkg", "-home", HOME, "-insecure-password-stdin",
             "-pkgpath", PKG, "-pkgdir", str(deploy_dir), "-simulate", "skip",
             "-gas-fee", "1000000ugnot", "-gas-wanted", "60000000",
             "-chainid", CHAIN, "-remote", REMOTE, "deployer2"])
        time.sleep(15)
        run("Fund member4 throwaway key", "success",
            [GK, "maketx", "send", "-home", HOME, "-insecure-password-stdin",
             "-to", MEMBER4, "-send", "3000000ugnot", "-simulate", "skip",
             "-gas-fee", "100000ugnot", "-gas-wanted", "10000000",
             "-chainid", CHAIN, "-remote", REMOTE, "deployer"])

    # Circle 0, the public demo circle on the audited realm.
    call("Create Demo Ajo circle 0", "success", "deployer2", "CreateCircle", "Demo Ajo", 100000, 3, 100000)
    call("Duplicate join refused", "refused", "deployer2", "Join", 0)
    call("Join seat 1", "success", "member2", "Join", 0)
    call("Leave before start", "success", "member2", "LeaveBeforeStart", 0)
    call("Rejoin seat 1", "success", "member2", "Join", 0)
    call("Join seat 2", "success", "member3", "Join", 0)
    call("Join full circle refused", "refused", "member4", "Join", 0)
    call("Start by non organizer refused", "refused", "member2", "Start", 0)
    call("Start circle 0, order freezes", "success", "deployer2", "Start", 0)
    call("Join after start refused", "refused", "member4", "Join", 0)
    call("Underpay refused", "refused", "deployer2", "Contribute", 0, send="99999ugnot")
    call("Overpay refused", "refused", "deployer2", "Contribute", 0, send="100001ugnot")
    call("Nonmember contribution refused", "refused", "member4", "Contribute", 0, send="100000ugnot")
    call("Seat 0 contributes round 1", "success", "deployer2", "Contribute", 0, send="100000ugnot")
    call("Double contribution refused", "refused", "deployer2", "Contribute", 0, send="100000ugnot")
    call("Early release refused", "refused", "deployer2", "Release", 0)
    call("Seat 1 contributes round 1", "success", "member2", "Contribute", 0, send="100000ugnot")
    call("Seat 2 contributes round 1", "success", "member3", "Contribute", 0, send="100000ugnot")
    call("Release with attached coins refused", "refused", "member2", "Release", 0, send="1ugnot")
    call("Release 300000 ugnot to seat 0 only", "success", "member2", "Release", 0)
    call("Double release refused", "refused", "member2", "Release", 0)
    call("Seat 0 contributes round 2, seats 1 and 2 missed so far", "success", "deployer2", "Contribute", 0, send="100000ugnot")

    # Circle 1, stuck round refund.
    call("Create refund circle 1", "success", "deployer2", "CreateCircle", "Refund Check", 1000, 3, 10)
    call("Refund circle join seat 1", "success", "member2", "Join", 1)
    call("Refund circle join seat 2", "success", "member3", "Join", 1)
    start = call("Refund circle start", "success", "deployer2", "Start", 1)
    call("Refund circle seat 0 pays", "success", "deployer2", "Contribute", 1, send="1000ugnot")
    call("Refund circle seat 1 pays", "success", "member2", "Contribute", 1, send="1000ugnot")
    call("Early refund refused", "refused", "deployer2", "RefundStuckRound", 1)
    deadline = start["height"] + 10
    while height_now() <= deadline:
        time.sleep(3)
    call("Late contribution after deadline refused", "refused", "member3", "Contribute", 1, send="1000ugnot")
    call("Refund stuck round to payers, circle closes", "success", "member3", "RefundStuckRound", 1)
    call("Second refund refused", "refused", "deployer2", "RefundStuckRound", 1)
    call("Release after refund refused", "refused", "deployer2", "Release", 1)

    # Circle 2, two seat full rotation to finished.
    call("Create finish circle 2", "success", "deployer2", "CreateCircle", "Finish Check", 1000, 2, 100000)
    call("Cancel by non organizer refused", "refused", "member2", "CancelBeforeStart", 2)
    call("Finish circle join seat 1", "success", "member2", "Join", 2)
    call("Finish circle start", "success", "deployer2", "Start", 2)
    call("Finish round 1 seat 0 pays", "success", "deployer2", "Contribute", 2, send="1000ugnot")
    call("Finish round 1 seat 1 pays", "success", "member2", "Contribute", 2, send="1000ugnot")
    call("Finish release to seat 0", "success", "member4", "Release", 2)
    call("Finish round 2 seat 0 pays", "success", "deployer2", "Contribute", 2, send="1000ugnot")
    call("Finish round 2 seat 1 pays", "success", "member2", "Contribute", 2, send="1000ugnot")
    call("Finish release to seat 1, circle finished", "success", "member4", "Release", 2)
    call("Contribution after finish refused", "refused", "deployer2", "Contribute", 2, send="1000ugnot")

    # Circle 3 cancel, plus creation bounds.
    call("Create cancel circle 3", "success", "deployer2", "CreateCircle", "Cancel Check", 1000, 2, 100000)
    call("Cancel before start", "success", "deployer2", "CancelBeforeStart", 3)
    call("Huge contribution refused", "refused", "deployer2", "CreateCircle", "Too Big", 1000000000000001, 3, 50)
    call("One seat circle refused", "refused", "deployer2", "CreateCircle", "Too Small", 1000, 1, 50)

    out = {"realm": PKG, "total": len(results),
           "success": sum(1 for r in results if r["status"] == "success"),
           "refused": sum(1 for r in results if r["status"] == "refused"),
           "transactions": results}
    (ROOT / "docs/audit-tx.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in ("realm", "total", "success", "refused")}))

if __name__ == "__main__":
    main()
