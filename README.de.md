# NFSTR License Tool

[Español](README.md) · [English](README.en.md) · **Deutsch** · [Français](README.fr.md) · [Polski](README.pl.md) · [Русский](README.ru.md)

**Lizenz-Reparatur für Need for Speed: The Run (PC).**

Wenn das Spiel wenige Sekunden nach dem Start von selbst schließt — oder nach dem Ladebildschirm
schwarz bleibt — ist meist die **lokale DRM-Lizenz nicht mehr mit deiner Hardware kompatibel**.
Dieses Werkzeug entfernt die veraltete Lizenz (mit geprüfter Sicherung), damit die EA app beim
nächsten Start eine neue ausstellt.

> Dieses Projekt **enthält und verbreitet das Spiel nicht**. Du brauchst eine eigene Kopie.
> Es enthält keine EXE-Patches und kein urheberrechtlich geschütztes Material.


So sieht das Fenster aus:

![Interfaz](assets/screenshot.png)

---

## Das Problem

*Need for Speed: The Run* nutzt EAs **Access3**-Kopierschutz. Die Lizenz liegt in:

```
C:\ProgramData\Electronic Arts\EA Services\License\71156.dlf
```

Die Datei ist signiert und an einen *Hardware-Fingerabdruck* gebunden. Ändert sich Mainboard, GPU,
Systemdatenträger oder die Windows-Installation, passt der Fingerabdruck nicht mehr. Das Spiel
protokolliert `Mismatched machine hash in license` und beendet sich ohne Fehlermeldung.

Die Lösung: die EA app stellt die Lizenz neu aus — dafür genügt es, die alte zu entfernen.

## Was es macht

1. Findet die Spielinstallation (EA-app/Origin-Registrierung oder Standardpfad).
2. Prüft Lizenzstatus und ob die EA app läuft.
3. Sichert den **gesamten Lizenzordner** und prüft die Kopie per SHA-256.
4. Entfernt ausschließlich `71156.dlf`.
5. Leert den temporären DRM-Cache.
6. Zeigt ein Protokoll jedes Schritts.

## Was es NICHT macht

- Verändert die Spieldateien nicht.
- Löscht keine Spielstände oder Bestzeiten.
- Lädt nichts herunter, sendet nichts, braucht kein Konto.
- Repariert keine Spieldateien.

---

## Voraussetzungen

| | |
|---|---|
| System | Windows 10 / 11 (64 Bit) |
| Spiel | Installierte Kopie, in der EA app angemeldet |
| Rechte | **Administrator** (schreibt nach `ProgramData`) |

## Benutzung

```bat
python run_tool.py            :: Fenster öffnen
python run_tool.py --check    :: Status ohne Fenster ausgeben
```

Oder `NFSTR-License-Tool.exe` aus den *Releases* starten und die Administratorabfrage bestätigen.

1. Werkzeug **als Administrator** öffnen.
2. **Status prüfen** drücken.
3. **Lizenz reparieren** drücken und bestätigen.
4. EA app öffnen und das Spiel starten. Der erste Start dauert ein paar Sekunden länger.

## Sprachen

Español · English · Deutsch · Français · Polski · Русский

Die Sprache wird vom System erkannt und lässt sich im Fenster wechseln; die Auswahl wird gespeichert.

## EXE bauen

```bat
pip install pyinstaller pillow
python build_exe.py
```

Erzeugt `release/NFSTR-License-Tool/` (Ordner mit dem Programm und seinen Abhängigkeiten)
und mit `--zip` `release/NFSTR-License-Tool_portable.zip` für das Release.

## Spenden

Das Werkzeug ist **kostenlos und ohne Bezahlfunktionen**. Die Schaltfläche *Spenden* öffnet nur auf
Wunsch den PayPal-Link; keine Pop-ups, keine Erinnerungen, keine Sperren.

## Rechtliches

Inoffizielles Projekt, nicht mit Electronic Arts verbunden. *Need for Speed*, *The Run* und
*Autolog* sind Marken von Electronic Arts Inc. Ohne Gewähr. Nutzung mit eigener Spielkopie.

## Lizenz

MIT — siehe [LICENSE](LICENSE).
