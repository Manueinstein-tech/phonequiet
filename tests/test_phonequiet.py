import contextlib
import io
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import phonequiet  # noqa: E402

MSA, STATS, BROWSER = "com.miui.msa.global", "com.miui.analytics", "com.mi.globalbrowser"


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.state = self.dir / "phone.json"
        fake = ROOT / "tests" / "fake_adb.py"
        if os.name == "nt":
            adb = self.dir / "adb.bat"
            adb.write_text('@"%s" "%s" %%*\n' % (sys.executable, fake))
        else:
            adb = self.dir / "adb"
            adb.write_text('#!/bin/sh\nexec "%s" "%s" "$@"\n' % (sys.executable, fake))
            adb.chmod(adb.stat().st_mode | stat.S_IEXEC)
        env = {"FAKE_PHONE": str(self.state), "PHONEQUIET_ADB": str(adb), "PHONEQUIET_HOME": str(self.dir / "home")}
        patch = mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)
        self.write({
            "devices": {"SECRET123": "device"},
            "props": {"ro.product.manufacturer": "Xiaomi", "ro.product.brand": "Redmi",
                      "ro.product.model": "Redmi Note 14", "ro.build.version.release": "16"},
            "packages": {p: "enabled" for p in (MSA, STATS, BROWSER, "com.miui.home", "com.android.systemui",
                                                "com.facebook.system", "com.sec.android.app.sbrowser", "com.whatsapp")},
        })

    def write(self, data):
        self.state.write_text(json.dumps(data))

    def read(self):
        return json.loads(self.state.read_text())

    def edit(self, **changes):
        self.write({**self.read(), **changes})

    def off(self):
        return {p for p, s in self.read()["packages"].items() if s != "enabled"}

    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = phonequiet.main([*args, "--lang", "en"])
        return code, out.getvalue()


class Cleaning(Base):
    def test_scan_and_dry_run_change_nothing(self):
        self.assertEqual(self.run_cli("scan")[0], 0)
        self.assertEqual(self.run_cli("clean", "--dry-run")[0], 0)
        self.assertEqual(self.off(), set())
        self.assertFalse((self.dir / "home").exists())
        self.assertFalse([x for x in self.read()["log"] if x.startswith(("pm disable", "pm uninstall"))])

    def test_clean_turns_off_only_the_listed_apps_of_this_brand(self):
        code, out = self.run_cli("clean", "--yes")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.off(), {MSA, STATS, "com.facebook.system"})

    def test_optional_and_only(self):
        self.run_cli("clean", "--yes", "--only", BROWSER)
        self.assertEqual(self.off(), {BROWSER})
        self.run_cli("clean", "--yes", "--optional")
        self.assertIn(MSA, self.off())
        self.assertNotIn("com.sec.android.app.sbrowser", self.off())  # another brand's app

    def test_only_rejects_anything_outside_the_list(self):
        code, _ = self.run_cli("clean", "--yes", "--only", "com.whatsapp")
        self.assertEqual((code, self.off()), (2, set()))

    def test_default_browser_is_kept(self):
        self.edit(browser=BROWSER)
        _, out = self.run_cli("clean", "--yes", "--optional")
        self.assertNotIn(BROWSER, self.off())
        self.assertIn("default app", out)

    def test_needs_confirmation(self):
        with mock.patch.object(sys, "stdin", io.StringIO("y\n")):
            code, _ = self.run_cli("clean")
        self.assertEqual((code, self.off()), (2, set()))

    def test_nothing_off_does_not_ask_for_a_restart(self):
        self.edit(refuses=[MSA])
        _, out = self.run_cli("clean", "--yes", "--only", MSA)
        self.assertIn("did not change", out)
        self.assertNotIn("Restart", out)

    def test_refusal_is_reported_and_strong_works_and_is_undone(self):
        self.edit(refuses=[MSA])
        _, out = self.run_cli("clean", "--yes")
        self.assertIn("1 refused", out)
        self.assertIn("Cannot disable system packages", out)
        self.assertNotIn(MSA, self.off())
        self.run_cli("clean", "--yes", "--strong")
        self.assertEqual(self.read()["packages"][MSA], "gone")
        self.assertEqual(self.run_cli("undo", "--yes")[0], 0)
        self.assertEqual(self.off(), set())


class Undoing(Base):
    def test_undo_restores_only_what_the_tool_changed(self):
        data = self.read()
        data["packages"][STATS] = "disabled"  # the owner turned this one off before
        self.write(data)
        self.run_cli("clean", "--yes")
        self.assertEqual(self.run_cli("undo", "--yes")[0], 0)
        self.assertEqual(self.off(), {STATS})
        self.assertIn("nothing to undo", self.run_cli("undo", "--yes")[1])

    def test_failed_undo_can_be_repeated(self):
        self.run_cli("clean", "--yes")
        self.edit(stuck=[MSA])
        self.assertEqual(self.run_cli("undo", "--yes")[0], 1)
        self.edit(stuck=[])
        self.assertEqual(self.run_cli("undo", "--yes")[0], 0)
        self.assertEqual(self.off(), set())

    def test_cable_pulled_at_any_moment_is_recoverable(self):
        self.run_cli("clean", "--yes", "--dry-run")
        before = len(self.read()["log"])
        for extra in range(1, 9):
            self.edit(log=[], dead_after=before + extra)
            self.run_cli("clean", "--yes")
            self.edit(log=[], dead_after=0)
            self.run_cli("undo", "--yes")
            self.assertEqual(self.off(), set(), "cable pulled after %d more commands" % extra)

    def test_backup_of_another_phone_is_not_used(self):
        self.run_cli("clean", "--yes")
        self.edit(devices={"OTHER": "device"})
        self.assertIn("nothing to undo", self.run_cli("undo", "--yes")[1])

    def test_check_reports_what_an_update_brought_back(self):
        self.run_cli("clean", "--yes")
        data = self.read()
        data["packages"][MSA] = "enabled"
        self.write(data)
        _, out = self.run_cli("check")
        self.assertIn(MSA, out)
        self.assertIn("2 of 3", out)

    def test_serial_is_not_stored(self):
        self.run_cli("clean", "--yes")
        for f in (self.dir / "home").rglob("*"):
            self.assertNotIn("SECRET123", str(f) + (f.read_text() if f.is_file() else ""))


