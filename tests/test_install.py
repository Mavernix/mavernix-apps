"""packaging/install.py against a made-up GitHub: python3 -I tests/test_install.py"""

import hashlib
import http.server
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import threading
import unittest
from pathlib import Path

INSTALL = Path(__file__).resolve().parent.parent / "packaging" / "install.py"

ENTRY = "[Desktop Entry]\nType=Application\nName=Tuner\nExec=tuner %F\nTryExec=tuner\nIcon=tuner\n"
APPS = """
[tuner]
title = "Tuner"
summary = "Tunes guitars"
version = "1.0.0"
requires_theme = "sea-lion"
command = "bin/tuner"
desktop_entry = "share/applications/tuner.desktop"
"""


def make_bundle(extra=None, name="tuner"):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w:gz") as archive:
        for path, text, mode in [("bin/tuner", "#!/bin/sh\n", 0o755), ("share/applications/tuner.desktop", ENTRY, 0o644)]:
            member = tarfile.TarInfo(f"{name}/{path}")
            member.size, member.mode = len(text.encode()), mode
            archive.addfile(member, io.BytesIO(text.encode()))
        for path, mode in (extra or {}).items():
            member = tarfile.TarInfo(path)
            member.size, member.mode = 1, mode
            archive.addfile(member, io.BytesIO(b"x"))
    return data.getvalue()


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, request, client_address, server):
        super().__init__(request, client_address, server, directory=server.folder)

    def log_message(self, *arguments):
        pass


class TestInstall(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        root = Path(self.temporary.name)
        self.site, self.home = root / "site", root / "home"
        self.site.mkdir()
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.folder = str(self.site)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.address = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.release()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.temporary.cleanup()

    def release(self, bundle=None, digest=True, checksum=None):
        bundle = bundle if bundle is not None else make_bundle()
        files = {"apps.toml": APPS.encode(), "tuner-x86_64.tar.gz": bundle}
        assets = []
        for name, content in files.items():
            (self.site / name).write_bytes(content)
            asset = {"name": name, "browser_download_url": f"{self.address}/{name}"}
            if digest:
                asset["digest"] = "sha256:" + (checksum or hashlib.sha256(content).hexdigest())
            assets.append(asset)
        latest = self.site / "repos" / "Mavernix" / "mavernix-apps" / "releases" / "latest"
        latest.parent.mkdir(parents=True, exist_ok=True)
        latest.write_text(json.dumps({"tag_name": "v1.0.0", "assets": assets}))

    def run_install(self, *arguments, theme=True):
        if theme:
            theme_file = self.home / "data" / "mavernix" / "themes" / "sea-lion" / "theme.toml"
            theme_file.parent.mkdir(parents=True, exist_ok=True)
            theme_file.write_text("")
        environment = dict(os.environ, HOME=str(self.home), XDG_DATA_HOME=str(self.home / "data"),
                           XDG_DATA_DIRS=str(self.home / "none"), MAVERNIX_APPS_API=self.address)
        finished = subprocess.run([sys.executable, "-I", str(INSTALL), *arguments], env=environment,
                                  capture_output=True, text=True)
        return finished.returncode, finished.stdout + finished.stderr

    def app(self):
        return self.home / "data" / "mavernix" / "apps" / "tuner"

    def entry(self):
        return self.home / "data" / "applications" / "tuner.desktop"

    def test_lists_the_apps(self):
        code, output = self.run_install()
        self.assertEqual(code, 0)
        self.assertIn("Tuner: Tunes guitars", output)

    def test_installs_into_the_users_folders(self):
        code, output = self.run_install("tuner")
        self.assertEqual((code, output.strip()), (0, "tuner: installed v1.0.0"))
        self.assertTrue((self.app() / "bundle" / "bin" / "tuner").is_file())
        entry = self.entry().read_text()
        self.assertIn(f"Exec={self.app() / 'bundle' / 'bin' / 'tuner'} %F", entry)
        self.assertNotIn("TryExec", entry)
        self.assertIn("X-Mavernix-Apps-Installed=tuner", entry)

    def test_all_means_every_app(self):
        self.assertEqual(self.run_install("all")[0], 0)
        self.assertTrue(self.app().is_dir())

    def test_running_it_again_updates(self):
        self.run_install("tuner")
        (self.app() / "bundle" / "leftover").write_text("old")
        self.assertEqual(self.run_install("tuner")[0], 0)
        self.assertFalse((self.app() / "bundle" / "leftover").exists())

    def test_without_the_theme_it_refuses_unless_forced(self):
        code, output = self.run_install("tuner", theme=False)
        self.assertEqual(code, 1)
        self.assertIn("sea-lion theme, which isn't installed", output)
        self.assertFalse(self.app().exists())
        self.assertEqual(self.run_install("tuner", "--force", theme=False)[0], 0)

    def test_a_download_that_does_not_match_its_checksum_installs_nothing(self):
        self.release(checksum="0" * 64)
        code, output = self.run_install("tuner")
        self.assertEqual(code, 1)
        self.assertIn("doesn't match its checksum", output)
        self.assertFalse(self.app().exists())

    def test_without_a_checksum_it_refuses(self):
        self.release(digest=False)
        self.assertEqual(self.run_install("tuner")[0], 1)
        self.assertFalse(self.app().exists())

    def test_a_download_that_reaches_out_of_its_folder_installs_nothing(self):
        self.release(bundle=make_bundle({"tuner/../../../escaped": 0o644}))
        code, _ = self.run_install("tuner")
        self.assertEqual(code, 1)
        self.assertFalse(self.app().exists())
        self.assertFalse((self.home / "escaped").exists())

    def test_a_set_user_id_program_loses_that_right(self):
        self.release(bundle=make_bundle({"tuner/bin/sudo-like": 0o4755}))
        self.assertEqual(self.run_install("tuner")[0], 0)
        self.assertEqual((self.app() / "bundle" / "bin" / "sudo-like").stat().st_mode & 0o7000, 0)

    def test_an_entry_of_your_own_is_left_alone(self):
        self.entry().parent.mkdir(parents=True)
        self.entry().write_text("[Desktop Entry]\nName=Mine\n")
        self.assertEqual(self.run_install("tuner")[0], 0)
        self.assertEqual(self.entry().read_text(), "[Desktop Entry]\nName=Mine\n")

    def test_remove_takes_away_what_it_installed(self):
        self.run_install("tuner")
        code, output = self.run_install("--remove", "tuner")
        self.assertEqual((code, output.strip()), (0, "tuner: removed"))
        self.assertFalse(self.app().exists())
        self.assertFalse(self.entry().exists())

    def test_an_unknown_app_is_said_so(self):
        code, output = self.run_install("drums")
        self.assertEqual(code, 1)
        self.assertIn("No such app: drums", output)


if __name__ == "__main__":
    unittest.main()
