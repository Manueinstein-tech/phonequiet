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

VERSION = "0.1.0"
HERE = Path(__file__).resolve().parent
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
        "done": "{n} turned off, {f} refused. Restart the phone to finish.", "undo_hint": "To undo: python phonequiet.py undo",
        "no_backup": "There is nothing to undo for this phone.",
        "undo_confirm": "Turn {n} apps back on? [y/N] ", "on": "on", "undone": "{n} restored, {f} failed.",
        "undo_kept": "Failed ones stay in the backup, so you can run undo again.",
        "back": "Came back after an update:", "still": "Still quiet: {n} of {t} apps remain off.",
        "unknown_only": "Not in the list for this phone: {x}",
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
        "done": "{n} apagadas, {f} se resistieron. Reinicia el celular para terminar.", "undo_hint": "Para deshacer: python phonequiet.py undo",
        "no_backup": "No hay nada que deshacer en este celular.",
        "undo_confirm": "¿Volver a encender {n} apps? [s/N] ", "on": "encendida", "undone": "{n} restauradas, {f} fallaron.",
        "undo_kept": "Las que fallaron siguen en el respaldo; puedes ejecutar undo otra vez.",
        "back": "Volvieron después de una actualización:", "still": "Todo tranquilo: {n} de {t} apps siguen apagadas.",
        "unknown_only": "No está en la lista para este celular: {x}",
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
        "done": "{n} desligados, {f} resistiram. Reinicie o celular para concluir.", "undo_hint": "Para desfazer: python phonequiet.py undo",
        "no_backup": "Não há nada para desfazer neste celular.",
        "undo_confirm": "Ligar {n} apps de novo? [s/N] ", "on": "ligado", "undone": "{n} restaurados, {f} falharam.",
        "undo_kept": "Os que falharam continuam no backup; você pode executar undo de novo.",
        "back": "Voltaram depois de uma atualização:", "still": "Tudo tranquilo: {n} de {t} apps continuam desligados.",
        "unknown_only": "Não está na lista para este celular: {x}",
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


def find_adb():
    exe = "adb.exe" if os.name == "nt" else "adb"
    local = HERE / "platform-tools" / exe
    return os.environ.get("PHONEQUIET_ADB") or (str(local) if local.is_file() else shutil.which("adb"))


class Phone:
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
                               text=True, encoding="utf-8", errors="replace", timeout=60, stdin=subprocess.DEVNULL)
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
        self.sh("pm", "disable-user", "--user", self.user, pkg)
        if pkg not in self.packages("-e"):
            return "disable"
        if strong:
            self.sh("pm", "uninstall", "-k", "--user", self.user, pkg)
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
        out = subprocess.run([adb, "devices"], capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=60, stdin=subprocess.DEVNULL).stdout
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
    root = Path(os.environ.get("PHONEQUIET_HOME") or Path.home() / ".phonequiet")
    return root / hashlib.sha256(phone.serial.encode()).hexdigest()[:12]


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
    path = backup_dir(phone) / (datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".json")
    data = {"tool": VERSION, "model": phone.model, "android": phone.android, "user": phone.user, "changes": []}
    print()
    off = failed = 0
    for p in todo:
        change = {"id": p["id"], "name": p["name"], "state": "started"}
        data["changes"].append(change)
        save(path, data)
        how = phone.turn_off(p["id"], args.strong)
        change["state"] = "off" if how else "refused"
        change["how"] = how
        save(path, data)
        off, failed = off + bool(how), failed + (not how)
        print("  {} {}: {}".format("+" if how else "!", p["name"], t["off"] if how else t["failed"]))
    print("\n" + t["done"].format(n=off, f=failed))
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
    ok = failed = 0
    for pkg, name in names.items():
        restored = phone.turn_on(pkg)
        if restored:
            for path, data, c in changes:
                if c["id"] == pkg:
                    c["state"] = "undone"
                    save(path, data)
        ok, failed = ok + restored, failed + (not restored)
        print("  {} {}: {}".format("+" if restored else "!", name, t["on"] if restored else t["failed"]))
    print("\n" + t["undone"].format(n=ok, f=failed))
    if failed:
        print(t["undo_kept"])
    return 1 if failed else 0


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
    sub.add_parser("check", parents=[common], help="see whether a system update brought anything back")
    argv = sys.argv[1:] if argv is None else argv
    args = parser.parse_args(argv or ["clean"])  # double-click friendly: shows the plan, then asks
    lang = pick_language(args.lang)
    t = TEXT[lang]
    try:
        phone = connect(args.serial, t)
        return {"scan": cmd_scan, "clean": cmd_clean, "undo": cmd_undo, "check": cmd_check}[args.command](phone, args, t, lang)
    except QuietError as e:
        print(e, file=sys.stderr)
        return 2
    except (KeyboardInterrupt, EOFError):
        print("\n" + (t["undo_hint"] if args.command == "clean" else ""), file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
