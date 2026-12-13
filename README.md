# Mavernix apps

Mac-style apps for [Mavernix](https://github.com/Mavernix/mavernix). Get them from the App Store, open them, done.

Made for the Sea Lion theme (OS X 10.9) and they take their look and font from it. None of Apple's files are in here.

## Download

All the apps are on the [releases page](https://github.com/Mavernix/mavernix-apps/releases/latest). You need Mavernix with the Sea Lion theme imported.

- **App Store:** open it, pick an app, install. This works on the Mavernix version after 0.7.1.
- **Any Mavernix right now:**
  ```sh
  curl -fsSLO https://github.com/Mavernix/mavernix-apps/releases/latest/download/install.py
  python3 install.py all        # or one: python3 install.py textedit
  ```
  It installs for you only (no sudo, nothing outside `~/.local/share`), checks every download's checksum, and updates when you run it again. Remove one with `python3 install.py --remove textedit`.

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
