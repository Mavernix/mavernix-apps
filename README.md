# Mavernix apps

Mac-style apps for [Mavernix](https://github.com/Mavernix/mavernix). Get them from the App Store, open them, done.

Made for the Sea Lion (OS X 10.9) and Mojave (macOS 10.14) themes, and they take their look, pictures and icons from the one you use. None of Apple's files are in here: the Theme Installer cuts them from your own installer, and without it the apps draw stand-ins and wear your system's icons.

## Download

Get them from the App Store: open it, pick an app, install. You need Mavernix with the Sea Lion or the Mojave theme imported. (The store lists them from Mavernix 0.8.0; 0.8.1 brings their pictures and icons, 0.8.2 the system's icons where the theme has none.) The files are on the [releases page](https://github.com/Mavernix/mavernix-apps/releases/latest) too.

## TextEdit
![TextEdit](docs/screenshots/textedit.png) ![TextEdit, dark](docs/screenshots/textedit-dark.png)

## Activity Monitor
![Activity Monitor](docs/screenshots/activity-monitor.png) ![Activity Monitor, dark](docs/screenshots/activity-monitor-dark.png)

## Font Book
![Font Book](docs/screenshots/font-book.png) ![Font Book, dark](docs/screenshots/font-book-dark.png)

## Stickies
![Stickies](docs/screenshots/stickies.png)

## Notes
![Notes](docs/screenshots/notes.png) ![Notes, dark](docs/screenshots/notes-dark.png)

## iCal
![iCal](docs/screenshots/ical.png) ![iCal, dark](docs/screenshots/ical-dark.png)

## Mail
![Mail](docs/screenshots/mail.png)

## Terminal
![Terminal](docs/screenshots/terminal.png) ![Terminal, dark](docs/screenshots/terminal-dark.png)

## QuickTime Player
![QuickTime Player](docs/screenshots/quicktime.png) ![QuickTime Player, dark](docs/screenshots/quicktime-dark.png)

## Preview
![Preview](docs/screenshots/preview.png) ![Preview, dark](docs/screenshots/preview-dark.png)

## Build

```sh
cmake -S . -B build && cmake --build build
```

## Release

Push a tag like `v0.2.0`. CI builds every app and makes the one release the store reads (`apps.toml` plus a bundle each). To try it without GitHub: `packaging/make-bundle APP out` for each app (in a Fedora 44 container), `packaging/make-release out VERSION release`, then `tools/smoke-test release PATH_TO_MAVERNIX PATH_TO_SEA_LION_THEME smoke`.

More in [PORTING.md](PORTING.md) and [CONTRIBUTING.md](CONTRIBUTING.md). By TJDownchurch, GPL-3.0-or-later ([LICENSE](LICENSE)).
