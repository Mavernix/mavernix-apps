#!/usr/bin/env python3
"""Installs Mavernix apps from this repository's latest release, for you only.

    python3 install.py              what there is
    python3 install.py textedit     one app (or several names)
    python3 install.py all          every app
    python3 install.py --remove textedit

This is for Mavernix versions whose App Store doesn't list these apps yet; the
store does the same once it does (and keeps them up to date). Nothing is
written outside your own folders (~/.local/share/mavernix/apps/ and
~/.local/share/applications/), nothing needs sudo, and no other program is
touched. Run it again to update. Needs Mavernix with the Sea Lion theme
imported, as the apps are made for it (--force skips that check).
"""

import hashlib
import json
import os
import platform
import shlex
import shutil
import sys
import tarfile
import tempfile
import tomllib
import urllib.request
from pathlib import Path

API = os.environ.get("MAVERNIX_APPS_API", "https://api.github.com").rstrip("/")
REPOSITORY = "Mavernix/mavernix-apps"
MARK = "X-Mavernix-Apps-Installed"


def data_folder():
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "mavernix-apps-install"})
    with urllib.request.urlopen(request, timeout=60) as answer:
        return answer.read()


def theme_installed(name):
    system = os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share"
    folders = [data_folder()] + [Path(folder) for folder in system.split(":") if folder]
    return any((folder / "mavernix" / "themes" / name / "theme.toml").is_file() for folder in folders)


def latest_release():
    release = json.loads(fetch(f"{API}/repos/{REPOSITORY}/releases/latest"))
    assets = {asset["name"]: asset for asset in release["assets"]}
    if "apps.toml" not in assets:
        raise SystemExit("The latest release has no apps.toml.")
    apps = tomllib.loads(fetch(assets["apps.toml"]["browser_download_url"]).decode())
    return release["tag_name"], apps, assets


def unpack(archive, name, into):
    with tarfile.open(archive) as bundle:
        top_folders = {Path(member.name).parts[0] for member in bundle.getmembers()}
        if top_folders != {name}:
            raise SystemExit(f"The download should hold one folder, {name}, but holds {sorted(top_folders)}.")
        # The "data" filter refuses paths out of the folder, device files and set-user-ID programs.
        bundle.extractall(into, filter="data")
    (into / name).rename(into / "bundle")


def exec_quote(argument):
    if argument and not any(c in argument for c in ' \t\n"\'\\><~|&;$*?#()`'):
        return argument
    return ('"' + "".join("\\" + c if c in '"`$\\' else c for c in argument) + '"').replace("\\", "\\\\")


def write_entry(name, app, folder):
    """The bundle's desktop entry, with Exec pointing at the installed program."""
    command = folder / "bundle" / app["command"]
    lines, in_main = [], False
    for line in (folder / "bundle" / app["desktop_entry"]).read_text().splitlines():
        if line.startswith("["):
            in_main = line.strip() == "[Desktop Entry]"
        elif in_main and line.startswith("Exec="):
            arguments = shlex.split(line.removeprefix("Exec="))[1:]
            line = "Exec=" + " ".join(exec_quote(a) for a in [str(command), *arguments])
        elif in_main and line.startswith("TryExec="):
            continue
        lines.append(line)
        if line.strip() == "[Desktop Entry]":
            lines.append(f"{MARK}={name}")
    entry = data_folder() / "applications" / Path(app["desktop_entry"]).name
    # An entry of that name this script didn't write is yours (or the store's): leave it.
    if entry.is_file() and f"{MARK}={name}" not in entry.read_text().splitlines():
        print(f"  (leaving your own {entry.name} as it is)")
        return
    entry.parent.mkdir(parents=True, exist_ok=True)
    entry.write_text("\n".join(lines) + "\n")


def install(name, app, assets, version):
    bundle_name = f"{name}-{platform.machine()}.tar.gz"
    asset = assets.get(bundle_name)
    if asset is None:
        raise SystemExit(f"{name}: the release has no {bundle_name} (these apps are built for x86_64).")
    wanted = (asset.get("digest") or "").removeprefix("sha256:")
    if not wanted:
        raise SystemExit(f"{name}: GitHub gave no checksum for the download, so it can't be checked.")
    data = fetch(asset["browser_download_url"])
    if hashlib.sha256(data).hexdigest() != wanted:
        raise SystemExit(f"{name}: the download doesn't match its checksum; nothing was installed.")

    apps_folder = data_folder() / "mavernix" / "apps"
    new = apps_folder / f".{name}-new"
    shutil.rmtree(new, ignore_errors=True)
    new.mkdir(parents=True)
    try:
        with tempfile.NamedTemporaryFile(suffix=".tar.gz") as file:
            file.write(data)
            file.flush()
            unpack(file.name, name, new)
        for key in ("command", "desktop_entry"):
            if not (new / "bundle" / app[key]).is_file():
                raise SystemExit(f"{name}: the download has no {app[key]}.")
        (new / "installed.txt").write_text(f"{version}\nby mavernix-apps install.py\n")
    except BaseException:
        shutil.rmtree(new, ignore_errors=True)
        raise
    folder = apps_folder / name
    old = apps_folder / f".{name}-old"
    shutil.rmtree(old, ignore_errors=True)
    if folder.exists():
        folder.rename(old)
    new.rename(folder)
    shutil.rmtree(old, ignore_errors=True)
    write_entry(name, app, folder)
    print(f"{name}: installed {version}")


def remove(name):
    folder = data_folder() / "mavernix" / "apps" / name
    if not folder.is_dir():
        print(f"{name}: not installed")
        return
    for entry in (data_folder() / "applications").glob("*.desktop"):
        if f"{MARK}={name}" in entry.read_text().splitlines():
            entry.unlink()
    shutil.rmtree(folder)
    print(f"{name}: removed")


def main(arguments):
    if {"-h", "--help"} & set(arguments):
        print(__doc__)
        return 0
    force = "--force" in arguments
    arguments = [a for a in arguments if a != "--force"]
    if arguments[:1] == ["--remove"]:
        if len(arguments) < 2:
            raise SystemExit("Name the app to remove: python3 install.py --remove NAME")
        for name in arguments[1:]:
            remove(name)
        return 0
    version, apps, assets = latest_release()
    if not arguments:
        print(f"Apps in release {version}:")
        for name, app in apps.items():
            print(f"  {name:18} {app['title']}: {app['summary']}")
        print("\nInstall some with: python3 install.py NAME [NAME...]   or   python3 install.py all")
        return 0
    names = list(apps) if arguments == ["all"] else arguments
    unknown = [name for name in names if name not in apps]
    if unknown:
        raise SystemExit(f"No such app: {', '.join(unknown)}. Run it without names to see the list.")
    for name in names:
        needed = [theme for theme in (apps[name].get("requires_theme") or []) if isinstance(theme, str)]
        if isinstance(apps[name].get("requires_theme"), str):
            needed = [apps[name]["requires_theme"]]
        if needed and not force and not any(theme_installed(theme) for theme in needed):
            raise SystemExit(f"{name} is made for the {' or '.join(needed)} theme, which isn't installed "
                             "(import it with the Theme Installer, or use --force).")
    for name in names:
        install(name, apps[name], assets, version)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
