#!/usr/bin/env python3
"""PhoneQuiet with buttons. All the work is done by phonequiet.py; this file only draws it."""
import io
import os
import queue
import sys
import threading
import tkinter as tk
import urllib.request
import webbrowser
import zipfile
from tkinter import font, messagebox, ttk

import phonequiet as core

GOOGLE = "https://dl.google.com/android/repository/platform-tools-latest-{}.zip"
TERMS = "https://developer.android.com/tools/releases/platform-tools"
INK, SOFT, PAPER, CARD, GREEN, AMBER = "#16202b", "#5b6875", "#f3f5f7", "#ffffff", "#0b7a55", "#9a5b00"

TEXT = {
    "en": {
        "tagline": "Find out which app shows you ads", "search": "Search again", "searching": "Reading the phone...",
        "get_adb": "Download Google's tool", "adb_why": "PhoneQuiet needs adb, Google's free tool for talking to Android phones. It is downloaded once, straight from Google.",
        "adb_ask": "Download Platform-Tools from Google (about 10 MB)? By continuing you accept Google's terms, shown on its page.",
        "adb_terms": "Read Google's terms", "downloading": "Downloading from Google...",
        "adb_fail": "The download failed. Check your internet connection and try again.\n\n{x}",
        "ads": "Apps that showed you ads", "ads_none": "No app here has opened a full-screen ad.",
        "today": "today at {x}, while you were using something else", "today_in": "today at {x}", "before": "earlier",
        "pushes": "{x} promotional notifications in 24 h",
        "ads_note": "Showing ads does not make an app dangerous. Floating ads and web ads are not detected.",
        "open": "See on phone", "opened": "Look at your phone: from that page you can uninstall the app.",
        "factory": "Ad apps your phone came with", "factory_none": "None left on.", "turn_off": "Turn off selected",
        "ask_off": "Turn off {n} apps? You can undo this at any time.", "pick": "Select at least one app.",
        "ask_strong": "Your phone did not allow turning these off:\n\n{x}\n\nRemove them for your user only? They stay in the phone's system, and the undo button reinstalls them.",
        "working": "Working. Do not unplug the phone...", "undo": "Turn everything back on ({n})",
        "ask_undo": "Turn {n} apps back on?", "error": "Something went wrong",
    },
    "es": {
        "tagline": "Descubre qué app te muestra anuncios", "search": "Buscar otra vez", "searching": "Leyendo el celular...",
        "get_adb": "Descargar la herramienta de Google", "adb_why": "PhoneQuiet necesita adb, la herramienta gratuita de Google para comunicarse con celulares Android. Se descarga una sola vez, directamente de Google.",
        "adb_ask": "¿Descargar Platform-Tools de Google (unos 10 MB)? Al continuar aceptas los términos de Google, que están en su página.",
        "adb_terms": "Leer los términos de Google", "downloading": "Descargando de Google...",
        "adb_fail": "La descarga falló. Revisa tu conexión a internet e inténtalo de nuevo.\n\n{x}",
        "ads": "Apps que te mostraron anuncios", "ads_none": "Ninguna app de aquí abrió anuncios a pantalla completa.",
        "today": "hoy a las {x}, mientras usabas otra cosa", "today_in": "hoy a las {x}", "before": "antes",
        "pushes": "{x} notificaciones promocionales en 24 h",
        "ads_note": "Mostrar anuncios no hace peligrosa a una app. No se detectan anuncios flotantes ni de páginas web.",
        "open": "Ver en el celular", "opened": "Mira tu celular: desde esa ficha puedes desinstalar la app.",
        "factory": "Apps publicitarias de fábrica", "factory_none": "No queda ninguna encendida.", "turn_off": "Apagar seleccionadas",
        "ask_off": "¿Apagar {n} apps? Puedes deshacerlo cuando quieras.", "pick": "Selecciona al menos una app.",
        "ask_strong": "Tu celular no permitió apagar estas apps:\n\n{x}\n\n¿Quitarlas solo para tu usuario? Siguen guardadas en el sistema del celular y el botón de deshacer las reinstala.",
        "working": "Trabajando. No desconectes el celular...", "undo": "Volver a encender todo ({n})",
        "ask_undo": "¿Volver a encender {n} apps?", "error": "Algo salió mal",
    },
    "pt": {
        "tagline": "Descubra qual app mostra anúncios", "search": "Procurar de novo", "searching": "Lendo o celular...",
        "get_adb": "Baixar a ferramenta do Google", "adb_why": "O PhoneQuiet precisa do adb, a ferramenta gratuita do Google para se comunicar com celulares Android. Ela é baixada uma única vez, direto do Google.",
        "adb_ask": "Baixar o Platform-Tools do Google (cerca de 10 MB)? Ao continuar, você aceita os termos do Google, que estão na página dele.",
        "adb_terms": "Ler os termos do Google", "downloading": "Baixando do Google...",
        "adb_fail": "O download falhou. Verifique sua conexão com a internet e tente de novo.\n\n{x}",
        "ads": "Apps que mostraram anúncios", "ads_none": "Nenhum app daqui abriu anúncios em tela cheia.",
        "today": "hoje às {x}, enquanto você usava outra coisa", "today_in": "hoje às {x}", "before": "antes",
        "pushes": "{x} notificações promocionais em 24 h",
        "ads_note": "Mostrar anúncios não torna um app perigoso. Anúncios flutuantes e de páginas web não são detectados.",
        "open": "Ver no celular", "opened": "Olhe o celular: nessa página você pode desinstalar o app.",
        "factory": "Apps de publicidade de fábrica", "factory_none": "Nenhum continua ligado.", "turn_off": "Desligar selecionados",
        "ask_off": "Desligar {n} apps? Você pode desfazer quando quiser.", "pick": "Selecione pelo menos um app.",
        "ask_strong": "Seu celular não permitiu desligar estes apps:\n\n{x}\n\nRemover só para o seu usuário? Eles continuam guardados no sistema do celular e o botão de desfazer os reinstala.",
        "working": "Trabalhando. Não desconecte o celular...", "undo": "Ligar tudo de novo ({n})",
        "ask_undo": "Ligar {n} apps de novo?", "error": "Algo deu errado",
    },
}


