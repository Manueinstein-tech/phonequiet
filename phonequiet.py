#!/usr/bin/env python3
"""PhoneQuiet: turn off the ads your Android phone came with. No root, fully reversible.

Only the Python standard library and Google's adb are used. Nothing is sent anywhere.
"""
import argparse
import datetime
import hashlib
import json
import locale
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

VERSION = "0.3.1"
HERE = Path(__file__).resolve().parent
NO_WINDOW = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}  # no black flashes on Windows
PACKAGE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+$")
CATEGORIES = ("ads", "installer", "tracking", "optional")
DEFAULT_CATEGORIES = ("ads", "installer", "tracking")

# Never touched, even if a contributor adds one of these to packages.json by mistake.
PROTECTED = {
    "android", "com.android.systemui", "com.android.settings", "com.android.phone",
    "com.android.server.telecom", "com.android.providers.telephony", "com.android.providers.contacts",
    "com.android.providers.media", "com.android.providers.settings", "com.android.providers.downloads",
    "com.android.packageinstaller", "com.android.permissioncontroller", "com.android.shell",
    "com.android.vending", "com.android.webview", "com.google.android.gms", "com.google.android.gsf",
    "com.google.android.webview", "com.google.android.packageinstaller",
    "com.google.android.permissioncontroller", "com.miui.securitycenter", "com.miui.home",
    "com.xiaomi.finddevice", "com.sec.android.app.launcher", "com.samsung.android.fmm",
}

# Screens that belong to advertising networks. Android records the name of every screen an app opens.
AD_SCREENS = {
    "com.google.android.gms.ads.": "Google AdMob", "com.google.android.libraries.ads.": "Google AdMob",
    "com.facebook.ads.": "Meta Audience Network", "com.applovin.": "AppLovin", "com.unity3d.ads.": "Unity Ads",
    "com.unity3d.services.ads.": "Unity Ads", "com.ironsource.": "ironSource", "com.vungle.": "Vungle",
    "com.mbridge.": "Mintegral", "com.bytedance.sdk.openadsdk.": "Pangle", "com.inmobi.": "InMobi",
    "com.chartboost.": "Chartboost", "com.zeus.gmc.sdk.mobileads.": "Xiaomi ads", "com.startapp.": "Start.io",
    "com.adcolony.": "AdColony", "sg.bigo.ads.": "BIGO Ads", "com.tapjoy.": "Tapjoy",
}
# Apps an ad can lead to, or that display ads on behalf of others: they are not the source.
NOT_THE_SOURCE = {"android", "com.android.settings", "com.android.systemui", "com.android.chrome",
                  "com.android.vending", "com.google.android.gms", "com.facebook.katana"}
PROMO_CHANNEL = re.compile(r"recommend|market|promo|advert|offer|deal", re.I)

BRANDS = {
    "xiaomi": ("xiaomi", "redmi", "poco"),
    "samsung": ("samsung",),
    "motorola": ("motorola", "lenovo"),
    "oppo": ("oppo", "realme", "oneplus"),
    "transsion": ("tecno", "infinix", "itel", "transsion"),
    "vivo": ("vivo", "iqoo"),
    "huawei": ("huawei",),
}

