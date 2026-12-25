#!/usr/bin/env python3
"""A pretend phone, so the tool can be tested without one. State lives in $FAKE_PHONE (JSON)."""
import json
import os
import sys

path = os.environ["FAKE_PHONE"]
phone = json.load(open(path))
args = sys.argv[1:]


def done(text="", code=0):
    json.dump(phone, open(path, "w"))
    print(text)
    sys.exit(code)


if args == ["start-server"]:
    done()
if args == ["devices"]:
    done("List of devices attached\n" + "\n".join("%s\t%s" % x for x in phone["devices"].items()) + "\n")
assert args[0] == "-s" and args[2] == "shell", args
cmd = args[3:]
line = " ".join(cmd)
pkgs = phone["packages"]
phone.setdefault("log", []).append(line)
if phone.get("dead_after") and len(phone["log"]) > phone["dead_after"]:
    json.dump(phone, open(path, "w"))
    print("error: device '%s' not found" % args[1], file=sys.stderr)
    sys.exit(1)
if cmd[0] == "getprop":
    done(phone["props"].get(cmd[1], ""))
if line == "dumpsys usagestats":
    done(phone.get("usage", ""))
if line == "am get-current-user":
    done("0")
if line.startswith("pm list packages -e"):
    done("\n".join("package:" + p for p, s in pkgs.items() if s == "enabled"))
pkg = cmd[-1]
if line.startswith("pm disable-user"):
    if pkg in phone.get("refuses", []):
        done("Exception: java.lang.SecurityException: Cannot disable system packages.", 255)
    pkgs[pkg] = "disabled"
    done("Package %s new state: disabled-user" % pkg)
if line.startswith("pm uninstall -k"):
    pkgs[pkg] = "gone"
    done("Success")
if line.startswith("cmd package install-existing"):
    if pkgs[pkg] == "gone":
        pkgs[pkg] = "enabled"
    done("Package %s installed for user: 0" % pkg)
if line.startswith("pm enable"):
    if pkg not in phone.get("stuck", []) and pkgs[pkg] != "gone":
        pkgs[pkg] = "enabled"
    done()
if "category.HOME" in line:
    done("priority=0 preferredOrder=0\ncom.miui.home/.launcher.Launcher")
if "role.BROWSER" in line:
    done(phone.get("browser", "com.android.chrome"))
if "default_input_method" in line:
    done("com.google.android.inputmethod.latin/.LatinIME")
done("null")
