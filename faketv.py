"""A fake Android TV that answers the adb shell commands this project uses, with persistent state in a JSON file.
It lets the safety workflow (probe -> backup -> approved cleanup -> launcher handover -> restore -> lock ADB) be tested
without a TV. Real TVs are reached with the same tv.py commands through the real `adb` binary."""
import json, os
STOCK = {
 "model": "Demo Google TV 55 (simulated)", "release": "12", "sdk": "31", "firmware": "STVM.240905.001",
 "home": "com.google.android.apps.tv.launcherx/.home.HomeActivity", "adb_tcp_port": 5555, "adb_enabled": True,
 "packages": {p: True for p in [
   "com.google.android.apps.tv.launcherx", "com.google.android.tvrecommendations", "com.google.android.katniss",
   "com.netflix.ninja", "com.google.android.youtube.tv", "com.spotify.tv.android", "com.android.tv.settings",
   "com.google.android.tvlauncher", "com.vendor.adplatform", "com.vendor.shoppingchannel", "com.google.android.play.games",
   "com.android.providers.tv", "com.google.android.inputmethod.latin", "com.vendor.hdmicontrol"]},
}
ESSENTIAL = {"com.android.tv.settings", "com.android.providers.tv", "com.google.android.inputmethod.latin", "com.vendor.hdmicontrol"}
class FakeTV:
    def __init__(self, path): self.path = path; self.s = json.load(open(path)) if os.path.exists(path) else json.loads(json.dumps(STOCK)); self.save()
    def save(self): json.dump(self.s, open(self.path, "w"), indent=1)
    def shell(self, cmd):
        s = self.s; a = cmd.split()
        if not s["adb_enabled"]: raise ConnectionRefusedError("adb: connection refused")
        if cmd == "getprop ro.product.model": return s["model"]
        if cmd == "getprop ro.build.version.release": return s["release"]
        if cmd == "getprop ro.build.version.sdk": return s["sdk"]
        if cmd == "getprop ro.build.id": return s["firmware"]
        if cmd.startswith("cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME"): return "priority=0 preferredOrder=0\n" + s["home"]
        if cmd.startswith("pm list packages"):
            pk = sorted(s["packages"]); dis = "-d" in a; en = "-e" in a
            return "\n".join("package:" + p for p in pk if (not dis or not s["packages"][p]) and (not en or s["packages"][p]))
        if a[:2] == ["pm", "disable-user"]:
            p = a[-1]
            if p in ESSENTIAL: return f"Error: refusing to disable essential package {p}"
            s["packages"][p] = False; self.save(); return f"Package {p} new state: disabled-user"
        if a[:2] == ["pm", "enable"]: s["packages"][a[-1]] = True; self.save(); return f"Package {a[-1]} new state: enabled"
        if a[:2] == ["install", "launcher"]: s["packages"]["com.cleanyourtv.launcher"] = True; self.save(); return "Success"
        if a[:3] == ["cmd", "package", "set-home-activity"]: s["home"] = a[-1]; self.save(); return "Success: set home activity"
        if cmd == "settings put global adb_enabled 0": s["adb_enabled"] = False; s["adb_tcp_port"] = None; self.save(); return ""
        if cmd == "screencap": return f"[screenshot: home={s['home'].split('/')[0]}, disabled={sum(not v for v in s['packages'].values())}]"
        return f"/system/bin/sh: {a[0]}: not supported by fake TV"
