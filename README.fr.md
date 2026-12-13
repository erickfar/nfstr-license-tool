# NFSTR License Tool

[Español](README.md) · [English](README.en.md) · [Deutsch](README.de.md) · **Français** · [Polski](README.pl.md) · [Русский](README.ru.md)

**Réparation de licence pour Need for Speed: The Run (PC).**

Quand le jeu se ferme tout seul quelques secondes après le lancement — ou reste sur un écran noir
après le chargement — la cause habituelle est que la **licence DRM locale ne correspond plus à ton
matériel**. Cet outil supprime cette licence périmée (avec une sauvegarde vérifiée) pour que l'EA app
en délivre une nouvelle au prochain démarrage.

> Ce projet **n'inclut ni ne distribue le jeu**. Tu as besoin de ta propre copie.
> Il ne contient aucun patch d'exécutable ni matériel sous droits d'auteur.


La fenêtre en un coup d'œil :

![Interfaz](assets/screenshot.png)

---

## Le problème

*Need for Speed: The Run* utilise la protection **Access3** d'EA. La licence se trouve dans :

```
C:\ProgramData\Electronic Arts\EA Services\License\71156.dlf
```

Ce fichier est signé et lié à une *empreinte matérielle*. Si tu changes la carte mère, la GPU, le
disque système, ou si tu réinstalles/mets à niveau Windows, l'empreinte ne correspond plus. Le jeu
l'enregistre (`Mismatched machine hash in license`) et se ferme sans afficher d'erreur.

La solution : laisser l'EA app la redélivrer. Retirer la licence périmée suffit.

## Ce qu'il fait

1. Localise l'installation du jeu (registre EA app/Origin ou chemin par défaut).
2. Vérifie l'état de la licence et si l'EA app est lancée.
3. Sauvegarde **tout le dossier de licences** et vérifie la copie en SHA-256.
4. Supprime uniquement `71156.dlf`.
5. Vide le cache temporaire du DRM.
6. Affiche un journal détaillé de chaque étape.

## Ce qu'il ne fait PAS

- Ne modifie pas l'exécutable du jeu.
- Ne touche ni aux sauvegardes ni aux temps au tour.
- Ne télécharge rien, n'envoie rien, ne demande aucun compte.
- Ne réinstalle pas les fichiers du jeu.

---

## Prérequis

| | |
|---|---|
| Système | Windows 10 / 11 (64 bits) |
| Jeu | Copie installée, session ouverte dans l'EA app |
| Droits | **Administrateur** (écrit dans `ProgramData`) |

## Utilisation

```bat
python run_tool.py            :: ouvrir la fenêtre
python run_tool.py --check    :: état sans fenêtre
```

Ou lance `NFSTR-License-Tool.exe` depuis les *Releases* et accepte l'invite administrateur.

1. Ouvre l'outil **en administrateur**.
2. Clique sur **Vérifier l'état**.
3. Clique sur **Réparer la licence** et confirme.
4. Ouvre l'EA app et lance le jeu. Le premier démarrage prend quelques secondes de plus.

## Langues

Español · English · Deutsch · Français · Polski · Русский

La langue est détectée depuis le système et peut être changée dans la fenêtre ; le choix est mémorisé.

## Compiler l'exécutable

```bat
pip install pyinstaller pillow
python build_exe.py
```

Produit `release/NFSTR-License-Tool/` (dossier avec l'exécutable et ses dépendances)
et, avec `--zip`, `release/NFSTR-License-Tool_portable.zip` pour la Release.

## Dons

L'outil est **gratuit et sans fonction payante**. Le bouton *Faire un don* ouvre seulement le lien
PayPal si tu le souhaites ; pas de fenêtres intrusives, pas de rappels, pas de blocages.

## Mentions légales

Projet non officiel, sans lien avec Electronic Arts. *Need for Speed*, *The Run* et *Autolog* sont des
marques d'Electronic Arts Inc. Fourni tel quel, sans garantie. À utiliser avec ta propre copie.

## Licence

MIT — voir [LICENSE](LICENSE).
