#!/usr/bin/env python3
"""Installs a release through Mavernix's real App Store back end, from a GitHub of our own.

    python3 tools/test-store-install.py MAVERNIX_BACKEND_DIR RELEASE_DIR [HOME_DIR]

MAVERNIX_BACKEND_DIR is src/apps/app-store/backend of a Mavernix checkout (or
/usr/lib/mavernix/... of an installed one). RELEASE_DIR is what
packaging/make-release wrote: apps.toml, the bundles and the pictures. It is
published as the latest release of the organisation's repository mavernix-apps
(the store's `apps_repository`), then each app is installed with
`app_store.py install`, as the store does, into HOME_DIR (a new temporary
folder if left out; its path is printed).

Nothing goes to the internet. Prints one line per app, and exits 1 if any
app is missing from the store's catalog or failed to install.
"""

import hashlib
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import tomllib
from pathlib import Path

ORGANISATION = "Mavernix"
TOPIC = "mavernix-app"
REPOSITORY = "mavernix-apps"


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, request, client_address, server):
        super().__init__(request, client_address, server, directory=server.folder)

    def log_message(self, *arguments):
        pass


def publish(site, address, release):
    """Writes what GitHub's API would answer for `release`, a folder of files."""
    assets = []
    for file in sorted(release.iterdir()):
        served = site / "downloads" / file.name
        served.parent.mkdir(parents=True, exist_ok=True)
        served.write_bytes(file.read_bytes())
        assets.append({
            "name": file.name, "size": file.stat().st_size,
            "browser_download_url": f"{address}/downloads/{file.name}",
            "digest": "sha256:" + hashlib.sha256(file.read_bytes()).hexdigest(),
        })
    latest = site / "api" / "repos" / ORGANISATION / REPOSITORY / "releases" / "latest"
    latest.parent.mkdir(parents=True, exist_ok=True)
    latest.write_text(json.dumps({"tag_name": "v0.0.0", "published_at": "2026-12-12T12:00:00Z",
                                  "body": "A test release.", "assets": assets}))
    listing = site / "api" / "orgs" / ORGANISATION / "repos"
    listing.parent.mkdir(parents=True, exist_ok=True)
    listing.write_text(json.dumps([{
        "name": REPOSITORY, "full_name": f"{ORGANISATION}/{REPOSITORY}",
        "html_url": f"https://github.com/{ORGANISATION}/{REPOSITORY}",
        "owner": {"login": ORGANISATION}, "topics": [], "archived": False,
    }]))


def run_back_end(backend, environment, *arguments):
    result = subprocess.run([sys.executable, str(backend / "app_store.py"), *arguments],
                            env=environment, capture_output=True, text=True)
    return result, [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]


def main(arguments):
    if len(arguments) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    backend, release = Path(arguments[0]).resolve(), Path(arguments[1]).resolve()
    home = Path(arguments[2]) if len(arguments) == 3 else Path(tempfile.mkdtemp(prefix="store-home-"))
    home.mkdir(parents=True, exist_ok=True)
    names = list(tomllib.loads((release / "apps.toml").read_text()))

    with tempfile.TemporaryDirectory() as site_folder:
        site = Path(site_folder)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.folder = site_folder
        threading.Thread(target=server.serve_forever, daemon=True).start()
        address = f"http://127.0.0.1:{server.server_address[1]}"
        publish(site, address, release)

        environment = dict(os.environ, MAVERNIX_APP_STORE_API=f"{address}/api", HOME=str(home),
                           XDG_DATA_HOME=str(home / "data"), XDG_CACHE_HOME=str(home / "cache"),
                           XDG_CONFIG_HOME=str(home / "config"))
        failed = 0
        # The apps ask for the Sea Lion theme: without it the store leaves them out.
        _, events = run_back_end(backend, environment, "catalog", ORGANISATION, TOPIC, "", REPOSITORY)
        shown = [app["name"] for app in (events[0] if events else {}).get("apps", [])]
        if shown:
            failed += 1
            print(f"FAILED, offered without the theme they need: {', '.join(shown)}")
        else:
            print("without Sea Lion, none is offered")
        # A stand-in for the imported theme, which the store only looks for.
        theme = home / "data" / "mavernix" / "themes" / "sea-lion"
        theme.mkdir(parents=True, exist_ok=True)
        (theme / "theme.toml").write_text("")
        # What the store window shows: every app, from the apps repository.
        _, events = run_back_end(backend, environment, "catalog", ORGANISATION, TOPIC, "", REPOSITORY)
        catalog = events[0] if events else {}
        offered = {app["name"] for app in catalog.get("apps", [])}
        if catalog.get("problem"):
            print(f"catalog: {catalog['problem']}")
            failed += 1
        for name in names:
            if name not in offered:
                failed += 1
                print(f"{name}: FAILED, the store doesn't offer it")
                continue
            result, events = run_back_end(backend, environment, "install", ORGANISATION, TOPIC, name, "", REPOSITORY)
            ended = events[-1] if events else {}
            if result.returncode == 0 and ended.get("event") == "done":
                print(f"{name}: installed")
            else:
                failed += 1
                print(f"{name}: FAILED {ended.get('message') or result.stderr.strip()[-300:]}")
        server.shutdown()
    print(f"home: {home}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
