# Porting plan

The apps were written against another fork of Mavernix and drew Apple's pictures that were compiled in. To publish them here:

1. **Code only.** Import an app's sources without its pictures (`data/art/`, `art.qrc`, icons).
2. **Pictures from the theme.** Every picture an app wants becomes a named entry that the Theme Installer cuts from the user's installer (as it does for Bandstand) and the app loads from `theme_directory`. Where an app can draw something itself, it keeps drawing it when the picture is missing.
3. **Mavericks first.** Sea Lion (OS X 10.9) is the look the apps are made for. Mountain Lion and Snow Leopard designs need installers Mavernix doesn't import; Mojave has a theme of its own and can come later.
4. **A bundle per app**, built in the Fedora 44 container, with a `mavernix-app.toml`.
5. **Offered only with the theme.** The store shows an app only when the look it needs is installed (needs a small change in Mavernix).

| App | State |
|---|---|
| TextEdit | porting (pilot) |
| others | not started |

## What the Theme Installer has to bring (for Mavernix, not this repository)

An app finds the theme's folder through `DESKTOP_SHELL_SETTINGS` (`theme_directory`). It reads:

- the theme's own window buttons, `images/{close,minimize,maximize}-{normal,hover,pressed,inactive,disabled}.png` (already there; Sea Lion Dark has its own set). A fullscreen button the theme lacks is drawn.
- `apps/APP/NAME.png` and `NAME@2x.png`: pictures cut from the installer for one app. TextEdit wants `apps/textedit/align-0..3` and `apps/textedit/list` (OS X 10.9's SArtFile entries 118, 119, 121, 120 and 142, which the Theme Installer already decodes). Without them it draws the glyphs itself.

## Open questions

- **Distribution.** The store installs one repository as one app (its name, its release's tag, `NAME-x86_64.tar.gz`). This repository holds many apps, so it needs either a release repository per app that CI publishes to, or the store learning to read a list of apps from one repository, as it does for extensions (`mavernix-extensions`).
- **Licence and authors.** The code comes from someone else's set; no licence is chosen until they say which.
- **Designs.** The apps still offer Mountain Lion, Snow Leopard and Mojave designs and a design picker (`Design.conf`, "All Apps…" in the Look menu). Only Sea Lion's look will remain; the picker goes.
- **Offered only with the theme.** A key in `mavernix-app.toml` such as `requires_theme = "sea-lion"` and the store honouring it.
