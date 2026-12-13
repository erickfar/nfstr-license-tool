"""Visual theme for the tool (NFS The Run inspired palette).

The Run's art direction is asphalt black, cold steel and the signature
orange of the box art.  Everything here is plain tkinter/ttk, no external
theme engines.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

# ----------------------------------------------------------------- palette
BG = "#0b0d10"          # asphalt
SURFACE = "#14181d"
SURFACE_2 = "#1b2027"
SURFACE_3 = "#232a33"
BORDER = "#2c343d"

FG = "#eef2f6"
MUTED = "#8d99a6"
FAINT = "#5d6874"

ACCENT = "#ff6a13"      # The Run orange
ACCENT_DARK = "#b8480d"
ACCENT_SOFT = "#2a1a10"

SUCCESS = "#3fb950"
WARN = "#e3b341"
DANGER = "#e5484d"
INFO = "#4aa8ff"
SELECT = "#33200f"

FONT = "Segoe UI"
MONO = "Consolas"

TITLE = "Need for Speed: The Run"
SUBTITLE_KEY = "Restaurador de licencia"


def font(size=10, weight="normal"):
    return (FONT, size, weight)


def mono(size=9):
    return (MONO, size)


def apply_theme(root: tk.Tk) -> None:
    root.configure(bg=BG)
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(".", font=font(10), background=BG, foreground=FG)
    style.configure("TFrame", background=BG)
    style.configure("Surface.TFrame", background=SURFACE)
    style.configure("Card.TFrame", background=SURFACE_2)
    style.configure("Header.TFrame", background=SURFACE)

    style.configure("TLabel", background=BG, foreground=FG, font=font(10))
    style.configure("Surface.TLabel", background=SURFACE, foreground=FG)
    style.configure("Card.TLabel", background=SURFACE_2, foreground=FG)
    style.configure("CardMuted.TLabel", background=SURFACE_2, foreground=MUTED, font=font(9))
    style.configure("CardValue.TLabel", background=SURFACE_2, foreground=FG, font=font(11, "bold"))
    style.configure("Title.TLabel", background=SURFACE, foreground=FG, font=font(18, "bold"))
    style.configure("Subtitle.TLabel", background=SURFACE, foreground=MUTED, font=font(10))
    style.configure("Section.TLabel", background=BG, foreground=ACCENT, font=font(9, "bold"))
    style.configure("Muted.TLabel", background=BG, foreground=MUTED, font=font(9))
    style.configure("Hint.TLabel", background=SURFACE_2, foreground=MUTED, font=font(9),
                    padding=(10, 7))
    style.configure("Faint.TLabel", background=BG, foreground=FAINT, font=font(8))
    style.configure("Ok.TLabel", background=SURFACE_2, foreground=SUCCESS, font=font(11, "bold"))
    style.configure("Warn.TLabel", background=SURFACE_2, foreground=WARN, font=font(11, "bold"))
    style.configure("Bad.TLabel", background=SURFACE_2, foreground=DANGER, font=font(11, "bold"))
    style.configure("Info.TLabel", background=SURFACE_2, foreground=INFO, font=font(11, "bold"))

    style.configure("TButton", font=font(10), padding=(14, 8),
                    background=SURFACE_3, foreground=FG, borderwidth=0)
    style.map("TButton",
              background=[("active", BORDER), ("disabled", SURFACE_2)],
              foreground=[("disabled", FAINT)])

    style.configure("Accent.TButton", font=font(10, "bold"), padding=(16, 9),
                    background=ACCENT, foreground="#140a04", borderwidth=0)
    style.map("Accent.TButton",
              background=[("active", "#ff8036"), ("disabled", ACCENT_DARK)],
              foreground=[("disabled", "#5a2c10")])

    style.configure("Ghost.TButton", font=font(9), padding=(10, 6),
                    background=SURFACE_2, foreground=MUTED, borderwidth=0)
    style.map("Ghost.TButton", background=[("active", SURFACE_3)], foreground=[("active", FG)])

    style.configure("Donate.TButton", font=font(9), padding=(10, 6),
                    background=SURFACE_2, foreground=ACCENT, borderwidth=0)
    style.map("Donate.TButton", background=[("active", ACCENT_SOFT)])

    style.configure("TCombobox", fieldbackground=SURFACE_2, background=SURFACE_2,
                    foreground=FG, arrowcolor=MUTED, borderwidth=0,
                    selectbackground=SURFACE_3, selectforeground=FG)
    style.map("TCombobox",
              fieldbackground=[("readonly", SURFACE_2), ("disabled", SURFACE_2)],
              background=[("readonly", SURFACE_2), ("active", SURFACE_3)],
              foreground=[("readonly", FG)])
    # the dropdown list is a plain Tk listbox, styled through the option database
    root.option_add("*TCombobox*Listbox.background", SURFACE_2)
    root.option_add("*TCombobox*Listbox.foreground", FG)
    root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
    root.option_add("*TCombobox*Listbox.selectForeground", "#140a04")

    style.configure("TEntry", fieldbackground=SURFACE_2, foreground=FG, borderwidth=0)

    style.configure("TNotebook", background=BG, borderwidth=0)
    style.configure("TNotebook.Tab", background=SURFACE_2, foreground=MUTED,
                    padding=(14, 7), borderwidth=0)
    style.map("TNotebook.Tab",
              background=[("selected", SURFACE_3)],
              foreground=[("selected", FG)])

    style.configure("Vertical.TScrollbar", background=SURFACE_3, troughcolor=BG,
                    borderwidth=0, arrowcolor=MUTED)
    style.configure("Dark.Vertical.TScrollbar", background=SURFACE_3, troughcolor=SURFACE_2,
                    bordercolor=SURFACE_2, darkcolor=SURFACE_3, lightcolor=SURFACE_3,
                    arrowcolor=MUTED, borderwidth=0, arrowsize=12)
    style.map("Dark.Vertical.TScrollbar",
              background=[("active", BORDER), ("pressed", ACCENT_DARK)],
              arrowcolor=[("active", FG)])
    style.configure("TScrollbar", background=SURFACE_3, troughcolor=BG,
                    borderwidth=0, arrowcolor=MUTED)
    style.map("TScrollbar", background=[("active", BORDER)])


def make_logo(size: int = 34) -> tk.PhotoImage:
    """Small programmatic logo: an orange speed slash on dark asphalt."""
    img = tk.PhotoImage(width=size, height=size)
    img.put(BG, to=(0, 0, size, size))
    # diagonal band
    for y in range(size):
        for x in range(size):
            d = x + y
            if size * 0.55 <= d <= size * 1.25:
                t = d / (size * 1.25)
                colour = ACCENT if t < 0.72 else ACCENT_DARK
                img.put(colour, (x, y))
    return img
