#!/usr/bin/env python3
"""Build the Windows executable with PyInstaller.

Usage:
    python build_exe.py               # one-folder build (recommended)
    python build_exe.py --onefile     # single executable (slower to start)
    python build_exe.py --zip         # also create the portable ZIP

One-folder output goes to ``dist/NFSTR-License-Tool/``; the launcher inside it
is ``NFSTR-License-Tool.exe``.  The portable ZIP contains that whole folder.

Requires PyInstaller in the interpreter running this script:
    python -m pip install pyinstaller
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "NFSTR-License-Tool"
ICON = os.path.join(HERE, "assets", "icon.ico")
ENTRY = os.path.join(HERE, "run_tool.py")
DIST = os.path.join(HERE, "release")
BUILD = os.path.join(HERE, "build")


def _clean(path: str) -> None:
    """Remove a build artifact, tolerating locks (the app may be running)."""
    try:
        if os.path.isdir(path):
            shutil.rmtree(path)
        elif os.path.isfile(path):
            os.remove(path)
    except OSError as exc:
        print("warning: could not remove {0} ({1}); building anyway".format(path, exc))


def _zip_folder(folder: str, zip_path: str) -> None:
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _dirs, files in os.walk(folder):
            for name in files:
                full = os.path.join(root, name)
                rel = os.path.relpath(full, folder)
                zf.write(full, os.path.join(os.path.basename(folder), rel))


LEEME = """NFSTR License Tool - Need for Speed: The Run
============================================

IMPORTANTE: extrae TODO el contenido de este ZIP antes de ejecutar nada.

  Correcto:  clic derecho > Extraer todo...  y luego abre Iniciar.cmd
  Incorrecto: abrir el ZIP y hacer doble clic en el .exe de dentro
              (Windows no puede cargar las DLL que lo acompanan y
               muestra un error de "python39.dll")

Contenido:
  NFSTR-License-Tool.exe   programa principal
  python39.dll, tcl*.dll   dependencias que deben estar SIEMPRE junto al .exe
  Iniciar.cmd              lanzador recomendado

Uso:
  1. Ejecuta Iniciar.cmd (o el .exe) y acepta el aviso de administrador.
  2. Pulsa "Comprobar estado".
  3. Pulsa "Reparar licencia" y confirma.
  4. Abre la EA app y lanza el juego.

Notas:
  - El ejecutable no esta firmado; SmartScreen puede avisar de "editor
    desconocido". Elige "Mas informacion > Ejecutar de todas formas".
  - Cierra la ventana de la EA app si la tienes abierta: la herramienta
    la cerrara para poder escribir en la carpeta de licencias.

Mas informacion: README del repositorio.
"""

LANZADOR = """@echo off
setlocal
cd /d "%~dp0"
start "" "NFSTR-License-Tool.exe"
endlocal
"""


def _write_extras(folder: str) -> None:
    """Drop the read-me and launcher next to the executable."""
    try:
        with open(os.path.join(folder, "LEEME.txt"), "w", encoding="utf-8", newline="\r\n") as fh:
            fh.write(LEEME)
        with open(os.path.join(folder, "Iniciar.cmd"), "w", encoding="utf-8", newline="\r\n") as fh:
            fh.write(LANZADOR)
    except OSError as exc:
        print("warning: could not write extra files:", exc)


def main() -> int:
    global DIST, NAME

    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("PyInstaller is not installed.")
        print("Install it first:  python -m pip install pyinstaller")
        return 1

    if not os.path.isfile(ENTRY):
        print("Missing entry point:", ENTRY)
        return 1

    onefile = "--onefile" in sys.argv
    want_zip = "--zip" in sys.argv

    # allow an alternative output root: --out <folder>
    if "--out" in sys.argv:
        idx = sys.argv.index("--out")
        if idx + 1 < len(sys.argv):
            DIST = os.path.abspath(sys.argv[idx + 1])

    if not onefile:
        target = os.path.join(DIST, NAME)
        if os.path.isdir(target):
            # if the previous output cannot be removed (locked by a running copy or
            # by a restrictive ACL), fall back to a fresh timestamped folder so the
            # build never fails on cleanup.
            _clean(target)
            if os.path.isdir(target):
                stamp = time.strftime("%Y%m%d-%H%M%S")
                print("warning: {0} is locked, building as {1}-{2}".format(target, NAME, stamp))
                NAME = "{0}-{1}".format(NAME, stamp)

    os.makedirs(DIST, exist_ok=True)
    _clean(BUILD)
    _clean(os.path.join(DIST, NAME + ".exe"))
    _clean(os.path.join(DIST, NAME + "_portable.zip"))

    args = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean",
        "--onefile" if onefile else "--onedir",
        "--windowed",
        "--name", NAME,
        "--distpath", DIST,
        "--workpath", BUILD,
        "--specpath", HERE,
    ]
    if os.path.isfile(ICON):
        args += ["--icon", ICON]
    args.append(ENTRY)

    print("Running:", " ".join(args))
    result = subprocess.run(args, cwd=HERE)
    if result.returncode != 0:
        print("Build failed with exit code", result.returncode)
        return result.returncode

    if onefile:
        out = os.path.join(DIST, NAME + ".exe")
        print("\nBuilt:", out if os.path.isfile(out) else "(check dist/)")
    else:
        folder = os.path.join(DIST, NAME)
        out = os.path.join(folder, NAME + ".exe")
        print("\nBuilt folder:", folder)
        print("Launcher    :", out)
        if os.path.isdir(folder):
            _write_extras(folder)
        if want_zip and os.path.isdir(folder):
            zip_path = os.path.join(DIST, NAME + "_portable.zip")
            _zip_folder(folder, zip_path)
            size = os.path.getsize(zip_path) / (1024 * 1024)
            print("Portable ZIP: {0} ({1:.1f} MB)".format(zip_path, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