TEXT = {
    "en": {
        "no_adb": "adb was not found.\nDownload Google's Platform-Tools and unzip it next to phonequiet.py:\nhttps://developer.android.com/tools/releases/platform-tools",
        "no_device": "No phone found.\n1. On the phone: Settings > About phone > tap Build number 7 times (Xiaomi: MIUI/OS version).\n2. Turn on USB debugging in Developer options.\n3. Connect the cable and accept the prompt on the phone.",
        "unauthorized": "The phone is connected but has not authorized this computer. Unlock it and accept the USB debugging prompt.",
        "many": "More than one phone is connected. Choose one with --serial:",
        "phone": "Phone: {model} (Android {android})",
        "nothing": "Nothing left to turn off. This phone is already quiet.",
        "ads": "Shows ads", "installer": "Installs sponsored apps", "tracking": "Tracks how you use the phone",
        "optional": "Optional apps", "lose": "you lose: {x}",
        "in_use": "kept, you are using it as your default app",
        "found": "{n} to turn off", "optional_hint": "Optional apps stay on. Add them with --optional, or pick some with --only.",
        "confirm": "Turn off {n} apps? You can undo this at any time. [y/N] ", "yes": "y",
        "need_yes": "Not an interactive terminal. Add --yes to confirm.",
        "cancelled": "Cancelled. Nothing was changed.", "dry": "Dry run: nothing was changed.",
        "off": "off", "failed": "not allowed by this phone",
        "strong_hint": "Some apps refused. --strong removes them for your user only; undo reinstalls them.",
        "done": "{n} turned off, {f} refused. Restart the phone to finish.",
        "none_off": "Nothing was turned off: {f} refused. Your phone did not change.", "undo_hint": "To undo: python phonequiet.py undo",
        "no_backup": "There is nothing to undo for this phone.",
        "undo_confirm": "Turn {n} apps back on? [y/N] ", "on": "on", "undone": "{n} restored, {f} failed.",
        "undo_kept": "Failed ones stay in the backup, so you can run undo again.",
        "back": "Came back after an update:", "still": "Still quiet: {n} of {t} apps remain off.",
        "unknown_only": "Not in the list for this phone: {x}",
        "who_today": "Full-screen ads in the last 24 hours",
        "who_popup": "it appeared while you were using something else",
        "who_none": "No full-screen ads recorded in the last 24 hours.",
        "who_before": "Installed apps that have opened ad screens before",
        "who_push": "Promotional notifications in the last 24 hours",
        "who_clean": "Nothing suspicious found.",
        "who_open": "To see an app on the phone and uninstall it there: python phonequiet.py who --open PACKAGE",
        "who_limits": "Floating ads and ads inside web pages leave no record here.",
        "who_missing": "That app is not installed: {x}",
        "who_opened": "Look at the phone: the page of {x} is open.",
        "adb_error": "The phone did not answer: {x}",
    },
    "es": {
        "no_adb": "No se encontró adb.\nDescarga Platform-Tools de Google y descomprímelo junto a phonequiet.py:\nhttps://developer.android.com/tools/releases/platform-tools",
        "no_device": "No se encontró ningún celular.\n1. En el celular: Ajustes > Acerca del teléfono > toca 7 veces Número de compilación (Xiaomi: Versión de MIUI/OS).\n2. Activa Depuración USB en Opciones de desarrollador.\n3. Conecta el cable y acepta el aviso en el celular.",
        "unauthorized": "El celular está conectado, pero no autorizó esta computadora. Desbloquéalo y acepta el aviso de depuración USB.",
        "many": "Hay más de un celular conectado. Elige uno con --serial:",
        "phone": "Celular: {model} (Android {android})",
        "nothing": "No queda nada por apagar. Este celular ya está tranquilo.",
        "ads": "Muestran anuncios", "installer": "Instalan apps patrocinadas", "tracking": "Rastrean cómo usas el celular",
        "optional": "Apps opcionales", "lose": "pierdes: {x}",
        "in_use": "se conserva, es tu app predeterminada",
        "found": "{n} por apagar", "optional_hint": "Las apps opcionales siguen encendidas. Agrégalas con --optional o elige algunas con --only.",
        "confirm": "¿Apagar {n} apps? Puedes deshacerlo cuando quieras. [s/N] ", "yes": "s",
        "need_yes": "No es una terminal interactiva. Agrega --yes para confirmar.",
        "cancelled": "Cancelado. No se cambió nada.", "dry": "Simulación: no se cambió nada.",
        "off": "apagada", "failed": "este celular no lo permite",
        "strong_hint": "Algunas apps se resistieron. --strong las quita solo para tu usuario; undo las reinstala.",
        "done": "{n} apagadas, {f} se resistieron. Reinicia el celular para terminar.",
        "none_off": "No se apagó ninguna: {f} se resistieron. Tu celular no cambió.", "undo_hint": "Para deshacer: python phonequiet.py undo",
        "no_backup": "No hay nada que deshacer en este celular.",
        "undo_confirm": "¿Volver a encender {n} apps? [s/N] ", "on": "encendida", "undone": "{n} restauradas, {f} fallaron.",
        "undo_kept": "Las que fallaron siguen en el respaldo; puedes ejecutar undo otra vez.",
        "back": "Volvieron después de una actualización:", "still": "Todo tranquilo: {n} de {t} apps siguen apagadas.",
        "unknown_only": "No está en la lista para este celular: {x}",
        "who_today": "Anuncios a pantalla completa en las últimas 24 horas",
        "who_popup": "apareció mientras usabas otra cosa",
        "who_none": "No hay anuncios a pantalla completa registrados en las últimas 24 horas.",
        "who_before": "Apps instaladas que ya han abierto pantallas de anuncios",
        "who_push": "Notificaciones promocionales en las últimas 24 horas",
        "who_clean": "No se encontró nada sospechoso.",
        "who_open": "Para ver una app en el celular y desinstalarla ahí: python phonequiet.py who --open PAQUETE",
        "who_limits": "Los anuncios flotantes y los de páginas web no dejan registro aquí.",
        "who_missing": "Esa app no está instalada: {x}",
        "who_opened": "Mira el celular: se abrió la ficha de {x}.",
        "adb_error": "El celular no respondió: {x}",
    },
    "pt": {
        "no_adb": "O adb não foi encontrado.\nBaixe o Platform-Tools do Google e descompacte ao lado do phonequiet.py:\nhttps://developer.android.com/tools/releases/platform-tools",
        "no_device": "Nenhum celular encontrado.\n1. No celular: Configurações > Sobre o telefone > toque 7 vezes em Número da versão (Xiaomi: Versão da MIUI/OS).\n2. Ative a Depuração USB nas Opções do desenvolvedor.\n3. Conecte o cabo e aceite o aviso no celular.",
        "unauthorized": "O celular está conectado, mas não autorizou este computador. Desbloqueie e aceite o aviso de depuração USB.",
        "many": "Há mais de um celular conectado. Escolha um com --serial:",
        "phone": "Celular: {model} (Android {android})",
        "nothing": "Não há mais nada para desligar. Este celular já está tranquilo.",
        "ads": "Mostram anúncios", "installer": "Instalam apps patrocinados", "tracking": "Rastreiam como você usa o celular",
        "optional": "Apps opcionais", "lose": "você perde: {x}",
        "in_use": "mantido, é o seu app padrão",
        "found": "{n} para desligar", "optional_hint": "Os apps opcionais continuam ligados. Inclua com --optional ou escolha alguns com --only.",
        "confirm": "Desligar {n} apps? Você pode desfazer quando quiser. [s/N] ", "yes": "s",
        "need_yes": "Este não é um terminal interativo. Adicione --yes para confirmar.",
        "cancelled": "Cancelado. Nada foi alterado.", "dry": "Simulação: nada foi alterado.",
        "off": "desligado", "failed": "este celular não permite",
        "strong_hint": "Alguns apps resistiram. --strong os remove só para o seu usuário; undo reinstala.",
        "done": "{n} desligados, {f} resistiram. Reinicie o celular para concluir.",
        "none_off": "Nada foi desligado: {f} resistiram. Seu celular não mudou.", "undo_hint": "Para desfazer: python phonequiet.py undo",
        "no_backup": "Não há nada para desfazer neste celular.",
        "undo_confirm": "Ligar {n} apps de novo? [s/N] ", "on": "ligado", "undone": "{n} restaurados, {f} falharam.",
        "undo_kept": "Os que falharam continuam no backup; você pode executar undo de novo.",
        "back": "Voltaram depois de uma atualização:", "still": "Tudo tranquilo: {n} de {t} apps continuam desligados.",
        "unknown_only": "Não está na lista para este celular: {x}",
        "who_today": "Anúncios em tela cheia nas últimas 24 horas",
        "who_popup": "apareceu enquanto você usava outra coisa",
        "who_none": "Nenhum anúncio em tela cheia registrado nas últimas 24 horas.",
        "who_before": "Apps instalados que já abriram telas de anúncios",
        "who_push": "Notificações promocionais nas últimas 24 horas",
        "who_clean": "Nada suspeito encontrado.",
        "who_open": "Para ver um app no celular e desinstalá-lo por lá: python phonequiet.py who --open PACOTE",
        "who_limits": "Anúncios flutuantes e de páginas web não deixam registro aqui.",
        "who_missing": "Esse app não está instalado: {x}",
        "who_opened": "Olhe o celular: a página de {x} foi aberta.",
        "adb_error": "O celular não respondeu: {x}",
    },
}


