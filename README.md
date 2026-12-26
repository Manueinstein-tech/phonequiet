<div align="center">

# PhoneQuiet

**Find out which app showed you that ad. Then turn off the ones your phone came with.**

No root. Nothing to install on the phone. One click to undo.

**[Website](https://manueinstein-tech.github.io/phonequiet/en/)** · [Español](README.es.md) · [Supported brands](#supported-brands) · [Is it safe?](#is-it-safe)

![How to use PhoneQuiet: turn on USB debugging, connect the phone, see which app showed an ad and when, open it to uninstall it, and turn off built-in ad apps](assets/how-to.gif)

<sub>The real window with example data. The phone is a drawing.</sub>

</div>

Many Android phones come with apps that show ads, install sponsored games or track how you use them.
Others start showing full-screen ads and never say who they are.
PhoneQuiet reads the history Android already keeps, names the apps, and turns off the built-in ones.

> [!WARNING]
> **Early version (0.3).** On a Redmi Note 14 with Android 15 it found apps that had opened ads, showed the time of a recent one, removed a built-in app and restored it. Other models are untested.
> Back up what matters, start with one app, and please [send a phone report](../../issues/new/choose).

## Use it

**Windows:** download `PhoneQuiet.exe` from [Releases](../../releases) and open it. The first time, it offers to download Google's adb tool.
The file is not signed, so Windows may warn you. You can compare its SHA-256 or run the source instead.

**macOS, Linux or from source:** with [Python 3.11+](https://www.python.org/downloads/), run `python gui.py`.

### Prepare the phone

1. On the phone, open **Settings > About phone** and tap **Build number** 7 times (Xiaomi: **OS version**).
2. In **Developer options**, turn on **USB debugging**. Connect the cable and accept the prompt.
3. Turn USB debugging off when you finish.

### Prefer the terminal?

![The same steps in a terminal, on a simulated phone](assets/demo.gif)

```bash
python phonequiet.py who      # which apps showed you ads? changes nothing
python phonequiet.py scan     # built-in ad apps on this phone; changes nothing
python phonequiet.py clean    # turn off ads, installers and trackers
python phonequiet.py undo     # turn everything back on
```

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
- **It disables apps instead of deleting them.** Recent Xiaomi phones block that, so PhoneQuiet asks whether to remove the app for your user only. The original stays in the system and undo reinstalls it.
- **It saves a backup before each change**, so `undo` works even if the cable comes out halfway.
- **It sends nothing anywhere.** It only goes online if you ask it to download adb from Google. The code has no dependencies.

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
