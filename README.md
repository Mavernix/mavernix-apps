# Mavernix apps

Mac-style apps for [Mavernix](https://github.com/Mavernix/mavernix). Get them from the App Store, open them, done.

Made for the Sea Lion theme (OS X 10.9) and they take their look and font from it. None of Apple's files are in here.

## TextEdit
![TextEdit](docs/screenshots/textedit.png)

## Activity Monitor
![Activity Monitor](docs/screenshots/activity-monitor.png)

## Font Book
![Font Book](docs/screenshots/font-book.png)

## Stickies
![Stickies](docs/screenshots/stickies.png)

## Notes
![Notes](docs/screenshots/notes.png)

## iCal
![iCal](docs/screenshots/ical.png)

## Mail
![Mail](docs/screenshots/mail.png)

## Terminal
![Terminal](docs/screenshots/terminal.png)

## QuickTime Player
![QuickTime Player](docs/screenshots/quicktime.png)

## Preview
![Preview](docs/screenshots/preview.png)

## Build

```sh
cmake -S . -B build && cmake --build build
```

## Release

Push a tag like `v0.2.0`. CI builds every app and makes the one release the store reads (`apps.toml` plus a bundle each). To try it without GitHub: `packaging/make-bundle APP out` for each app (in a Fedora 44 container), `packaging/make-release out VERSION release`, then `tools/smoke-test release PATH_TO_MAVERNIX PATH_TO_SEA_LION_THEME smoke`.

More in [PORTING.md](PORTING.md) and [CONTRIBUTING.md](CONTRIBUTING.md). By TJDownchurch, GPL-3.0-or-later ([LICENSE](LICENSE)).
