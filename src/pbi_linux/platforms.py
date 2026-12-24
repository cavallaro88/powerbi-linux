# SPDX-License-Identifier: GPL-3.0-or-later
"""Explicit desktop targets; distribution ancestry does not imply compatibility."""
from pathlib import Path
import shlex


def release(text=None):
    if text is None:
        text = Path('/etc/os-release').read_text()
    result = {}
    for line in text.splitlines():
        key, separator, value = line.partition('=')
        if separator and key in ('ID', 'VERSION_ID', 'PRETTY_NAME'):
            try:
                words = shlex.split(value, comments=True)
            except ValueError:
                continue
            if len(words) == 1:
                result[key] = words[0]
    return result


def status(info=None):
    info = release() if info is None else info
    name, version = info.get('ID', ''), info.get('VERSION_ID', '')
    if name == 'fedora':
        if version in ('44', '45'):
            return True, 'Fedora ' + version
        return True, 'Fedora ' + (version or '(unknown version)') + ' is experimental'
    if (name, version) in (('ubuntu', '24.04'), ('ubuntu', '26.04'), ('debian', '13')):
        return True, name.capitalize() + ' ' + version + ' is experimental'
    if name in ARCH:
        return True, ARCH[name]
    detected = info.get('PRETTY_NAME') or (name + ' ' + version).strip() or 'unknown distribution'
    return False, 'Detected ' + detected + '. Targets: ' + TARGETS


# Rolling releases have no VERSION_ID to pin. Other Arch derivatives are not
# accepted through ID_LIKE; each needs its own native evidence.
ARCH = {'arch': 'Arch Linux', 'omarchy': 'Omarchy'}
TARGETS = ('Fedora 44/45, Arch Linux and Omarchy (x86_64 / Wayland). '
           'Experimental: Ubuntu 24.04/26.04 and Debian 13')


def ntlm_help():
    name = release().get('ID')
    if name in ('ubuntu', 'debian'):
        return 'Run sudo apt install winbind before opening Power BI'
    if name in ARCH:
        return 'Run sudo pacman -S samba before opening Power BI'
    return 'Install samba-winbind-clients before opening Power BI'
