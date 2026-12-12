# Screenshots

One picture per app, named after its folder in `apps/` (`textedit.png`, ...). The README shows them and the release attaches them, so the store has them too (`screenshots` in each `mavernix-app.toml`).

They are real windows, taken in a container under Sea Lion, with no window manager (hence the odd placement in Mail and Stickies). They show the theme's window buttons and font, which are Apple's. Mavernix itself doesn't allow that in its repository; the owner has decided to accept it here.

Retake one with `tools/smoke-test` (it writes `APP.png`) and `magick APP.png -trim +repage docs/screenshots/APP.png`.
