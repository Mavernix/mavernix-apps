# Porting plan

The apps were written against another fork of Mavernix and drew Apple's pictures that were compiled in. To publish them here:

1. **Code only.** Import an app's sources without its pictures (`data/art/`, `art.qrc`, icons).
2. **Pictures from the theme.** Every picture an app wants becomes a named entry that the Theme Installer cuts from the user's installer (as it does for Bandstand) and the app loads from `theme_directory`. Where an app can draw something itself, it keeps drawing it when the picture is missing.
3. **Mavericks first.** Sea Lion (OS X 10.9) is the look the apps are made for. Mountain Lion and Snow Leopard designs need installers Mavernix doesn't import; Mojave has a theme of its own and can come later.
4. **A bundle per app**, built in the Fedora 44 container, with a `mavernix-app.toml`.
5. **Offered only with the theme.** The store shows an app only when the look it needs is installed (needs a small change in Mavernix).

| App | State |
|---|---|
| TextEdit | builds and runs here; bundle builds in Fedora 44; blocked on Qt private API (above) |
| others | not started |

## What the Theme Installer has to bring (for Mavernix, not this repository)

An app finds the theme's folder through `DESKTOP_SHELL_SETTINGS` (`theme_directory`). It reads:

- the theme's own window buttons, `images/{close,minimize,maximize}-{normal,hover,pressed,inactive,disabled}.png` (already there; Sea Lion Dark has its own set). A fullscreen button the theme lacks is drawn.
- `apps/APP/NAME.png` and `NAME@2x.png`: pictures cut from the installer for one app. TextEdit wants `apps/textedit/align-0..3` and `apps/textedit/list` (OS X 10.9's SArtFile entries 118, 119, 121, 120 and 142, which the Theme Installer already decodes). Without them it draws the glyphs itself.

## Blocking: Qt's private API

The bundle built in Fedora 44 (Qt 6.11) does not load on a newer Qt: `libQt6Core.so.6: version 'Qt_6.11_PRIVATE_API' not found`, checked on Qt 6.12.1. Two things use private headers, and a binary that uses them only runs on the exact Qt it was built with:

- `QZipReader`/`QZipWriter` in `apps/textedit/src/Formats.cpp` (Word, OpenDocument and the like). Replace with a small helper in Python 3 (`zipfile`), which Mavernix always has, or a bundled zip library.
- `qpa/qplatformnativeinterface.h` in `style/src/WaylandAppMenu.cpp` and `WaylandToplevels.cpp` (to reach the Wayland surface for the top-bar menu and for Hide Others). Replace with Qt's public native-interface classes where they exist.

Until both are gone, no bundle may be released.

## Open questions

- **Distribution.** The store installs one repository as one app (its name, its release's tag, `NAME-x86_64.tar.gz`). This repository holds many apps, so it needs either a release repository per app that CI publishes to, or the store learning to read a list of apps from one repository, as it does for extensions (`mavernix-extensions`).
- **Licence and authors.** Settled: TJDownchurch wrote the apps and agreed to GPL-3.0-or-later with attribution (README, each app's `developer`). Source files still lack SPDX headers.
- **Designs.** The apps still offer Mountain Lion, Snow Leopard and Mojave designs and a design picker (`Design.conf`, "All Apps…" in the Look menu). Only Sea Lion's look will remain; the picker goes.
- **Offered only with the theme.** A key in `mavernix-app.toml` such as `requires_theme = "sea-lion"` and the store honouring it.
