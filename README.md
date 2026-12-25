<div align="center">

# PhoneQuiet

**Find out which app showed you that ad. Then turn off the ones your phone came with.**

No root. No app to install. One command to undo.

[Español](README.es.md) · [Supported brands](#supported-brands) · [Is it safe?](#is-it-safe)

![PhoneQuiet finding and turning off ad apps on a simulated phone](assets/demo.gif)

<sub>Recorded on the simulated phone used by the tests.</sub>

</div>

Many Android phones come with apps that show ads, install sponsored games or track how you use them.
Others start showing full-screen ads and never say who they are.
PhoneQuiet reads the history Android already keeps, names the apps, and turns off the built-in ones.

> [!WARNING]
> **Early version (0.2).** `scan` has worked on a Redmi Note 14 with Android 15. `clean` and `undo` have only been tested on a simulated phone.
> Back up what matters, start with `scan`, and please [send a phone report](../../issues/new/choose).

## Use it

You need [Python 3.9+](https://www.python.org/downloads/) and [Google's Platform-Tools](https://developer.android.com/tools/releases/platform-tools), unzipped inside this folder.

1. On the phone, open **Settings > About phone** and tap **Build number** 7 times.
2. In **Developer options**, turn on **USB debugging**. Connect the cable and accept the prompt.
3. On the computer:

```bash
python phonequiet.py who      # which apps showed you ads? changes nothing
python phonequiet.py scan     # built-in ad apps on this phone; changes nothing
python phonequiet.py clean    # turn off ads, installers and trackers
python phonequiet.py undo     # turn everything back on
```

On Windows you can double-click `run-windows.bat`: it shows the plan and asks before doing anything.

| Also | What it does |
|---|---|
| `who --open PACKAGE` | Opens that app's page on the phone, so you can uninstall it |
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

## What `who` can and cannot see

It recognizes the screens of the main ad networks in the last 24 hours, and the apps that opened them before.
If one appeared while you were using something else, it says so. It cannot see floating ads, ads on web pages or small banners.
Showing ads is not proof that an app is malicious: many free apps do it openly.

The history shows which apps you use and when. PhoneQuiet reads it and prints the result; it does not save or send it.

## What it does not do

It does not block ads inside YouTube, websites or apps you installed. For websites and many apps, Android's **Private DNS** setting with an ad-blocking provider helps.

## Thanks

Every entry was checked against the community list of [Universal Android Debloater Next Generation](https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation), the tool to use if you want full control over every package.

MIT license. Not affiliated with any phone brand.