class QuietError(Exception):
    """A problem the user can act on; shown without a traceback."""


def pick_language(choice=None):
    if choice:
        return choice
    code = os.environ.get("LC_ALL") or os.environ.get("LANG") or locale.getlocale()[0] or ""
    code = code.lower()
    if code.startswith(("es", "spanish")):
        return "es"
    if code.startswith(("pt", "portuguese")):
        return "pt"
    return "en"


def load_packages(path=HERE / "packages.json"):
    items = json.loads(Path(path).read_text(encoding="utf-8"))["packages"]
    for p in items:
        if not PACKAGE_RE.match(p["id"]) or p["id"] in PROTECTED or p["category"] not in CATEGORIES:
            raise QuietError("packages.json: invalid entry " + p["id"])
    return items


def home():
    return Path(os.environ.get("PHONEQUIET_HOME") or Path.home() / ".phonequiet")


def find_adb():
    exe = "adb.exe" if os.name == "nt" else "adb"
    if os.environ.get("PHONEQUIET_ADB"):
        return os.environ["PHONEQUIET_ADB"]
    for folder in (HERE, Path(sys.executable).parent, home()):
        if (folder / "platform-tools" / exe).is_file():
            return str(folder / "platform-tools" / exe)
    return shutil.which("adb")


def first_error(output):
    """The line where the phone says why, without the stack trace."""
    lines = [x.strip() for x in output.splitlines() if x.strip()]
    return next((x for x in lines if re.search(r"exception|error|failure|cannot|not allowed", x, re.I)), "")[:200]


