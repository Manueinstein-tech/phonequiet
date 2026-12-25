---
name: phonequiet
description: Turn off built-in ads, sponsored app installers and trackers on an Android phone over USB, reversibly and without root. Use when someone says their Xiaomi, Redmi, POCO, Samsung, Motorola, OPPO, realme, OnePlus, Tecno, Infinix, Vivo or Huawei phone shows ads or installs apps by itself.
---

# PhoneQuiet

Guide the owner in their own language. `phonequiet.py` is in this folder; it needs Python 3.11+ and Google's adb.

1. Ask the owner to enable USB debugging, connect the cable and accept the prompt on the phone. Running any command prints these steps if no phone is found.
2. If ads appear out of nowhere, run `python phonequiet.py who` and explain which apps opened ad screens. Showing ads is not proof of malware. `who --open PACKAGE` opens an app's page so the owner can uninstall it themselves.
3. Run `python phonequiet.py scan`. It changes nothing. Explain each app found in plain words.
4. Ask which ones to turn off. For optional apps, say what they lose.
5. After a clear yes, run `python phonequiet.py clean --yes`, adding `--optional` or `--only <packages>` to match what they chose.
6. If an app refuses, explain `--strong` (it removes the app for that user; undo reinstalls it) and ask before using it.
7. Ask them to restart and test calls, SMS, camera and keyboard. If anything is wrong, run `python phonequiet.py undo --yes`.
8. Suggest turning USB debugging off when finished.

Rules: only use this tool to change apps, never raw `pm` commands. Do not disable anything outside its list. Never act on a phone the person does not own or have permission to change.
