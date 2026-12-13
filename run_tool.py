#!/usr/bin/env python3
"""Launch the NFSTR License Tool GUI, or run a headless status check.

Usage:
    python run_tool.py            # open the window
    python run_tool.py --check    # print the detected state and exit
    python run_tool.py --lang en  # force a UI language
"""
from __future__ import annotations

import os
import sys
import tempfile
import traceback


def _crash_log(text: str) -> None:
    try:
        path = os.path.join(tempfile.gettempdir(), "nfstr_license_tool_crash.log")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    except OSError:
        pass


def main() -> int:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

    args = [a for a in sys.argv[1:]]
    for i, arg in enumerate(list(args)):
        if arg == "--lang" and i + 1 < len(args):
            os.environ["NFSTR_TOOL_LANG"] = args[i + 1].lower()

    from nfstr_license import i18n, license_fix

    if "--selftest" in args:
        # Writes a small report and exits: used to verify a packaged build.
        target = os.path.join(tempfile.gettempdir(), "nfstr_license_tool_selftest.txt")
        for i, arg in enumerate(args):
            if arg == "--selftest" and i + 1 < len(args):
                target = args[i + 1]
        lines = []
        try:
            state = license_fix.scan()
            lines.append("frozen={0}".format(getattr(sys, "frozen", False)))
            lines.append("python={0}".format(sys.version.split()[0]))
            lines.append("executable={0}".format(sys.executable))
            lines.append("game_dir={0}".format(state.game_dir))
            lines.append("license_present={0}".format(state.license_exists))
            lines.append("status={0}".format(state.status_key))
            lines.append("languages={0}".format(",".join(i18n.LANGUAGES)))
            lines.append("translated_keys={0}".format(len(i18n.TABLES.get("en", {}))))
            import tkinter
            lines.append("tkinter={0}".format(tkinter.TkVersion))
            lines.append("RESULT=OK")
        except Exception as exc:                # pragma: no cover - diagnostic
            lines.append("RESULT=FAIL {0}: {1}".format(type(exc).__name__, exc))
        try:
            with open(target, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
        except OSError:
            pass
        print("\n".join(lines))
        return 0

    if "--check" in args:
        print("NFSTR License Tool - status check")
        print("-" * 46)
        state = license_fix.scan(log=lambda m: print("  " + m))
        print("-" * 46)
        print("  game dir  :", state.game_dir or "(not found)")
        print("  license   :", "present" if state.license_exists else "missing",
              "({0})".format(state.license_mtime) if state.license_exists else "")
        print("  status    :", state.status_key)
        print("  ea app    :", "running" if state.ea_running else "closed")
        print("  admin     :", state.is_admin)
        print("  language  :", i18n.LANG)
        return 0

    from nfstr_license.app import main as run_gui
    run_gui()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException:
        _crash_log(traceback.format_exc())
        raise
