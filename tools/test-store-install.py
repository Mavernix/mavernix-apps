#!/usr/bin/env python3
"""Installs bundles through Mavernix's real App Store back end, from a GitHub of our own.

    python3 tools/test-store-install.py MAVERNIX_BACKEND_DIR RELEASES_DIR [HOME_DIR]

MAVERNIX_BACKEND_DIR is src/apps/app-store/backend of a Mavernix checkout (or
/usr/lib/mavernix/... of an installed one). RELEASES_DIR holds one folder per
app, as packaging/make-bundle writes it (APP-x86_64.tar.gz, mavernix-app.toml).
Each app is published as a repository of the Mavernix organisation with the app
topic, then installed with `app_store.py install`, as the store does, into
HOME_DIR (a new temporary folder if left out; its path is printed).

Nothing goes to the internet. Prints one line per app, and exits 1 if any failed.
"""

import hashlib
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ORGANISATION = "Mavernix"
TOPIC = "mavernix-app"
LISTING = "mavernix-app.toml"


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, request, client_address, server):
        super().__init__(request, client_address, server, directory=server.folder)

    def log_message(self, *arguments):
        pass


def publish(site, address, releases):
    """Writes what GitHub's API would answer for each app in `releases`."""
    repositories = []
    for folder in sorted(releases.iterdir()):
        bundle = folder / f"{folder.name}-x86_64.tar.gz"
        if not (folder / LISTING).is_file() or not bundle.is_file():
            print(f"{folder.name}: skipped, it has no {LISTING} or no bundle")
            continue
        repositories.append({
            "name": folder.name, "full_name": f"{ORGANISATION}/{folder.name}",
            "html_url": f"https://github.com/{ORGANISATION}/{folder.name}",
            "owner": {"login": ORGANISATION}, "topics": [TOPIC], "archived": False,
        })
        assets = []
        for file in folder.iterdir():
            served = site / "downloads" / folder.name / file.name
            served.parent.mkdir(parents=True, exist_ok=True)
            served.write_bytes(file.read_bytes())
            assets.append({
                "name": file.name, "size": file.stat().st_size,
                "browser_download_url": f"{address}/downloads/{folder.name}/{file.name}",
                "digest": "sha256:" + hashlib.sha256(file.read_bytes()).hexdigest(),
            })
        release = site / "api" / "repos" / ORGANISATION / folder.name / "releases" / "latest"
        release.parent.mkdir(parents=True, exist_ok=True)
        release.write_text(json.dumps({"tag_name": "v0.0.0", "published_at": "2026-12-12T12:00:00Z",
                                       "body": "A test release.", "assets": assets}))
    listing = site / "api" / "orgs" / ORGANISATION / "repos"
    listing.parent.mkdir(parents=True, exist_ok=True)
    listing.write_text(json.dumps(repositories))
    return [repository["name"] for repository in repositories]


def main(arguments):
    if len(arguments) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    backend, releases = Path(arguments[0]).resolve(), Path(arguments[1]).resolve()
    home = Path(arguments[2]) if len(arguments) == 3 else Path(tempfile.mkdtemp(prefix="store-home-"))
    home.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as site_folder:
        site = Path(site_folder)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        server.folder = site_folder
        threading.Thread(target=server.serve_forever, daemon=True).start()
        address = f"http://127.0.0.1:{server.server_address[1]}"
        names = publish(site, address, releases)

        environment = dict(os.environ, MAVERNIX_APP_STORE_API=f"{address}/api", HOME=str(home),
                           XDG_DATA_HOME=str(home / "data"), XDG_CACHE_HOME=str(home / "cache"),
                           XDG_CONFIG_HOME=str(home / "config"))
        failed = 0
        for name in names:
            result = subprocess.run([sys.executable, str(backend / "app_store.py"), "install", ORGANISATION, TOPIC, name],
                                    env=environment, capture_output=True, text=True)
            lines = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
            ended = lines[-1] if lines else {}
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
