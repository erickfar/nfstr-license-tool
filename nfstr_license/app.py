"""Tkinter interface for the NFSTR License Tool.

Compact window: status card, four actions and a live log of everything the
tool touches.  Built with plain tkinter/ttk so the packaged build has no
runtime dependencies.
"""
from __future__ import annotations

import datetime
import os
import queue
import threading
import webbrowser
import tkinter as tk
from tkinter import messagebox, ttk

from . import __version__, donation, i18n, license_fix, winapi
from .i18n import LANGUAGES, tr
from .theme import (
    ACCENT, BG, DANGER, FAINT, FG, INFO, MUTED, SUCCESS, SURFACE, SURFACE_2,
    SURFACE_3, WARN, apply_theme, font, make_logo, mono,
)

APP_TITLE = "Need for Speed: The Run"
WINDOW_W, WINDOW_H = 780, 620
MIN_W, MIN_H = 700, 560


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE + " \u2014 " + tr("Restaurador de licencia"))
        self.configure(bg=BG)
        self.minsize(MIN_W, MIN_H)
        self.geometry("{0}x{1}".format(WINDOW_W, WINDOW_H))

        apply_theme(self)
        self._queue = queue.Queue()
        self._busy = False
        self._state = None
        self._widgets = {}      # widget -> ("text", key)

        self._logo = make_logo(38)
        self._build()
        self.after(80, self._drain)
        self.after(150, self.refresh)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

    # ------------------------------------------------------------------ ui
    def _build(self) -> None:
        header = ttk.Frame(self, style="Header.TFrame", padding=(16, 12))
        header.pack(fill="x")

        tk.Label(header, image=self._logo, bg=SURFACE, borderwidth=0).pack(side="left", padx=(0, 12))

        titles = ttk.Frame(header, style="Header.TFrame")
        titles.pack(side="left", fill="x", expand=True)
        ttk.Label(titles, text=APP_TITLE, style="Title.TLabel").pack(anchor="w")
        sub = ttk.Label(titles, text=tr("Restaurador de licencia"), style="Subtitle.TLabel")
        sub.pack(anchor="w")
        self._widgets[sub] = ("text", "Restaurador de licencia")

        right = ttk.Frame(header, style="Header.TFrame")
        right.pack(side="right")

        self.btn_donate = ttk.Button(right, text="\u2665  " + tr("Donar"),
                                     style="Donate.TButton", command=self.show_donation)
        self.btn_donate.pack(side="right", padx=(8, 0))
        self._widgets[self.btn_donate] = ("text", "Donar")

        self.btn_lang = ttk.Menubutton(right, text=i18n.language_name(i18n.LANG),
                                       style="Ghost.TButton", width=11)
        menu = tk.Menu(self.btn_lang, tearoff=0, bg=SURFACE_2, fg=FG,
                       activebackground=ACCENT, activeforeground="#140a04",
                       borderwidth=0, font=font(9))
        for code in LANGUAGES:
            menu.add_command(label=i18n.LANGUAGES[code],
                             command=lambda c=code: self._set_language(c))
        self.btn_lang["menu"] = menu
        self.btn_lang.pack(side="right")

        body = ttk.Frame(self, padding=(16, 12, 16, 10))
        body.pack(fill="both", expand=True)

        sec = ttk.Label(body, text=tr("Estado del juego"), style="Section.TLabel")
        sec.pack(anchor="w", pady=(0, 6))
        self._widgets[sec] = ("text", "Estado del juego")

        card = ttk.Frame(body, style="Card.TFrame", padding=12)
        card.pack(fill="x")
        self.rows = {}
        for key in ("Carpeta del juego", "Licencia DRM", "EA app", "Permisos"):
            row = ttk.Frame(card, style="Card.TFrame")
            row.pack(fill="x", pady=2)
            lab = ttk.Label(row, text=tr(key), style="CardMuted.TLabel", width=18, anchor="w")
            lab.pack(side="left")
            val = ttk.Label(row, text="\u2014", style="CardValue.TLabel", anchor="w")
            val.pack(side="left", fill="x", expand=True)
            self.rows[key] = val
            self._widgets[lab] = ("text", key)

        actions = ttk.Frame(body)
        actions.pack(fill="x", pady=(12, 4))
        self.btn_scan = ttk.Button(actions, text=tr("Comprobar estado"), command=self.refresh)
        self.btn_scan.pack(side="left")
        self.btn_repair = ttk.Button(actions, text=tr("Reparar licencia"),
                                     style="Accent.TButton", command=self.repair)
        self.btn_repair.pack(side="left", padx=8)
        self.btn_folder = ttk.Button(actions, text=tr("Abrir carpeta"), command=self.open_folder)
        self.btn_folder.pack(side="left")
        self.btn_admin = ttk.Button(actions, text=tr("Reiniciar como administrador"),
                                    style="Ghost.TButton", command=self.elevate)
        self.btn_admin.pack(side="right")
        for w, k in ((self.btn_scan, "Comprobar estado"), (self.btn_repair, "Reparar licencia"),
                     (self.btn_folder, "Abrir carpeta"),
                     (self.btn_admin, "Reiniciar como administrador")):
            self._widgets[w] = ("text", k)

        hint = ttk.Label(
            body,
            text=tr("Cuándo usar esta herramienta: cuando el juego se cierra solo a los pocos "
                    "segundos de pulsar Jugar, normalmente tras cambiar hardware o reinstalar "
                    "Windows. Si el juego arranca bien, no hace falta."),
            style="Hint.TLabel", wraplength=720, justify="left")
        hint.pack(fill="x", pady=(10, 0))
        self._widgets[hint] = ("text", "Cuándo usar esta herramienta: cuando el juego se cierra solo a los pocos "
                                       "segundos de pulsar Jugar, normalmente tras cambiar hardware o reinstalar "
                                       "Windows. Si el juego arranca bien, no hace falta.")

        logbar = ttk.Frame(body)
        logbar.pack(fill="x", pady=(10, 4))
        lab = ttk.Label(logbar, text=tr("Registro"), style="Section.TLabel")
        lab.pack(side="left")
        self._widgets[lab] = ("text", "Registro")
        self.btn_clear = ttk.Button(logbar, text=tr("Limpiar registro"),
                                    style="Ghost.TButton", command=self.clear_log)
        self.btn_clear.pack(side="right")
        self._widgets[self.btn_clear] = ("text", "Limpiar registro")

        logwrap = ttk.Frame(body)
        logwrap.pack(fill="both", expand=True)
        self.log_view = tk.Text(logwrap, height=9, bg=SURFACE_2, fg=MUTED,
                                insertbackground=ACCENT, relief="flat", borderwidth=0,
                                font=mono(9), wrap="word", padx=10, pady=8, state="disabled")
        self.log_view.pack(side="left", fill="both", expand=True)
        sb = ttk.Scrollbar(logwrap, orient="vertical", command=self.log_view.yview,
                           style="Dark.Vertical.TScrollbar")
        sb.pack(side="right", fill="y")
        self.log_view.configure(yscrollcommand=sb.set)
        self.log_view.tag_configure("info", foreground=MUTED)
        self.log_view.tag_configure("ok", foreground=SUCCESS)
        self.log_view.tag_configure("warn", foreground=WARN)
        self.log_view.tag_configure("err", foreground=DANGER)
        self.log_view.tag_configure("head", foreground=ACCENT)

        footer = ttk.Frame(self, padding=(16, 6, 16, 10))
        footer.pack(fill="x")
        ttk.Label(footer, text="v{0}".format(__version__), style="Faint.TLabel").pack(side="left")
        note = ttk.Label(footer, text="  \u00b7  " + tr("Sin telemetría, sin cuentas, sin conexión."),
                         style="Faint.TLabel")
        note.pack(side="left")
        self._widgets[note] = ("text", "Sin telemetría, sin cuentas, sin conexión.")
        self.btn_about = ttk.Button(footer, text=tr("Acerca de"), style="Ghost.TButton",
                                    command=self.show_about)
        self.btn_about.pack(side="right")
        self._widgets[self.btn_about] = ("text", "Acerca de")

    def retranslate(self) -> None:
        for widget, (kind, key) in list(self._widgets.items()):
            try:
                widget.configure(text=("\u2665  " + tr(key)) if key == "Donar" else tr(key))
            except tk.TclError:
                pass
        self.btn_lang.configure(text=i18n.language_name(i18n.LANG))
        self.title(APP_TITLE + " \u2014 " + tr("Restaurador de licencia"))
        self._paint_status()

    def _set_language(self, code: str) -> None:
        if code not in LANGUAGES:
            return
        i18n.set_language(code)
        i18n.save_language(code)
        self.retranslate()

    # ------------------------------------------------------------------ log
    def log(self, msg: str, kind: str = "info") -> None:
        """Thread-safe: queue a log line for the UI thread."""
        self._queue.put(("log", (msg, kind)))

    def _drain(self) -> None:
        """Runs on the UI thread: consume queued log lines and worker results."""
        while True:
            try:
                kind, payload = self._queue.get_nowait()
            except queue.Empty:
                break
            if kind == "log":
                self._append(payload[0], payload[1])
            elif kind == "scan_done":
                self._scan_done(payload)
            elif kind == "repair_done":
                self._repair_done(payload)
        self.after(80, self._drain)

    def _append(self, msg: str, kind: str = "info") -> None:
        stamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_view.configure(state="normal")
        self.log_view.insert("end", "{0}  ".format(stamp), "info")
        self.log_view.insert("end", msg + "\n", kind)
        self.log_view.see("end")
        self.log_view.configure(state="disabled")

    def clear_log(self) -> None:
        self.log_view.configure(state="normal")
        self.log_view.delete("1.0", "end")
        self.log_view.configure(state="disabled")

    # ------------------------------------------------------------------ status
    def _paint_status(self) -> None:
        s = self._state
        if s is None:
            for lbl in self.rows.values():
                lbl.configure(text="\u2014", style="CardValue.TLabel")
            return

        self.rows["Carpeta del juego"].configure(
            text=s.game_dir or tr("No encontrada"),
            style="CardValue.TLabel" if s.game_dir else "Bad.TLabel")

        status = s.status_key
        style = {"Correcta": "Ok.TLabel", "Caducada": "Warn.TLabel"}.get(status, "Bad.TLabel")
        extra = ""
        if status == "Caducada" and s.license_stale_days >= 0:
            extra = "  ({0}, {1} d)".format(s.license_mtime, s.license_stale_days)
        self.rows["Licencia DRM"].configure(text=tr(status) + extra, style=style)

        self.rows["EA app"].configure(
            text=tr("En ejecución") if s.ea_running else tr("Cerrada"),
            style="Info.TLabel" if s.ea_running else "CardMuted.TLabel")

        self.rows["Permisos"].configure(
            text=tr("Administrador") if s.is_admin else tr("Usuario estándar"),
            style="Ok.TLabel" if s.is_admin else "Warn.TLabel")

    def _set_busy(self, busy: bool) -> None:
        self._busy = busy
        state = "disabled" if busy else "normal"
        for btn in (self.btn_scan, self.btn_repair, self.btn_folder):
            try:
                btn.configure(state=state)
            except tk.TclError:
                pass

    # ------------------------------------------------------------------ actions
    def refresh(self) -> None:
        if self._busy:
            return
        self._set_busy(True)
        self._append(tr("Estado del juego"), "head")
        threading.Thread(target=self._scan_worker, daemon=True).start()

    def _scan_worker(self) -> None:
        try:
            state = license_fix.scan(log=lambda m: self.log(m))
        except Exception as exc:                    # pragma: no cover - defensive
            self.log("Error: {0}".format(exc), "err")
            state = None
        self._queue.put(("scan_done", state))

    def _scan_done(self, state) -> None:
        self._state = state
        self._set_busy(False)
        self._paint_status()

    def repair(self) -> None:
        if self._busy:
            return
        if not winapi.is_admin():
            if messagebox.askyesno(APP_TITLE,
                                   tr("Esta herramienta necesita permisos de administrador.\n\n"
                                      "¿Reiniciar como administrador?")):
                winapi.relaunch_as_admin()
                self.destroy()
            return
        if not messagebox.askyesno(tr("Confirmar reparación"),
                                   tr("Se eliminará la licencia DRM caducada del juego.\n\n"
                                      "Antes se hará una copia de seguridad de toda la carpeta de licencias.\n\n"
                                      "Después abre la EA app y lanza el juego para que se genere una nueva licencia.\n\n"
                                      "¿Continuar?")):
            self._append(tr("Cancelar"), "warn")
            return

        self._set_busy(True)
        self._append(tr("Reparar licencia"), "head")
        threading.Thread(target=self._repair_worker, daemon=True).start()

    def _repair_worker(self) -> None:
        result = None
        try:
            state = license_fix.scan(log=lambda m: self.log(m))
            result = license_fix.repair(state, log=lambda m: self.log(m), close_ea=True)
        except Exception as exc:                    # pragma: no cover - defensive
            self.log("Error: {0}".format(exc), "err")
        self._queue.put(("repair_done", result))

    def _repair_done(self, result) -> None:
        self._set_busy(False)
        self.refresh()
        if result is not None and result.ok:
            self._append(tr("Reparación completada."), "ok")
            messagebox.showinfo(
                tr("Reparación terminada"),
                tr("La licencia se ha eliminado.\n\n"
                   "Abre la EA app y lanza el juego. La primera vez tardará unos segundos más "
                   "mientras se descarga la licencia nueva.\n\nCopia de seguridad:\n{p}",
                   p=result.backup_dir))
            if messagebox.askyesno(APP_TITLE, tr("Abrir la EA app")):
                if not winapi.start_ea_app():
                    messagebox.showwarning(APP_TITLE, tr("No se encontró la EA app instalada."))
        else:
            messagebox.showerror(tr("No se pudo completar"),
                                 "\n".join(result.messages) if result and result.messages
                                 else tr("No se pudo completar"))

    def open_folder(self) -> None:
        path = winapi.license_dir()
        if os.path.isdir(path) and winapi.open_folder(path):
            self._append(tr("Carpeta de licencias abierta."), "info")
        else:
            messagebox.showwarning(APP_TITLE, tr("No existe la carpeta de licencias de EA."))

    def elevate(self) -> None:
        if winapi.is_admin():
            return
        if not winapi.relaunch_as_admin():
            messagebox.showwarning(APP_TITLE, tr("Esta herramienta necesita permisos de administrador.\n\n"
                                                 "¿Reiniciar como administrador?"))
            return
        self.destroy()

    # ------------------------------------------------------------------ dialogs
    def _dialog(self, title: str, width=520, height=300) -> tk.Toplevel:
        win = tk.Toplevel(self)
        win.title(title)
        win.configure(bg=BG)
        win.geometry("{0}x{1}".format(width, height))
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()
        win.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - width) // 2
        y = self.winfo_rooty() + (self.winfo_height() - height) // 3
        win.geometry("+{0}+{1}".format(max(0, x), max(0, y)))
        return win

    def show_donation(self) -> None:
        win = self._dialog(tr("Donaciones"), 520, 280)
        frame = ttk.Frame(win, padding=18)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="\u2665  " + tr("Donaciones"), style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame,
                  text=tr("Esta herramienta es gratuita y no tiene funciones de pago.\n\n"
                          "Si te ha resultado útil, puedes invitar a un café al autor."),
                  background=BG, foreground=FG, font=font(10),
                  wraplength=460, justify="left").pack(anchor="w", pady=(10, 6))
        ttk.Label(frame, text=tr("Las donaciones son opcionales y nunca desbloquean funciones."),
                  style="Muted.TLabel", wraplength=460, justify="left").pack(anchor="w")

        bar = ttk.Frame(frame)
        bar.pack(side="bottom", fill="x", pady=(14, 0))
        ttk.Button(bar, text=tr("Ahora no"), style="Ghost.TButton",
                   command=win.destroy).pack(side="right")
        ttk.Button(bar, text=tr("Abrir PayPal"), style="Accent.TButton",
                   command=lambda: (webbrowser.open(donation.DONATION_URL), win.destroy())
                   ).pack(side="right", padx=8)

    def show_about(self) -> None:
        win = self._dialog(tr("Acerca de"), 560, 340)
        frame = ttk.Frame(win, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text=APP_TITLE, style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="v{0}".format(__version__), style="Subtitle.TLabel").pack(anchor="w")
        ttk.Label(frame,
                  text=tr("Restaurador de licencia para Need for Speed: The Run (PC).\n\n"
                          "Reemite la licencia DRM local para que el juego pueda arrancar cuando la "
                          "licencia guardada ya no coincide con el hardware actual.\n\n"
                          "No incluye ni distribuye el juego: necesitas tu propia copia."),
                  background=BG, foreground=MUTED, font=font(10),
                  wraplength=500, justify="left").pack(anchor="w", pady=(12, 8))
        ttk.Label(frame, text=tr("Sin telemetría, sin cuentas, sin conexión."),
                  style="Faint.TLabel").pack(anchor="w")
        ttk.Button(frame, text="OK", style="Ghost.TButton",
                   command=win.destroy).pack(side="bottom", anchor="e", pady=(12, 0))


def main() -> None:
    app = App()
    app.mainloop()