def read_phone(t):
    phone = core.connect(None, t)
    ads, before, pushes = core.find_ads(phone)
    todo, _ = core.plan(phone, core.load_packages())
    return {"phone": phone, "ads": ads, "before": before, "pushes": pushes, "todo": todo,
            "changes": core.open_changes(phone)}


def download_adb():
    system = {"win32": "windows", "darwin": "darwin"}.get(sys.platform, "linux")
    with urllib.request.urlopen(GOOGLE.format(system), timeout=60) as r:
        archive = zipfile.ZipFile(io.BytesIO(r.read()))
    archive.extractall(core.home(), [n for n in archive.namelist() if n.startswith("platform-tools/")])
    if os.name != "nt":
        (core.home() / "platform-tools" / "adb").chmod(0o755)


def ad_rows(found, tr):
    """One line per app: today's ads first, then older ones, then promotional notifications."""
    rows = {}
    for ad in reversed(found["ads"]):
        rows.setdefault(ad["id"], [tr["today" if ad["popup"] else "today_in"].format(x=ad["when"][11:16]), ad["popup"]])
    for pkg in sorted(found["before"], key=lambda p: (-len(found["before"][p]), p)):
        rows.setdefault(pkg, [tr["before"] + ": " + ", ".join(found["before"][pkg]), False])
    for pkg, n in sorted(found["pushes"].items(), key=lambda x: -x[1]):
        text = tr["pushes"].format(x=n)
        if pkg in rows:
            rows[pkg][0] += "; " + text
        else:
            rows[pkg] = [text, False]
    return [(pkg, *info) for pkg, info in rows.items()]