class Phone:
    reason = ""

    def __init__(self, adb, serial, t):
        self.adb, self.serial, self.t = adb, serial, t
        self.brand_raw = " ".join(self.prop(k) for k in ("ro.product.manufacturer", "ro.product.brand")).lower()
        self.model = self.prop("ro.product.model") or "?"
        self.android = self.prop("ro.build.version.release") or "?"
        user = self.sh("am", "get-current-user").strip()
        if not user.isdigit():
            raise QuietError(t["adb_error"].format(x=user or "am get-current-user"))
        self.user = user

    def sh(self, *args):
        try:
            r = subprocess.run([self.adb, "-s", self.serial, "shell", *args], capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=60, stdin=subprocess.DEVNULL, **NO_WINDOW)
        except (OSError, subprocess.TimeoutExpired) as e:
            raise QuietError(self.t["adb_error"].format(x=e))
        if r.returncode and re.search(r"(device .*(not found|offline)|no devices|unauthorized)", r.stderr):
            raise QuietError(self.t["adb_error"].format(x=r.stderr.strip()))
        return r.stdout + r.stderr

    def prop(self, name):
        return self.sh("getprop", name).strip()

    def brand(self):
        words = self.brand_raw.split()
        return next((b for b, names in BRANDS.items() if any(n in words for n in names)), "any")

    def packages(self, flag):
        out = self.sh("pm", "list", "packages", flag, "--user", self.user)
        found = {line[8:].strip() for line in out.splitlines() if line.startswith("package:")}
        if flag == "-e" and not found:  # a phone always has enabled apps: an empty answer is a failure
            raise QuietError(self.t["adb_error"].format(x=out.strip()[:200] or "pm list packages"))
        return found

    def in_use(self):
        """Apps that hold a role the user depends on: launcher, keyboard, browser, dialer, SMS, accessibility."""
        answers = [
            self.sh("cmd", "package", "resolve-activity", "--brief", "--user", self.user,
                    "-a", "android.intent.action.MAIN", "-c", "android.intent.category.HOME"),
            self.sh("settings", "get", "--user", self.user, "secure", "default_input_method"),
            self.sh("settings", "get", "--user", self.user, "secure", "enabled_accessibility_services"),
            self.sh("settings", "get", "--user", self.user, "secure", "sms_default_application"),
        ]
        for role in ("HOME", "BROWSER", "DIALER", "SMS", "ASSISTANT"):
            answers.append(self.sh("cmd", "role", "get-role-holders", "--user", self.user, "android.app.role." + role))
        return {w for a in answers for w in re.split(r"[\s/:;,]+", a) if PACKAGE_RE.match(w)}

    def turn_off(self, pkg, strong):
        """Returns the method that worked, or None. The phone's own list is the proof, not adb's message."""
        self.reason = first_error(self.sh("pm", "disable-user", "--user", self.user, pkg))
        if pkg not in self.packages("-e"):
            return "disable"
        if strong:
            self.reason = first_error(self.sh("pm", "uninstall", "-k", "--user", self.user, pkg))
            if pkg not in self.packages("-e"):
                return "uninstall"
        return None

    def turn_on(self, pkg):
        if pkg not in self.packages("-e"):
            self.sh("cmd", "package", "install-existing", "--user", self.user, pkg)
            self.sh("pm", "enable", "--user", self.user, pkg)
        return pkg in self.packages("-e")


