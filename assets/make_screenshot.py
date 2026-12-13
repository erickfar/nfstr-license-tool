#!/usr/bin/env python3
"""Generate assets/screenshot.png from the real window (dev helper).

Run from the project root:  python assets/make_screenshot.py
"""
from __future__ import annotations

import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from PIL import ImageGrab                      # noqa: E402

from nfstr_license.app import App              # noqa: E402


def main() -> None:
    app = App()
    app.geometry("+60+60")
    app.update_idletasks()
    app.update()

    # bring it to the front so the grab cannot catch another window
    try:
        app.attributes("-topmost", True)
    except Exception:
        pass
    app.deiconify()
    app.lift()
    app.focus_force()
    app.update()

    # wait for the background scan to populate the status card
    deadline = time.time() + 10
    while app._state is None and time.time() < deadline:
        app.update()
        time.sleep(0.05)

    # let the log drain into the widget
    for _ in range(40):
        app.update()
        time.sleep(0.03)

    app.lift()
    app.update_idletasks()
    app.update()
    time.sleep(0.8)

    x, y = app.winfo_rootx(), app.winfo_rooty()
    w, h = app.winfo_width(), app.winfo_height()
    img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
    out = os.path.join(HERE, "screenshot.png")
    img.save(out)
    print("written:", out, img.size)
    app.destroy()


if __name__ == "__main__":
    main()
