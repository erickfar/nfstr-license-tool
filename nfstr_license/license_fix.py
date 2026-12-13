"""Core logic: inspect and repair the game's DRM license.

Background
----------
Need for Speed: The Run (PC, 2011) uses EA's *Access3* DRM.  The license is a
small signed file stored in ``ProgramData`` and is bound to a machine
fingerprint.  When the hardware or Windows installation changes, the stored
license no longer matches and the game exits silently a few seconds after
launch (``Mismatched machine hash in license`` / ``License Failure 10``).

Deleting that stale file makes the EA app fetch a fresh license bound to the
current machine the next time the game starts.  This module performs exactly
that, with a verified backup first.
"""
from __future__ import annotations

import datetime
import hashlib
import os
import shutil
from dataclasses import dataclass, field
from typing import Callable, List, Optional

from . import winapi

LogFn = Optional[Callable[[str], None]]


@dataclass
class GameState:
    game_dir: str = ""
    game_exe_ok: bool = False
    license_dir: str = ""
    license_exists: bool = False
    license_size: int = 0
    license_mtime: str = ""
    license_stale_days: int = -1
    ea_running: bool = False
    is_admin: bool = False
    notes: List[str] = field(default_factory=list)

    @property
    def status_key(self) -> str:
        """Spanish status label key used for i18n."""
        if not self.game_dir or not self.game_exe_ok:
            return "Instalación no encontrada"
        if self.license_exists:
            if self.license_stale_days >= 180:
                return "Caducada"
            return "Correcta"
        return "No encontrada"


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def scan(log: LogFn = None) -> GameState:
    """Read the current state of the game and its license."""
    def emit(msg: str) -> None:
        if log:
            log(msg)

    state = GameState()
    state.is_admin = winapi.is_admin()

    state.game_dir = winapi.find_game_dir()
    if state.game_dir:
        state.game_exe_ok = os.path.isfile(winapi.game_exe_path(state.game_dir))
        emit("Juego encontrado: {p}".format(p=state.game_dir))
    else:
        emit("No se encontró la instalación del juego.")

    state.license_dir = winapi.license_dir()
    path = winapi.license_path()
    if os.path.isfile(path):
        state.license_exists = True
        info = os.stat(path)
        state.license_size = info.st_size
        state.license_mtime = datetime.datetime.fromtimestamp(info.st_mtime).strftime("%Y-%m-%d %H:%M")
        age = datetime.datetime.now() - datetime.datetime.fromtimestamp(info.st_mtime)
        state.license_stale_days = max(0, int(age.days))
        emit("Licencia encontrada: {n} ({s} bytes, {d})".format(
            n=winapi.LICENSE_FILENAME, s=state.license_size, d=state.license_mtime))
    else:
        emit("No hay licencia instalada en esta máquina.")

    state.ea_running = winapi.ea_app_running()
    emit("EA app en ejecución." if state.ea_running else "EA app cerrada.")

    return state


@dataclass
class RepairResult:
    ok: bool = False
    removed: bool = False
    backup_dir: str = ""
    verified: bool = False
    cache_cleared: int = 0
    messages: List[str] = field(default_factory=list)

    def add(self, msg: str, log: LogFn = None) -> None:
        self.messages.append(msg)
        if log:
            log(msg)


def repair(state: GameState, log: LogFn = None, close_ea: bool = False) -> RepairResult:
    """Back up the license folder and remove the stale license file."""
    res = RepairResult()

    if state.game_dir and not state.game_exe_ok:
        res.add("La carpeta del juego no contiene el ejecutable.", log)
        return res

    lic_dir = winapi.license_dir()
    if not os.path.isdir(lic_dir):
        res.add("No existe la carpeta de licencias de EA.", log)
        return res

    if close_ea and winapi.ea_app_running():
        res.add("Cerrando la EA app…", log)
        killed = winapi.close_ea_app()
        if killed:
            res.add("Procesos cerrados: {0}".format(", ".join(killed)), log)
        else:
            res.add("No se pudo cerrar la EA app; ciérrala manualmente si falla.", log)

    # ---------------------------------------------------------- backup
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = os.path.join(winapi.license_backup_root(), "License_backup_" + stamp)
    res.add("Creando copia de seguridad…", log)
    try:
        os.makedirs(backup, exist_ok=True)
        copied = 0
        for name in os.listdir(lic_dir):
            src = os.path.join(lic_dir, name)
            if os.path.isfile(src):
                shutil.copy2(src, os.path.join(backup, name))
                copied += 1
        res.backup_dir = backup
        res.add("Copiado {0} archivo(s) a {1}".format(copied, backup), log)
    except OSError as exc:
        res.add("Error al crear la copia de seguridad: {0}".format(exc), log)
        return res

    # ---------------------------------------------------------- verify
    target = winapi.license_path()
    if os.path.isfile(target):
        try:
            original = _sha256(target)
            copy = os.path.join(backup, winapi.LICENSE_FILENAME)
            res.verified = os.path.isfile(copy) and _sha256(copy) == original
            res.add("Copia verificada (SHA-256)." if res.verified
                    else "Aviso: la copia no coincide con el original.", log)
            if not res.verified:
                res.add("Se aborta para no perder la licencia original.", log)
                return res
        except OSError as exc:
            res.add("No se pudo verificar la copia: {0}".format(exc), log)
            return res

        # ------------------------------------------------------ remove
        try:
            os.remove(target)
            res.removed = True
            res.add("Licencia caducada eliminada: {0}".format(winapi.LICENSE_FILENAME), log)
        except OSError as exc:
            res.add("No se pudo eliminar la licencia: {0}".format(exc), log)
            return res
    else:
        res.add("La licencia ya no estaba presente.", log)

    # ---------------------------------------------------------- cache
    cache = winapi.drm_cache_dir()
    if os.path.isdir(cache):
        cleared = 0
        try:
            for name in os.listdir(cache):
                path = os.path.join(cache, name)
                if os.path.isdir(path):
                    shutil.rmtree(path, ignore_errors=True)
                    cleared += 1
        except OSError:
            pass
        res.cache_cleared = cleared
        res.add("Caché temporal del DRM limpiada ({0}).".format(cleared), log)

    res.ok = True
    res.add("Reparación completada.", log)
    return res
