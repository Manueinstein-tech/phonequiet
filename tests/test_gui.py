import json
import time
import unittest
from unittest import mock

from test_phonequiet import MSA, USAGE, Base

try:
    import tkinter
    import gui
    tkinter.Tk().destroy()
except Exception as e:  # no tkinter, or no screen
    raise unittest.SkipTest("no window system: %s" % e)


class Window(Base):
    def setUp(self):
        super().setUp()
        data = self.read()
        for p in ("com.torch", "com.reader", "com.shop"):
            data["packages"][p] = "enabled"
        self.write({**data, "usage": USAGE})
        self.root = tkinter.Tk()
        self.addCleanup(self.root.destroy)
        self.app = gui.App(self.root, "en")
        self.wait()

    def wait(self):
        end = time.time() + 40
        quiet = 0
        while time.time() < end and quiet < 5:
            self.root.update()
            time.sleep(0.05)
            quiet = 0 if self.app.busy else quiet + 1
        self.assertFalse(self.app.busy)

    def texts(self, w=None):
        w = w or self.root
        own = [str(w.cget("text"))] if "text" in w.keys() else []
        return own + [x for c in w.winfo_children() for x in self.texts(c)]

    def click(self, text, w=None):
        for c in (w or self.root).winfo_children():
            if "text" in c.keys() and str(c.cget("text")).startswith(text) and hasattr(c, "invoke"):
                c.invoke()
                self.wait()
                return True
            if self.click(text, c):
                return True
        return False

    def test_whole_visit(self):
        shown = " ".join(self.texts())
        self.assertIn("Redmi Note 14", shown)
        self.assertIn("com.torch", shown)
        self.assertIn("MSA", shown)
        with mock.patch.object(gui.messagebox, "askokcancel", return_value=False):
            self.assertTrue(self.click("Turn off selected"))
        self.assertEqual(self.off(), set())
        with mock.patch.object(gui.messagebox, "askokcancel", return_value=True):
            self.click("Turn off selected")
            self.assertIn(MSA, self.off())
            self.assertNotIn("com.mi.globalbrowser", self.off())
            self.assertTrue(self.click("Turn everything back on"))
        self.assertEqual(self.off(), set())

    def test_refused_apps_can_be_removed_and_restored(self):
        self.edit(refuses=[MSA])
        for answers, state in (([True, False], "enabled"), ([True, True], "gone")):
            with mock.patch.object(gui.messagebox, "askokcancel", side_effect=answers):
                self.click("Turn off selected")
                self.wait()
            self.assertEqual(self.read()["packages"][MSA], state)
        with mock.patch.object(gui.messagebox, "askokcancel", return_value=True):
            self.click("Turn everything back on")
        self.assertEqual(self.off(), set())

    def test_see_on_phone(self):
        self.assertTrue(self.click("See on phone"))
        self.assertIn("APPLICATION_DETAILS_SETTINGS", json.dumps(self.read()["log"][-1]))

    def test_unplugged_and_back(self):
        self.edit(devices={})
        self.click("Search again")
        self.assertIn("No phone found", " ".join(self.texts()))
        self.edit(devices={"SECRET123": "device"})
        self.click("Search again")
        self.assertIn("com.torch", " ".join(self.texts()))

    def test_offers_adb_when_missing(self):
        with mock.patch.object(gui.core, "find_adb", return_value=None):
            self.click("Search again")
        self.assertIn("Download Google's tool", self.texts())

    def test_translations_match(self):
        for lang in ("es", "pt"):
            self.assertEqual(set(gui.TEXT[lang]), set(gui.TEXT["en"]))


if __name__ == "__main__":
    unittest.main()
