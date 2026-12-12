# Mavernix apps

Mac-style apps for the [Mavernix](https://github.com/Mavernix/mavernix) desktop, installed from its App Store.

This repository is a work in progress: the apps come from a set made by someone else and are being brought in one at a time (see [PORTING.md](PORTING.md)). Nothing here is released yet.

## How it is meant to work

- Each folder in `apps/` is one app. A release of it is a bundle for the App Store ([docs/app-store.md](https://github.com/Mavernix/mavernix/blob/main/docs/app-store.md) in Mavernix says what a release needs).
- **No Apple files are in this repository or in a bundle.** An app's pictures are cut from the user's own installer by the Theme Installer, when they import Sea Lion, and the app reads them from the theme (`theme_directory` in the file `DESKTOP_SHELL_SETTINGS` names, as Bandstand does). Without that theme, the app is not offered.
- Apps don't change the rest of the system: no default applications, no removed programs, nothing outside the app's own folder.

## Authors and licence

The apps were written by TJDownchurch, who agreed to release them under the same licence as Mavernix, GPL-3.0-or-later (see [LICENSE](LICENSE)). Changes here are by the Mavernix contributors. The two Wayland protocol files in `style/protocols/` keep their own licences (their headers say which).

## Layout

| Folder | What it is |
|---|---|
| `style/` | the widgets the apps share, and how they find the theme |
| `apps/NAME/` | one app each |
| `packaging/` | builds an app's bundle for the store |
| `tools/` | checks |

## Building

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```

Needs Qt 6 (Widgets, Network; DBus and Svg are optional), and for some apps libvterm, poppler-qt6, TagLib or libmpv.

## Before you commit

```sh
sh tools/check-no-apple-files.sh
```
