# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/) and the
project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-13

### Added
- Initial release.
- Detects the game installation through the EA app/Origin registry, with a
  fallback to the default `Program Files` path.
- Reports license state (present/stale), EA app status and administrator rights.
- Repairs the license: verified SHA-256 backup of the whole license folder,
  removal of only the stale `71156.dlf`, and cleanup of the temporary DRM cache.
- Live, timestamped log of every operation performed.
- Interface available in 6 languages: Spanish, English, German, French, Polish
  and Russian, with the choice remembered between sessions.
- Optional, non-intrusive donation button (never blocks, never unlocks features).
- `--check` mode for a headless status report.
- `build_exe.py` to produce a single-file Windows executable with PyInstaller.

### Notes
- The tool does not modify the game executable and does not touch save files.
- Requires administrator rights because it writes under `ProgramData`.
