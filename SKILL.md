---
name: phonequiet
description: Turn off built-in ads, sponsored app installers and trackers on an Android phone over USB, reversibly and without root. Use when someone says their Xiaomi, Redmi, POCO, Samsung, Motorola, OPPO, realme, OnePlus, Tecno, Infinix, Vivo or Huawei phone shows ads or installs apps by itself.
---

# PhoneQuiet

Guide the owner in their own language. `phonequiet.py` is in this folder; it needs Python 3.9+ and Google's adb.

1. Ask the owner to enable USB debugging, connect the cable and accept the prompt on the phone. Running any command prints these steps if no phone is found.
2. Run `python phonequiet.py scan`. It changes nothing. Explain each app found in plain words.
3. Ask which ones to turn off. For optional apps, say what they lose.
4. After a clear yes, run `python phonequiet.py clean --yes`, adding `--optional` or `--only <packages>` to match what they chose.
5. If an app refuses, explain `--strong` (it removes the app for that user; undo reinstalls it) and ask before using it.
6. Ask them to restart and test calls, SMS, camera and keyboard. If anything is wrong, run `python phonequiet.py undo --yes`.
7. Suggest turning USB debugging off when finished.

Rules: only use this tool to change apps, never raw `pm` commands. Do not disable anything outside its list. Never act on a phone the person does not own or have permission to change.
