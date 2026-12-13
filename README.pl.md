# NFSTR License Tool

[Español](README.md) · [English](README.en.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · **Polski** · [Русский](README.ru.md)

**Naprawa licencji dla Need for Speed: The Run (PC).**

Gdy gra zamyka się sama kilka sekund po starcie — albo zatrzymuje się na czarnym ekranie po
planszy ładowania — najczęstszą przyczyną jest to, że **lokalna licencja DRM nie pasuje już do
twojego sprzętu**. To narzędzie usuwa nieaktualną licencję (z zweryfikowaną kopią zapasową), aby
EA app wystawiła nową przy następnym uruchomieniu gry.

> Projekt **nie zawiera i nie rozpowszechnia gry**. Potrzebujesz własnej kopii.
> Nie zawiera patchy pliku EXE ani materiałów chronionych prawem autorskim.


Tak wygląda okno:

![Interfaz](assets/screenshot.png)

---

## Problem

*Need for Speed: The Run* korzysta z ochrony **Access3** firmy EA. Licencja znajduje się w:

```
C:\ProgramData\Electronic Arts\EA Services\License\71156.dlf
```

Plik jest podpisany i powiązany z *odciskiem sprzętu*. Zmiana płyty głównej, karty graficznej,
dysku systemowego albo reinstalacja/aktualizacja Windows powoduje, że odcisk przestaje się
zgadzać. Gra zapisuje `Mismatched machine hash in license` i zamyka się bez komunikatu.

Rozwiązanie: pozwolić EA app wystawić licencję ponownie. Usunięcie nieaktualnej wystarcza.

## Co robi

1. Znajduje instalację gry (rejestr EA app/Origin lub domyślna ścieżka).
2. Sprawdza stan licencji i czy EA app jest uruchomiona.
3. Tworzy **kopię całego folderu licencji** i weryfikuje ją przez SHA-256.
4. Usuwa wyłącznie `71156.dlf`.
5. Czyści tymczasowy cache DRM.
6. Pokazuje dziennik każdego kroku.

## Czego NIE robi

- Nie modyfikuje pliku wykonywalnego gry.
- Nie rusza zapisów gry ani czasów okrążeń.
- Niczego nie pobiera, niczego nie wysyła, nie wymaga konta.
- Nie reinstaluje plików gry.

---

## Wymagania

| | |
|---|---|
| System | Windows 10 / 11 (64-bit) |
| Gra | Zainstalowana kopia, zalogowana w EA app |
| Uprawnienia | **Administrator** (zapisuje w `ProgramData`) |

## Użycie

```bat
python run_tool.py            :: otwórz okno
python run_tool.py --check    :: stan bez okna
```

Albo uruchom `NFSTR-License-Tool.exe` z sekcji *Releases* i zaakceptuj monit administratora.

1. Otwórz narzędzie **jako administrator**.
2. Naciśnij **Sprawdź stan**.
3. Naciśnij **Napraw licencję** i potwierdź.
4. Otwórz EA app i uruchom grę. Pierwszy start potrwa kilka sekund dłużej.

## Języki

Español · English · Deutsch · Français · Polski · Русский

Język jest wykrywany z systemu i można go zmienić w oknie; wybór jest zapamiętywany.

## Budowanie EXE

```bat
pip install pyinstaller pillow
python build_exe.py
```

Tworzy `release/NFSTR-License-Tool/` (folder z programem i zależnościami)
oraz — z `--zip` — `release/NFSTR-License-Tool_portable.zip` dla Release.

## Wsparcie

Narzędzie jest **darmowe i bez płatnych funkcji**. Przycisk *Wesprzyj* otwiera link PayPal tylko
wtedy, gdy sam chcesz; bez wyskakujących okien, przypomnień i blokad.

## Zastrzeżenia prawne

Projekt nieoficjalny, niezwiązany z Electronic Arts. *Need for Speed*, *The Run* i *Autolog* to
znaki towarowe Electronic Arts Inc. Dostarczane bez gwarancji. Używaj z własną kopią gry.

## Licencja

MIT — patrz [LICENSE](LICENSE).
