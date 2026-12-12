# Contributing

## No Apple files, ever

Don't add an installer, a disk image, anything unpacked from one, or a picture, icon, sound, font or desktop picture taken from Apple's software or made from it. That includes the fonts: they come from the theme the user imported. `tools/check-no-apple-files.sh` looks for the usual signs; CI runs it.

Numbers and facts about a file format are fine: a picture's number in an archive, an offset, a size.

## Rules for an app

- It stays in its own folder: `~/.local/share/mavernix/apps/NAME/` and its own settings. It doesn't change defaults, remove programs or patch the desktop.
- Looks aren't in the code. Sizes, colours and pictures come from the theme. If the theme can't say something yet, extend the theme format in Mavernix.
- Files are found next to the program, never at a fixed path.
- Name things after what they do, not after another system's products. (The app's title in its listing is the exception.)
- Commit messages start with a prefix: `feat(textedit): …`, `fix(style): …`, `chore: …`, `docs: …`, `build: …`.
