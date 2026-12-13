"""Windows integration: elevation, paths, EA app and registry lookups."""
from __future__ import annotations

import ctypes
import os
import re
import subprocess
import winreg

APP_NAME = "NFSTR License Tool"

LICENSE_FILENAME = "71156.dlf"
GAME_EXE = "Need For Speed The Run.exe"

_UNINSTALL_KEYS = (
    r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall",
    r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall",
)
_GAME_NAME_RE = re.compile(r"Need for Speed.*The Run", re.IGNORECASE)


# --------------------------------------------------------------------- admin
def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin() -> bool:
    """Relaunch the current process elevated.  Returns False on refusal."""
    try:
        if getattr(os.sys, "frozen", False):
            exe = os.sys.executable
        else:
            exe = os.sys.executable
        params = " ".join('"%s"' % a for a in os.sys.argv[1:])
        rc = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", exe, params, os.getcwd(), 1
        )
        return int(rc) > 32
    except Exception:
        return False


# --------------------------------------------------------------------- paths
def program_data() -> str:
    return os.environ.get("PROGRAMDATA", r"C:\ProgramData")


def license_dir() -> str:
    return os.path.join(program_data(), "Electronic Arts", "EA Services", "License")


def license_path() -> str:
    return os.path.join(license_dir(), LICENSE_FILENAME)


def license_backup_root() -> str:
    return os.path.join(program_data(), "Electronic Arts", "EA Services")


def drm_cache_dir() -> str:
    return os.path.join(program_data(), "EA Core", "cache")


def game_exe_path(game_dir: str) -> str:
    return os.path.join(game_dir, GAME_EXE)


def find_game_dir() -> str:
    """Locate the game folder through the uninstall registry, then defaults."""
    for hive in (winreg.HKEY_LOCAL_MACHINE,):
        for key in _UNINSTALL_KEYS:
            try:
                with winreg.OpenKey(hive, key) as root:
                    for i in range(winreg.QueryInfoKey(root)[0]):
                        try:
                            name = winreg.EnumKey(root, i)
                            with winreg.OpenKey(root, name) as sub:
                                display, _ = winreg.QueryValueEx(sub, "DisplayName")
                                if not _GAME_NAME_RE.search(str(display or "")):
                                    continue
                                try:
                                    loc, _ = winreg.QueryValueEx(sub, "InstallLocation")
                                except OSError:
                                    loc = ""
                                if loc and os.path.isdir(str(loc).strip('"')):
                                    return str(loc).strip('"').rstrip("\\")
                        except OSError:
                            continue
            except OSError:
                continue

    for base in (
        os.environ.get("PROGRAMFILES", r"C:\Program Files"),
        os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
    ):
        candidate = os.path.join(base, "EA Games", "Need for Speed The Run")
        if os.path.isdir(candidate):
            return candidate
    return ""


# --------------------------------------------------------------------- EA app
def ea_app_path() -> str:
    for base in (
        os.environ.get("PROGRAMFILES", r"C:\Program Files"),
        os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
    ):
        candidate = os.path.join(base, "Electronic Arts", "EA Desktop", "EA Desktop", "EADesktop.exe")
        if os.path.isfile(candidate):
            return candidate
    return ""


def ea_app_running() -> bool:
    try:
        out = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq EADesktop.exe", "/NH"],
            capture_output=True, text=True, timeout=15,
            creationflags=0x08000000,
        ).stdout.lower()
        return "eadesktop.exe" in out
    except Exception:
        return False


def close_ea_app() -> list:
    """Best effort: close EA app processes.  Returns the names that were killed."""
    killed = []
    for name in ("EADesktop.exe", "EACoreServer.exe", "EABackgroundService.exe"):
        try:
            r = subprocess.run(
                ["taskkill", "/IM", name, "/F", "/T"],
                capture_output=True, text=True, timeout=20,
                creationflags=0x08000000,
            )
            if "SUCCESS" in (r.stdout or "").upper():
                killed.append(name)
        except Exception:
            continue
    return killed


def start_ea_app() -> bool:
    path = ea_app_path()
    if not path:
        return False
    try:
        os.startfile(path)
        return True
    except OSError:
        return False


def open_folder(path: str) -> bool:
    try:
        os.startfile(path)
        return True
    except OSError:
        return False