class App:
    def __init__(self, root, lang):
        self.root, self.lang, self.t, self.tr = root, lang, core.TEXT[lang], TEXT[lang]
        self.results, self.busy, self.found, self.marks = queue.Queue(), False, None, {}
        root.title("PhoneQuiet")
        root.geometry("760x680")
        root.minsize(560, 420)
        root.configure(bg=PAPER)
        style = ttk.Style(root)
        style.theme_use("clam")
        base = "Segoe UI" if os.name == "nt" else "TkDefaultFont"
        family = font.nametofont("TkDefaultFont").actual("family") if base == "TkDefaultFont" else base
        self.f = {"h1": (family, 20, "bold"), "h2": (family, 13, "bold"), "b": (family, 10, "bold"), "p": (family, 10)}
        style.configure("TButton", font=self.f["p"], padding=(12, 7), background="#e3e8ec", foreground=INK, borderwidth=0)
        style.map("TButton", background=[("disabled", "#edf0f2"), ("active", "#d3dbe1")], foreground=[("disabled", "#9aa5af")])
        style.configure("Go.TButton", background=GREEN, foreground="#ffffff", font=self.f["b"])
        style.map("Go.TButton", background=[("disabled", "#a9cfc1"), ("active", "#096347")], foreground=[("disabled", "#ffffff")])
        style.configure("TCheckbutton", background=CARD, foreground=INK, font=self.f["b"])
        style.map("TCheckbutton", background=[("active", CARD)])

        head = tk.Frame(root, bg=PAPER)
        head.pack(fill="x", padx=24, pady=(18, 8))
        self.again = ttk.Button(head, text=self.tr["search"], command=self.search)
        self.again.pack(side="right")
        tk.Label(head, text="PhoneQuiet", font=self.f["h1"], bg=PAPER, fg=INK).pack(anchor="w")
        self.sub = tk.Label(head, text=self.tr["tagline"], font=self.f["p"], bg=PAPER, fg=SOFT)
        self.sub.pack(anchor="w")
        self.status = tk.Label(root, font=self.f["p"], bg=PAPER, fg=SOFT, anchor="w", justify="left", wraplength=700)
        self.status.pack(side="bottom", fill="x", padx=24, pady=(4, 14))
        box = tk.Frame(root, bg=PAPER)
        box.pack(fill="both", expand=True, padx=(24, 8))
        self.canvas = tk.Canvas(box, bg=PAPER, highlightthickness=0)
        bar = ttk.Scrollbar(box, command=self.canvas.yview)
        bar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.configure(yscrollcommand=bar.set)
        self.body = tk.Frame(self.canvas, bg=PAPER)
        window = self.canvas.create_window(0, 0, window=self.body, anchor="nw")
        self.body.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(window, width=e.width - 12))
        root.bind_all("<MouseWheel>", lambda e: self.scroll(-1 if e.delta > 0 else 1))
        root.bind_all("<Button-4>", lambda e: self.scroll(-1))
        root.bind_all("<Button-5>", lambda e: self.scroll(1))
        self.poll()
        self.search()

    def scroll(self, way):
        if self.body.winfo_height() > self.canvas.winfo_height():
            self.canvas.yview_scroll(way * 2, "units")

    # ---------- work happens off the window's thread ----------

    def run(self, message, work, then):
        if self.busy:
            return
        self.busy = True
        self.status.configure(text=message, fg=SOFT)
        self.enable(False)

        def job():
            try:
                self.results.put((then, work(), None))
            except Exception as e:  # shown to the person; a window has no console to print to
                self.results.put((then, None, e))
        threading.Thread(target=job, daemon=True).start()

    def poll(self):
        try:
            then, value, error = self.results.get_nowait()
        except queue.Empty:
            pass
        else:
            self.busy = False
            self.status.configure(text="")
            self.enable(True)
            then(value, error)
        self.root.after(80, self.poll)

    def enable(self, on):
        def walk(w):
            for child in w.winfo_children():
                if isinstance(child, (ttk.Button, ttk.Checkbutton)):
                    child.state(["!disabled" if on else "disabled"])
                walk(child)
        walk(self.root)

    # ---------- screens ----------

    def clear(self):
        for w in self.body.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)

    def card(self, title=None):
        c = tk.Frame(self.body, bg=CARD, padx=18, pady=14)
        c.pack(fill="x", pady=(0, 14))
        if title:
            tk.Label(c, text=title, font=self.f["h2"], bg=CARD, fg=INK).pack(anchor="w", pady=(0, 6))
        return c

    def note(self, parent, text, color=SOFT, font="p"):
        label = tk.Label(parent, text=text, font=self.f[font], bg=CARD, fg=color, justify="left", anchor="w")
        label.pack(fill="x", anchor="w", pady=2)
        label.bind("<Configure>", lambda e: label.configure(wraplength=max(200, e.width - 4)))

    def search(self):
        if core.find_adb():
            self.run(self.tr["searching"], lambda: read_phone(self.t), self.show)
        else:
            self.show_adb()

    def show_adb(self):
        self.clear()
        c = self.card()
        self.note(c, self.tr["adb_why"], INK)
        ttk.Button(c, text=self.tr["get_adb"], style="Go.TButton", command=self.get_adb).pack(side="left", pady=(10, 0))
        ttk.Button(c, text=self.tr["adb_terms"], command=lambda: webbrowser.open(TERMS)).pack(side="left", padx=10, pady=(10, 0))

    def get_adb(self):
        if messagebox.askokcancel("PhoneQuiet", self.tr["adb_ask"], parent=self.root):
            self.run(self.tr["downloading"], download_adb, self.got_adb)

    def got_adb(self, _, error):
        if error:
            messagebox.showerror("PhoneQuiet", self.tr["adb_fail"].format(x=error), parent=self.root)
        self.search()

    def show(self, found, error):
        self.clear()
        self.found, self.marks = found, {}
        if error:
            self.sub.configure(text=self.tr["tagline"])
            known = isinstance(error, core.QuietError)
            self.note(self.card(None if known else self.tr["error"]), str(error) if known else repr(error), INK)
            return
        phone = found["phone"]
        self.sub.configure(text=self.t["phone"].format(model=phone.model, android=phone.android))
        c = self.card(self.tr["ads"])
        rows = ad_rows(found, self.tr)
        for pkg, detail, popup in rows:
            line = tk.Frame(c, bg=CARD)
            line.pack(fill="x", pady=4)
            ttk.Button(line, text=self.tr["open"], command=lambda p=pkg: self.open(p)).pack(side="right", padx=(10, 0))
            text = tk.Frame(line, bg=CARD)
            text.pack(side="left", fill="x", expand=True)
            self.note(text, pkg, INK, "b")
            self.note(text, detail, AMBER if popup else SOFT)
        if not rows:
            self.note(c, self.tr["ads_none"])
        self.note(c, self.tr["ads_note"])

        c = self.card(self.tr["factory"])
        for cat in core.CATEGORIES:
            for p in (p for p in found["todo"] if p["category"] == cat):
                mark = self.marks[p["id"]] = tk.BooleanVar(self.root, cat in core.DEFAULT_CATEGORIES)
                ttk.Checkbutton(c, text=p["name"], variable=mark).pack(anchor="w", pady=(6, 0))
                detail = self.t["lose"].format(x=p["lose"][self.lang]) if "lose" in p else self.t[cat]
                detail = detail[0].upper() + detail[1:]
                tk.Label(c, text=detail, font=self.f["p"], bg=CARD, fg=SOFT).pack(anchor="w", padx=(24, 0))
        buttons = tk.Frame(c, bg=CARD)
        if found["todo"]:
            ttk.Button(buttons, text=self.tr["turn_off"], style="Go.TButton", command=self.turn_off).pack(side="left", padx=(0, 10))
        else:
            self.note(c, self.tr["factory_none"])
        undoable = len({x["id"] for _, _, x in found["changes"]})
        if undoable:
            ttk.Button(buttons, text=self.tr["undo"].format(n=undoable), command=self.undo).pack(side="left")
        buttons.pack(anchor="w", pady=(12, 0))

    # ---------- actions ----------

    def open(self, pkg):
        def after(_, error):
            self.status.configure(text=str(error) if error else self.tr["opened"], fg=AMBER if error else GREEN)
        self.run(self.tr["searching"], lambda: core.open_app_page(self.found["phone"], pkg), after)

    def turn_off(self):
        chosen = [p for p in self.found["todo"] if self.marks[p["id"]].get()]
        if not chosen:
            self.status.configure(text=self.tr["pick"], fg=AMBER)
        elif messagebox.askokcancel("PhoneQuiet", self.tr["ask_off"].format(n=len(chosen)), parent=self.root):
            self.turn_off_now(chosen)

    def turn_off_now(self, chosen, strong=False):
        phone, refused = self.found["phone"], []

        def work():
            return core.turn_off_apps(phone, chosen, strong,
                                      lambda app, ok: ok or refused.append((app, phone.reason)))

        def offer():
            names = "\n".join("- " + app["name"] for app, _ in refused)
            if refused and not strong and messagebox.askokcancel(
                    "PhoneQuiet", self.tr["ask_strong"].format(x=names), icon="warning", default="cancel", parent=self.root):
                self.turn_off_now([app for app, _ in refused], strong=True)
            elif refused and refused[0][1]:
                self.status.configure(text=self.status.cget("text") + "\n" + refused[0][1])
        self.change(work, "done", offer)

    def undo(self):
        n = len({x["id"] for _, _, x in self.found["changes"]})
        if messagebox.askokcancel("PhoneQuiet", self.tr["ask_undo"].format(n=n), parent=self.root):
            self.change(lambda: core.restore_apps(self.found["phone"], self.found["changes"]), "undone")

    def change(self, work, message, finally_=lambda: None):
        def after(result, error):
            key = "none_off" if message == "done" and not error and not result[0] else message
            text = str(error) if error else self.t[key].format(n=result[0], f=result[1])

            def refreshed(found, problem):
                self.show(found, problem)
                self.status.configure(text=text, fg=AMBER if error or result[1] else GREEN)
                if not error and not problem:
                    finally_()
            self.run(self.tr["searching"], lambda: read_phone(self.t), refreshed)
        self.run(self.tr["working"], work, after)


def main():
    if os.name == "nt":
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # sharp text on high-resolution screens
    root = tk.Tk()
    App(root, core.pick_language())
    root.mainloop()


if __name__ == "__main__":
    main()
