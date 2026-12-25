<div align="center">

# PhoneQuiet

**You paid for the phone. Turn off its ads.**

No root. No app to install. One command to undo.

[Español](README.es.md) · [Supported brands](#supported-brands) · [Is it safe?](#is-it-safe)

![PhoneQuiet finding and turning off ad apps on a simulated phone](assets/demo.gif)

<sub>Recorded on the simulated phone used by the tests.</sub>

</div>

Many Android phones come with apps that show ads, install sponsored games or track how you use them.
PhoneQuiet finds the ones on *your* phone, explains each one, and turns them off.

> [!WARNING]
> **Early version (0.1).** It passes its automated tests on a simulated phone, but has not been confirmed on real models yet.
> Back up what matters, start with `scan`, and please [send a phone report](../../issues/new/choose).

## Use it

You need [Python 3.9+](https://www.python.org/downloads/) and [Google's Platform-Tools](https://developer.android.com/tools/releases/platform-tools), unzipped inside this folder.

1. On the phone, open **Settings > About phone** and tap **Build number** 7 times.
2. In **Developer options**, turn on **USB debugging**. Connect the cable and accept the prompt.
3. On the computer:

```bash
python phonequiet.py scan     # look, change nothing
python phonequiet.py clean    # turn off ads, installers and trackers
python phonequiet.py undo     # turn everything back on
```

On Windows you can double-click `run-windows.bat`: it shows the plan and asks before doing anything.

| Also | What it does |
|---|---|
| `clean --optional` | Also turns off the brand's browser, video app and similar |
| `clean --only PACKAGE` | Turns off just the ones you name |
| `clean --strong` | If an app refuses, removes it for your user. `undo` reinstalls it |
| `check` | Tells you if a system update brought something back |
| `--lang en\|es\|pt` | Changes the language |

### With an AI agent

Open this folder in Claude Code, Codex or a similar agent and say: *"Use SKILL.md to clean my phone."*

## Supported brands

Xiaomi, Redmi, POCO · Samsung · Motorola · OPPO, realme, OnePlus · Tecno, Infinix, itel · Vivo · Huawei

On any brand, it also looks for carrier app installers and Facebook's hidden services. The full list is in [`packages.json`](packages.json).

## Is it safe?

- **It only touches a short, reviewed list.** Your launcher, keyboard, dialer and other default apps are skipped.
- **It disables, it does not delete.** Your data stays on the phone.
- **It saves a backup before each change**, so `undo` works even if the cable comes out halfway.
- **It sends nothing anywhere.** The code is one readable file with no dependencies.

Still, phones differ. Changing system apps is at your own risk.

## What it does not do

It does not block ads inside YouTube, websites or apps you installed. For websites and many apps, Android's **Private DNS** setting with an ad-blocking provider helps.

## Thanks

Every entry was checked against the community list of [Universal Android Debloater Next Generation](https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation), the tool to use if you want full control over every package.

MIT license. Not affiliated with any phone brand.
