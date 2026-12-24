# SPDX-License-Identifier: GPL-3.0-or-later
"""Best-effort desktop notice for a newer recommended launcher release."""
import http.client
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.request

from . import __version__
from .common import LockBusy

CATALOG = 'https://raw.githubusercontent.com/cavallaro88/powerbi-linux/main/packaging/releases.json'
RELEASES = 'https://github.com/cavallaro88/powerbi-linux/releases/tag/'
DAY = 24 * 60 * 60
MAX_BYTES = 1024 * 1024


def schedule(paths):
    """Claim today's attempt before starting the worker, including offline attempts."""
    stamp = paths.cache / 'last-release-check'
    try:
        with paths.lock('release-check'):
            if stamp.exists() and 0 <= time.time() - stamp.stat().st_mtime < DAY:
                return
            stamp.touch(mode=0o600)
        # The CLI can exit as soon as Desktop accepts the report. Use the same
        # module search path as the broker, including when run from a checkout.
        subprocess.Popen(
            [sys.executable, '-P', '-m', 'pbi_linux.release_notice'],
            env=dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[1])),
            cwd='/', start_new_session=True, stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=sys.stderr if sys.stderr.isatty() else subprocess.DEVNULL)
    except (LockBusy, OSError):
        pass


def version_key(version):
    match = re.fullmatch(r'([0-9]+)\.([0-9]+)\.([0-9]+)-([0-9]+)', version)
    if not match:
        raise ValueError('Invalid launcher version')
    return tuple(int(part) for part in match.groups())


def check():
    try:
        with urllib.request.urlopen(CATALOG, timeout=5) as response:
            data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            return
        catalog = json.loads(data)
        tag = catalog.get('recommended_preview') if isinstance(catalog, dict) else None
        if not isinstance(tag, str) or not tag.startswith('v'):
            return
        version = tag[1:]
        if version_key(version) <= version_key(__version__):
            return
        url = RELEASES + tag
        title = 'Power BI Linux ' + version + ' is available'
        detail = 'Installed: ' + __version__ + '\n' + url
        if sys.stderr.isatty():
            print(title + '\n' + detail, file=sys.stderr)
        notice = subprocess.run(
            ['notify-send', '--app-name=Power BI Linux', '--icon=powerbi-linux',
             '--expire-time=20000', '--action=view=View release', title, detail],
            capture_output=True, text=True, timeout=60)
        if notice.returncode == 0 and notice.stdout.strip() == 'view':
            subprocess.Popen(['xdg-open', url], stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, ValueError, http.client.HTTPException, subprocess.TimeoutExpired):
        # Offline, bad metadata, or a desktop without a notification service.
        return


if __name__ == '__main__':
    check()
