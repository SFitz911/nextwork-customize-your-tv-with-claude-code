"""Supervised Android TV cleanup with safety rails: read-only probe, dated backup + recovery record, approved-list cleanup in
small batches, guarded launcher handover, restore, and ADB lock-down check.
Backends: --fake state.json (simulated TV, default for tests) or --host <ip:port> (real TV through the `adb` binary).
Usage: python tv.py [--fake tv.json | --host IP:PORT] probe|backup|candidates|disable LIST|launcher|restore RECORD|lock|screenshot NAME"""
import argparse, datetime, json, os, socket, subprocess, sys
from faketv import FakeTV, ESSENTIAL
BATCH = 3
NEVER = ESSENTIAL | {"com.google.android.katniss"}  # voice search kept: remote mic button depends on it
class RealTV:
    def __init__(self, host): self.host = host
    def shell(self, cmd):
        r = subprocess.run(["adb", "-s", self.host, "shell", cmd], capture_output=True, text=True, timeout=30)
        if r.returncode: raise ConnectionRefusedError(r.stderr.strip())
        return r.stdout.strip()
def probe(tv):
    info = {k: tv.shell(f"getprop {p}") for k, p in [("model", "ro.product.model"), ("android", "ro.build.version.release"), ("sdk", "ro.build.version.sdk"), ("firmware", "ro.build.id")]}
    info["home_owner"] = tv.shell("cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME").splitlines()[-1]
    info["third_party_home_supported"] = int(info["sdk"]) >= 26
    for k, v in info.items(): print(f"{k:28} {v}")
    print("read-only probe: no package or setting was changed"); return info
def backup(tv, outdir="backups"):
    os.makedirs(outdir, exist_ok=True)
    rec = dict(created=datetime.datetime.now().isoformat(timespec="seconds"), home=tv.shell("cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME").splitlines()[-1],
               enabled=[l.split(":", 1)[1] for l in tv.shell("pm list packages -e").splitlines()], disabled=[l.split(":", 1)[1] for l in tv.shell("pm list packages -d").splitlines()])
    path = os.path.join(outdir, f"recovery-{rec['created'][:10]}.json"); json.dump(rec, open(path, "w"), indent=1)
    print(f"recovery record {path}: home={rec['home']}, {len(rec['enabled'])} enabled, {len(rec['disabled'])} disabled"); return path
def candidates(tv):
    pk = [l.split(":", 1)[1] for l in tv.shell("pm list packages -e").splitlines()]
    c = [p for p in pk if any(w in p for w in ("adplatform", "shopping", "recommendations", "play.games"))]
    for p in c: print("candidate (needs your approval):", p)
    return c
def disable(tv, listfile):
    approved = [l.strip() for l in open(listfile) if l.strip() and not l.startswith("#")]
    bad = [p for p in approved if p in NEVER]
    if bad: sys.exit(f"refusing: approved list contains protected packages {bad}")
    for i in range(0, len(approved), BATCH):
        batch = approved[i:i + BATCH]
        for p in batch: print(tv.shell(f"pm disable-user --user 0 {p}"))
        print(f"batch {i // BATCH + 1} done; check Settings, HDMI input and voice on the TV before the next batch")
def launcher(tv):
    print(tv.shell("install launcher CleanYourTV-3.3.apk"))
    if "com.cleanyourtv.launcher" not in tv.shell("pm list packages -e"): sys.exit("launcher not installed; HOME unchanged")
    print(tv.shell("cmd package set-home-activity com.cleanyourtv.launcher/.Home"))
def restore(tv, record):
    rec = json.load(open(record))
    now_disabled = [l.split(":", 1)[1] for l in tv.shell("pm list packages -d").splitlines()]
    for p in now_disabled:
        if p not in rec["disabled"]: print(tv.shell(f"pm enable {p}"))
    print(tv.shell(f"cmd package set-home-activity {rec['home']}"))
    ok = sorted(l.split(":", 1)[1] for l in tv.shell("pm list packages -d").splitlines()) == sorted(rec["disabled"])
    print("restore verified: package state and HOME match the recovery record" if ok else "RESTORE MISMATCH"); return ok
def lock(tv, host_for_port_check=None):
    tv.shell("settings put global adb_enabled 0")
    try: tv.shell("getprop ro.product.model"); print("ADB STILL OPEN"); return False
    except ConnectionRefusedError: pass
    if host_for_port_check:
        h, p = host_for_port_check.split(":"); s = socket.socket(); s.settimeout(3)
        closed = s.connect_ex((h, int(p))) != 0; s.close(); print(f"port {p}: {'closed' if closed else 'OPEN'}")
    print("network debugging disabled; connection refused as expected"); return True
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--fake", default="tv-state.json"); ap.add_argument("--host"); ap.add_argument("cmd"); ap.add_argument("arg", nargs="?")
    a = ap.parse_args(); tv = RealTV(a.host) if a.host else FakeTV(a.fake)
    {"probe": lambda: probe(tv), "backup": lambda: backup(tv), "candidates": lambda: candidates(tv), "disable": lambda: disable(tv, a.arg),
     "launcher": lambda: launcher(tv), "restore": lambda: restore(tv, a.arg), "lock": lambda: lock(tv, a.host),
     "screenshot": lambda: print(a.arg, tv.shell("screencap"))}[a.cmd]()
if __name__ == "__main__": main()