def connect(serial, t):
    adb = find_adb()
    if not adb:
        raise QuietError(t["no_adb"])
    try:
        # Started on its own: a server born inside a captured call would keep that call waiting on Windows.
        subprocess.run([adb, "start-server"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=60, **NO_WINDOW)
        out = subprocess.run([adb, "devices"], capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=60, stdin=subprocess.DEVNULL, **NO_WINDOW).stdout
    except (OSError, subprocess.TimeoutExpired) as e:
        raise QuietError(t["adb_error"].format(x=e))
    rows = [line.split("\t") for line in out.splitlines() if "\t" in line]
    states = {r[0]: r[1].strip() for r in rows}
    if serial:
        states = {k: v for k, v in states.items() if k == serial}
    ready = [k for k, v in states.items() if v == "device"]
    if not ready:
        raise QuietError(t["unauthorized"] if "unauthorized" in states.values() else t["no_device"])
    if len(ready) > 1:
        raise QuietError(t["many"] + "\n  " + "\n  ".join(ready))
    return Phone(adb, ready[0], t)


# ---------- backups: written before each change, so a pulled cable never loses track ----------

def backup_dir(phone):
    return home() / hashlib.sha256(phone.serial.encode()).hexdigest()[:12]


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def open_changes(phone):
    """Every change on this phone that has not been undone: [(path, backup, change)]."""
    result = []
    for path in sorted(backup_dir(phone).glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data["user"] == phone.user:
            result += [(path, data, c) for c in data["changes"] if c["state"] in ("started", "off")]
    return result


def turn_off_apps(phone, todo, strong=False, report=lambda app, ok: None):
    path = backup_dir(phone) / (datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".json")
    data = {"tool": VERSION, "model": phone.model, "android": phone.android, "user": phone.user, "changes": []}
    off = failed = 0
    for p in todo:
        change = {"id": p["id"], "name": p["name"], "state": "started"}
        data["changes"].append(change)
        save(path, data)
        how = phone.turn_off(p["id"], strong)
        change.update(state="off" if how else "refused", how=how)
        if not how:
            change["reason"] = phone.reason
        save(path, data)
        off, failed = off + bool(how), failed + (not how)
        report(p, bool(how))
    return off, failed


def restore_apps(phone, changes, report=lambda name, ok: None):
    ok = failed = 0
    for pkg, name in {c["id"]: c["name"] for _, _, c in changes}.items():
        restored = phone.turn_on(pkg)
        if restored:
            for path, data, c in changes:
                if c["id"] == pkg:
                    c["state"] = "undone"
                    save(path, data)
        ok, failed = ok + restored, failed + (not restored)
        report(name, restored)
    return ok, failed


# ---------- commands ----------

def plan(phone, items):
    enabled, brand, used = phone.packages("-e"), phone.brand(), phone.in_use()
    found = [p for p in items if p["id"] in enabled and p["brand"] in (brand, "any")]
    return [p for p in found if p["id"] not in used], [p for p in found if p["id"] in used]


def print_plan(todo, kept, t, lang):
    for cat in CATEGORIES:
        rows = [p for p in todo if p["category"] == cat]
        if rows:
            print("\n" + t[cat])
        for p in rows:
            extra = "  (" + t["lose"].format(x=p["lose"][lang]) + ")" if "lose" in p else ""
            print("  - {}  [{}]{}".format(p["name"], p["id"], extra))
    for p in kept:
        print("\n  = {}  [{}]  {}".format(p["name"], p["id"], t["in_use"]))


def confirm(question, args, t):
    if args.yes:
        return True
    if not sys.stdin.isatty():
        raise QuietError(t["need_yes"])
    if input("\n" + question).strip().lower() in (t["yes"], "y", "yes", "si", "sí", "sim"):
        return True
    print(t["cancelled"])
    return False


def cmd_scan(phone, args, t, lang):
    todo, kept = plan(phone, load_packages())
    print(t["phone"].format(model=phone.model, android=phone.android))
    if not todo and not kept:
        print(t["nothing"])
        return 0
    print_plan(todo, kept, t, lang)
    print("\n" + t["found"].format(n=sum(p["category"] in DEFAULT_CATEGORIES for p in todo)))
    if any(p["category"] == "optional" for p in todo):
        print(t["optional_hint"])
    return 0


def cmd_clean(phone, args, t, lang):
    todo, kept = plan(phone, load_packages())
    print(t["phone"].format(model=phone.model, android=phone.android))
    if args.only:
        known = {p["id"] for p in todo}
        unknown = [x for x in args.only if x not in known]
        if unknown:
            raise QuietError(t["unknown_only"].format(x=", ".join(unknown)))
        todo = [p for p in todo if p["id"] in args.only]
    elif not args.optional:
        todo = [p for p in todo if p["category"] in DEFAULT_CATEGORIES]
    if not todo:
        print(t["nothing"])
        return 0
    print_plan(todo, kept, t, lang)
    if args.dry_run:
        print("\n" + t["dry"])
        return 0
    if not confirm(t["confirm"].format(n=len(todo)), args, t):
        return 1
    print()
    off, failed = turn_off_apps(phone, todo, args.strong, lambda p, ok: print(
        "  {} {}: {}".format("+" if ok else "!", p["name"], t["off"] if ok else t["failed"])
        + ("" if ok or not phone.reason else "\n      " + phone.reason)))
    print("\n" + t["done" if off else "none_off"].format(n=off, f=failed))
    if failed and not args.strong:
        print(t["strong_hint"])
    if off:
        print(t["undo_hint"])
    return 0


def cmd_undo(phone, args, t, lang):
    changes = open_changes(phone)
    if not changes:
        print(t["no_backup"])
        return 0
    print(t["phone"].format(model=phone.model, android=phone.android))
    names = {c["id"]: c["name"] for _, _, c in changes}
    for pkg, name in names.items():
        print("  - {}  [{}]".format(name, pkg))
    if not confirm(t["undo_confirm"].format(n=len(names)), args, t):
        return 1
    ok, failed = restore_apps(phone, changes, lambda name, done: print(
        "  {} {}: {}".format("+" if done else "!", name, t["on"] if done else t["failed"])))
    print("\n" + t["undone"].format(n=ok, f=failed))
    if failed:
        print(t["undo_kept"])
    return 1 if failed else 0


def ad_network(screen):
    return next((name for prefix, name in AD_SCREENS.items() if screen.startswith(prefix)), None)


def read_usage(text):
    """Reads `dumpsys usagestats`: (ads in the last 24 h, apps with ad screens in older history, promo pushes)."""
    ads, before, pushes = [], {}, {}
    in_day, last_app = False, None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("Last 24 hour events"):
            in_day, last_app = True, None
        elif in_day and line.startswith("time="):
            m = re.match(r'time="([^"]+)" type=(\w+) package=(\S+)(.*)', line)
            if not m:
                continue
            when, kind, pkg, rest = m.groups()
            if kind == "ACTIVITY_RESUMED":
                screen = re.search(r" class=(\S+)", rest)
                network = ad_network(screen.group(1)) if screen else None
                if network and pkg not in NOT_THE_SOURCE:
                    ads.append({"when": when, "id": pkg, "network": network, "popup": last_app not in (None, pkg)})
                last_app = pkg
            elif kind == "NOTIFICATION_INTERRUPTION":
                channel = re.search(r" channelId=(\S+)", rest)
                if channel and PROMO_CHANNEL.search(channel.group(1)):
                    pushes[pkg] = pushes.get(pkg, 0) + 1
        else:
            in_day = False
            m = re.match(r"Token \d+: \[([^\]]+)\]", line)
            if m:
                pkg, *names = m.group(1).split(", ")
                networks = sorted({n for n in map(ad_network, names) if n})
                if networks and pkg not in NOT_THE_SOURCE:
                    before[pkg] = networks
    return ads, before, pushes


def find_ads(phone):
    installed = phone.packages("-e")
    ads, before, pushes = read_usage(phone.sh("dumpsys", "usagestats"))
    here = lambda d: {p: n for p, n in d.items() if p in installed}  # an uninstalled culprit is already solved
    return [a for a in ads if a["id"] in installed], here(before), here(pushes)


def open_app_page(phone, pkg):
    if pkg not in phone.packages("-e"):
        raise QuietError(phone.t["who_missing"].format(x=pkg))
    phone.sh("am", "start", "--user", phone.user, "-a", "android.settings.APPLICATION_DETAILS_SETTINGS",
             "-d", "package:" + pkg)


def cmd_who(phone, args, t, lang):
    if args.open:
        open_app_page(phone, args.open)
        print(t["who_opened"].format(x=args.open))
        return 0
    ads, before, pushes = find_ads(phone)
    print(t["phone"].format(model=phone.model, android=phone.android))
    print("\n" + (t["who_today"] if ads else t["who_none"]))
    for ad in ads:
        print("  {}  {}  ({}){}".format(ad["when"][11:16], ad["id"], ad["network"],
                                        "  <- " + t["who_popup"] if ad["popup"] else ""))
    if before:
        print("\n" + t["who_before"])
        for pkg, networks in sorted(before.items(), key=lambda x: (-len(x[1]), x[0])):
            print("  - {}  ({})".format(pkg, ", ".join(networks)))
    if pushes:
        print("\n" + t["who_push"])
        for pkg, n in sorted(pushes.items(), key=lambda x: (-x[1], x[0])):
            print("  {:>3}  {}".format(n, pkg))
    print("\n" + (t["who_open"] if ads or before or pushes else t["who_clean"]))
    print(t["who_limits"])
    return 0


def cmd_check(phone, args, t, lang):
    names = {c["id"]: c["name"] for _, _, c in open_changes(phone) if c["state"] == "off"}
    if not names:
        print(t["no_backup"])
        return 0
    back = sorted(set(names) & phone.packages("-e"))
    if back:
        print(t["back"])
        for pkg in back:
            print("  - {}  [{}]".format(names[pkg], pkg))
    print(t["still"].format(n=len(names) - len(back), t=len(names)))
    return 0


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--serial", help="phone to use when several are connected (see: adb devices)")
    common.add_argument("--lang", choices=sorted(TEXT), help="language (default: your system's)")
    parser = argparse.ArgumentParser(prog="phonequiet", description="Turn off the ads your Android phone came with.")
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("scan", parents=[common], help="show what would be turned off; changes nothing")
    clean = sub.add_parser("clean", parents=[common], help="turn off ads, sponsored installers and trackers")
    group = clean.add_mutually_exclusive_group()
    group.add_argument("--optional", action="store_true", help="also turn off the optional apps")
    group.add_argument("--only", nargs="+", metavar="PACKAGE", help="turn off only these listed packages")
    clean.add_argument("--strong", action="store_true", help="if an app refuses, remove it for your user (undo reinstalls it)")
    clean.add_argument("--dry-run", action="store_true", help="show the plan and stop")
    clean.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    undo = sub.add_parser("undo", parents=[common], help="turn everything back on")
    undo.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    who = sub.add_parser("who", parents=[common], help="find which apps showed you ads; changes nothing")
    who.add_argument("--open", metavar="PACKAGE", help="open that app's page on the phone, to uninstall it there")
    sub.add_parser("check", parents=[common], help="see whether a system update brought anything back")
    argv = sys.argv[1:] if argv is None else argv
    args = parser.parse_args(argv or ["clean"])  # double-click friendly: shows the plan, then asks
    lang = pick_language(args.lang)
    t = TEXT[lang]
    try:
        phone = connect(args.serial, t)
        return {"scan": cmd_scan, "clean": cmd_clean, "undo": cmd_undo, "check": cmd_check,
                "who": cmd_who}[args.command](phone, args, t, lang)
    except QuietError as e:
        print(e, file=sys.stderr)
        return 2
    except (KeyboardInterrupt, EOFError):
        print("\n" + (t["undo_hint"] if args.command == "clean" else ""), file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
