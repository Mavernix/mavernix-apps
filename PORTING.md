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
