#pragma once

#include <QString>

// Where the active Mavernix theme keeps its files. The desktop starts every
// program with DESKTOP_SHELL_SETTINGS set to a JSON file (Mavernix's
// session/make_shell_config.py writes it) whose "theme_directory" is the
// theme's folder. Without it, or outside a Mavernix session, the folder is
// empty and the apps draw what they can themselves.
namespace Aqua {
QString themeFolder();

// A picture the theme brings for the whole desktop, such as its window
// buttons: "images/close-normal.png" in the theme's folder. Empty if missing.
QString themePicture(const QString &relativePath);

// A picture the Theme Installer cut from the user's installer for one app:
// "images/apps/APP/NAME.png" in the theme's folder. Empty if missing.
QString appPicture(const QString &app, const QString &name);
}
