# NFSTR License Tool

[Español](README.md) · **English** · [Deutsch](README.de.md) · [Français](README.fr.md) · [Polski](README.pl.md) · [Русский](README.ru.md)

**License restorer for Need for Speed: The Run (PC).**

When the game closes by itself a few seconds after starting —or hangs on a black screen after the
loading splash— the usual cause is that the **local DRM license no longer matches your hardware**.
This tool removes that stale license (with a verified backup) so the EA app issues a fresh one the
next time you launch the game.

> This project **does not include or distribute the game**. You need your own copy.
> It contains no executable patches and no copyrighted material.


The window at a glance:

![Interfaz](assets/screenshot.png)

---

## The problem

*Need for Speed: The Run* uses EA's **Access3** copy protection. The license lives in:

```
C:\ProgramData\Electronic Arts\EA Services\License\71156.dlf
```

That file is signed and bound to a *machine fingerprint*. Change the motherboard, the GPU, the
system drive, or reinstall/upgrade Windows, and the fingerprint stops matching. The game notices,
logs `Mismatched machine hash in license`, and exits without showing the user any error.

The fix is to let the EA app issue it again: removing the stale license is enough.

## What it does

1. Finds the game installation (EA app/Origin registry or default path).
2. Reports the license state and whether the EA app is running.
3. Backs up the **whole license folder** and verifies it with SHA-256.
4. Removes only `71156.dlf`.
5. Clears the temporary DRM cache.
6. Shows a step-by-step log of everything it touched.

## What it does NOT do

- Does not modify the game executable.
- Does not touch your saves or your lap times.
- Downloads nothing, sends nothing, needs no account.
- Does not reinstall or repair game files.

---

## Requirements

| | |
|---|---|
| System | Windows 10 / 11 (64-bit) |
| Game | Installed copy, signed in to the EA app |
| Rights | **Administrator** (writes to `ProgramData`) |

## Usage

### From source

```bat
python run_tool.py
```

Quick check without opening the window:

```bat
python run_tool.py --check
```

### With the executable

Download `NFSTR-License-Tool.exe` from *Releases*, run it and accept the administrator prompt.

### Steps

1. Open the tool **as administrator**.
2. Press **Check status** to see what it detects.
3. Press **Repair license** and confirm.
4. Open the EA app and launch the game. The first start takes a few extra seconds while the new
   license is fetched.

If the game fails again in the future for the same reason, just run it again.

## Languages

Español · English · Deutsch · Français · Polski · Русский

The language is detected from the system and can be switched in the window; the choice is saved.

## Building the executable

```bat
pip install pyinstaller pillow
python build_exe.py
```

Produces `release/NFSTR-License-Tool/` (folder with the executable and its dependencies)
and, with `--zip`, `release/NFSTR-License-Tool_portable.zip` for the Release.

## Layout

```
NFSTR-License-Tool/
├─ run_tool.py               # launcher and --check mode
├─ nfstr_license/
│  ├─ app.py                 # tkinter interface
│  ├─ theme.py               # NFS The Run palette
│  ├─ i18n.py                # translation layer
│  ├─ locales/               # en, de, fr, pl, ru
│  ├─ license_fix.py         # license logic
│  ├─ winapi.py              # registry, paths, EA app
│  └─ donation.py            # donation link
├─ assets/                   # icon + generator
├─ docs/                     # technical note
└─ build_exe.py
```

## Donations

The tool is **free and has no paid features**. The *Donate* button only opens the PayPal link if
you want to; there are no pop-ups, reminders or locks. Donations never unlock anything.

## Legal

Unofficial project, not affiliated with Electronic Arts. *Need for Speed*, *The Run* and *Autolog*
are trademarks of Electronic Arts Inc. Provided as is, without warranty. Use it with your own copy
of the game.

## License

MIT — see [LICENSE](LICENSE).
