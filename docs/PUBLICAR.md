# Publicar una versión (Release)

Guía para publicar el proyecto en GitHub con un *Release* que incluya el ejecutable,
igual que en el resto de herramientas del mismo autor.

---

## 1. Construir el paquete

Desde la raíz del proyecto, con un entorno que tenga PyInstaller:

```bat
python -m venv .venv
.venv\Scripts\python -m pip install pyinstaller pillow
.venv\Scripts\python build_exe.py --zip
```

Genera:

```
release\NFSTR-License-Tool\              <- carpeta con el ejecutable y sus dependencias
release\NFSTR-License-Tool_portable.zip  <- lo que se sube al Release
```

`release/`, `dist/`, `build/` y `.venv/` están en `.gitignore`: nunca se versionan.

## 2. Comprobar el ejecutable antes de publicar

```bat
release\NFSTR-License-Tool\NFSTR-License-Tool.exe
```

Debe abrir la ventana, detectar el juego y mostrar el estado. También hay un modo
de diagnóstico sin interfaz que escribe un informe y termina:

```bat
release\NFSTR-License-Tool\NFSTR-License-Tool.exe --selftest informe.txt
```

El informe debe acabar en `RESULT=OK`, con `frozen=True` y `languages=es,en,de,fr,pl,ru`.

## 3. Repositorio

```bat
git init -b main
git add -A
git commit -m "NFSTR License Tool 1.0.0"
```

Crea el repositorio vacío en GitHub (**sin** README ni licencia, para no chocar) y luego:

```bat
git remote add origin https://github.com/<usuario>/<repo>.git
git push -u origin main
```

## 4. Crear el Release

### Opción A — interfaz web (sin instalar nada)

1. En el repositorio: **Releases → Draft a new release**.
2. *Choose a tag* → escribe `v1.0.0` → **Create new tag**.
3. Título: `NFSTR License Tool v1.0.0`.
4. Descripción: copia la sección `[1.0.0]` de `CHANGELOG.md`.
5. Adjunta `release\NFSTR-License-Tool_portable.zip` en *Attach binaries*.
6. **Publish release**.

### Opción B — GitHub CLI

```bat
winget install --id GitHub.cli
gh auth login
gh release create v1.0.0 "release\NFSTR-License-Tool_portable.zip" ^
   --title "NFSTR License Tool v1.0.0" --notes-file CHANGELOG.md
```

## 5. Etiqueta y verificaciones finales

- El ZIP adjunto debe pesar ~8,4 MB y contener `NFSTR-License-Tool\NFSTR-License-Tool.exe`.
- Comprueba que el README se ve bien en GitHub (imagen de `assets/screenshot.png`).
- El botón **Sponsor** aparecerá si `.github/FUNDING.yml` está en la rama principal.
- Si más adelante publicas una corrección, sube la versión en `nfstr_license/__init__.py`
  (`__version__`), añade la entrada en `CHANGELOG.md` y repite este documento.

---

## Notas

- El ejecutable **no va firmado**: Windows SmartScreen mostrará "editor desconocido".
  Es esperable en proyectos comunitarios; indícalo en las notas del Release.
- No subas nunca partidas, archivos del juego ni `*.dll` del juego: el repositorio
  solo contiene código propio.
