# Porting plan

The apps were written against another fork of Mavernix and drew Apple's pictures that were compiled in. To publish them here:

1. **Code only.** Import an app's sources without its pictures (`data/art/`, `art.qrc`, icons).
2. **Pictures from the theme.** Every picture an app wants becomes a named entry that the Theme Installer cuts from the user's installer (as it does for Bandstand) and the app loads from `theme_directory`. Where an app can draw something itself, it keeps drawing it when the picture is missing.
3. **Mavericks first.** Sea Lion (OS X 10.9) is the look the apps are made for. Mountain Lion and Snow Leopard designs need installers Mavernix doesn't import; Mojave has a theme of its own and can come later.
4. **A bundle per app**, built in the Fedora 44 container, with a `mavernix-app.toml`.
5. **Offered only with the theme.** The store shows an app only when the look it needs is installed (needs a small change in Mavernix).

| App | State |
|---|---|
| TextEdit, Activity Monitor, Font Book, Stickies, Notes, iCal, Mail, Terminal, QuickTime Player, Preview | imported; each installs through the store's back end, starts in Fedora 44 and on Qt 6.12, and shows its window (tools/smoke-test) |
| iTunes | held back: its Cider support starts and kills Cider (`pkill -f -i cider`), runs Xvfb and rewrites Cider's launchers (`--take-over-cider`). It comes back as a player that only talks to a Cider that is already running |
| Finder, Messages, Zen theme | not part of this repository: Finder replaces Nautilus and sets portals, Messages and the Zen theme are separate projects |

## What the Theme Installer has to bring (for Mavernix, not this repository)

An app finds the theme's folder through `DESKTOP_SHELL_SETTINGS` (`theme_directory`). It reads:

- the theme's own window buttons, `images/{close,minimize,maximize}-{normal,hover,pressed,inactive,disabled}.png` (already there; Sea Lion Dark has its own set). A fullscreen button the theme lacks is drawn.
- `images/apps/APP/NAME.png` and `NAME@2x.png`: pictures cut from the installer for one app, by Mavernix's Theme Installer (`APP_PICTURES` in `make_theme.py` for Sea Lion, in `make_mojave_theme.py` for Mojave). Sea Lion brings the `mav-` names and every `ml-` (Mountain Lion design) picture that Mavericks still carries: TextEdit's alignment and list buttons, Activity Monitor's toolbar, Font Book's sidebar, view buttons and font check, Preview's toolbar, Notes' paper and add button, Mail's mailboxes, marks and toolbar, and Calendar's leather (`ical/ml-leather`). Mojave brings the `moj-` names from Mojave's catalogues. An app that finds a picture missing draws its own (`Aqua::artGlyph`, `artPixmap`, `artFile`).
- Still missing, because only Mountain Lion's own installer has them: the torn paper edge (`ml-torn`) of iCal and Notes, Notes' leather and yellow pad (`notes/ml-leather`, `ml-paper`), Notes' Mountain Lion buttons, and Font Book's Mojave `moj-custom`. Mountain Lion's design draws stand-ins for them: the torn edge is drawn in code (`Aqua::drawnTornEdge`), the rest as plain colour. iCal's Leopard date icon (`:/ical/blank.png`) is from an icon pack, not an installer, and stays drawn.
- `share/icons/<theme>/*/apps/mavernix-APP.png`: Apple's icon for each app (`make_icons.py`), which the desktop entries and the store listings (`icon_name`) ask for. Where the theme has none, the store shows the system's icon for that kind of program (`fallback_icon_names`: `accessories-text-editor`, `utilities-terminal` and so on, from Breeze, Papirus or Adwaita).

## Qt's private API (fixed for zip; the menus wait)

A program that uses Qt's private headers only runs on the exact Qt it was built with (`Qt_6.11_PRIVATE_API`), which breaks "built on the oldest system, runs on newer ones". Bundles carry none now:

- Word and OpenDocument files: `style/src/Zip.cpp`, a small zip reader and writer on zlib, tested against Python's `zipfile` (`tests/test_zip.cpp`).
- The top-bar menu and Hide Others (`WaylandAppMenu`, `WaylandToplevels`) need the Wayland surface, which Qt only hands out through a private header. They are off unless built with `-DMAVERNIX_WAYLAND_MENUS=ON`, and the menus stay in the window. Getting them into Mavernix's panel needs something from Mavernix itself (for example a documented way for apps to publish a menu).

## Tested

`tools/smoke-test` builds nothing: it takes the bundles `packaging/make-bundle` wrote, installs them with Mavernix's own App Store back end from a GitHub of our own (`tools/test-store-install.py`), and starts each under a virtual display in a Fedora 44 container with Sea Lion mounted, then screenshots it. Last run: all ten installed and ran, and ran on Arch's Qt 6.12 too. Not tested: a real desktop session (menus in the panel, the dock, Mission Control), real mail accounts, sound.

## Release

Decided: this is one repository, and Mavernix's store reads it as its `apps_repository` (`feat(app-store)` in the Mavernix repository): one release holds `apps.toml`, a bundle for each app and the pictures. `packaging/make-release` makes that; `.github/workflows/release.yml` runs it on a tag.

## Open questions

- **Licence and authors.** Settled: TJDownchurch wrote the apps and agreed to GPL-3.0-or-later with attribution (README, each app's `developer`). Source files still lack SPDX headers.
- **Designs.** The Design menu now offers Mavericks, Mojave and "Same as the Desktop", and in iCal also Mountain Lion (its leather comes from the Mavericks installer); the Snow Leopard design and "All Apps…" are gone. The Mojave design takes its pictures from the Mojave theme, the others from Sea Lion; a design whose theme is not the one in use draws stand-ins.
- **Offered only with the theme.** Done: `requires_theme = ["sea-lion", "mojave"]`, which the store honours from Mavernix 0.8.0.