USAGE = """user=0
  Last 24 hour events (timeRange="24/12/2026, 3:39 p.m. - 25/12/2026, 3:39 p.m." )
    time="2026-12-25 09:00:00" type=ACTIVITY_RESUMED package=com.miui.home class=com.miui.home.launcher.Launcher flags=0x0
    time="2026-12-25 09:01:00" type=ACTIVITY_RESUMED package=com.torch class=com.google.android.gms.ads.AdActivity taskRootPackage=com.torch flags=0x0
    time="2026-12-25 10:00:00" type=ACTIVITY_RESUMED package=com.game class=com.game.Main flags=0x0
    time="2026-12-25 10:01:00" type=ACTIVITY_PAUSED package=com.game class=com.game.Main flags=0x0
    time="2026-12-25 10:01:00" type=ACTIVITY_RESUMED package=com.game class=com.applovin.adview.FullscreenActivity flags=0x0
    time="2026-12-25 11:00:00" type=NOTIFICATION_INTERRUPTION package=com.shop channelId=big_promo_push flags=0x0
    time="2026-12-25 11:05:00" type=NOTIFICATION_INTERRUPTION package=com.whatsapp channelId=group_chat_defaults_5 flags=0x0
  In-memory daily stats
    time="2026-12-25 12:00:00" type=ACTIVITY_RESUMED package=com.other class=com.vungle.warren.AdActivity flags=0x0
  UsageStatsDatabase:
      Token 1: [com.miui.home]
      Token 2: [com.reader, com.reader.Main, com.google.android.gms.ads.AdActivity, com.bytedance.sdk.openadsdk.activity.TTAdActivity]
      Token 3: [com.uninstalled, com.google.android.gms.ads.AdActivity]
      Token 4: [com.android.settings, com.facebook.ads.AudienceNetworkActivity]
"""


class Finding(Base):
    def setUp(self):
        super().setUp()
        data = self.read()
        for p in ("com.torch", "com.game", "com.shop", "com.reader", "com.android.settings"):
            data["packages"][p] = "enabled"
        self.write({**data, "usage": USAGE})

    def test_reads_the_history(self):
        ads, before, pushes = phonequiet.read_usage(USAGE.replace("\n", "\r\n"))
        self.assertEqual([(a["id"], a["popup"]) for a in ads], [("com.torch", True), ("com.game", False)])
        self.assertEqual(before["com.reader"], ["Google AdMob", "Pangle"])
        self.assertNotIn("com.android.settings", before)
        self.assertEqual(pushes, {"com.shop": 1})

    def test_who_reports_and_changes_nothing(self):
        code, out = self.run_cli("who")
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"09:01  com\.torch .*something else")
        self.assertIn("com.reader", out)
        self.assertNotIn("com.uninstalled", out)
        self.assertEqual(self.off(), set())
        self.assertFalse((self.dir / "home").exists())

    def test_open(self):
        self.assertEqual(self.run_cli("who", "--open", "com.torch")[0], 0)
        self.assertIn("package:com.torch", self.read()["log"][-1])
        self.assertEqual(self.run_cli("who", "--open", "com.torch; reboot")[0], 2)

    def test_phone_without_history(self):
        self.edit(usage="")
        self.assertIn("Nothing suspicious", self.run_cli("who")[1])


class Connecting(Base):
    def test_messages(self):
        for devices, text in (({}, "No phone found"), ({"A": "unauthorized"}, "authorized"),
                              ({"A": "device", "B": "device"}, "--serial")):
            self.edit(devices=devices)
            code, out = self.run_cli("scan")
            self.assertEqual(code, 2)
            self.assertIn(text, out)
        self.assertEqual(self.run_cli("scan", "--serial", "B")[0], 0)


class Data(unittest.TestCase):
    def test_list(self):
        items = phonequiet.load_packages()
        self.assertEqual(len(items), len({p["id"] for p in items}))
        for p in items:
            self.assertIn(p["brand"], [*phonequiet.BRANDS, "any"])
            if p["category"] == "optional":
                self.assertEqual(set(p["lose"]), {"en", "es", "pt"})

    def test_protected_apps_cannot_be_listed(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.json"
            f.write_text(json.dumps({"packages": [{"id": "com.android.systemui", "category": "ads"}]}))
            with self.assertRaises(phonequiet.QuietError):
                phonequiet.load_packages(f)

    def test_translations_match(self):
        import re
        fields = lambda s: sorted(re.findall(r"{(\w+)}", s))
        for lang in ("es", "pt"):
            self.assertEqual(set(phonequiet.TEXT[lang]), set(phonequiet.TEXT["en"]))
            for k, v in phonequiet.TEXT["en"].items():
                self.assertEqual(fields(v), fields(phonequiet.TEXT[lang][k]), k)


if __name__ == "__main__":
    unittest.main()
