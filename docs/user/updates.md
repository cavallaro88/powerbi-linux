# Update, reinstall or remove Power BI Desktop

Close Desktop before maintenance. Back up your PBIX files and complete PBIP project folders outside the managed installation.

## Update the Linux tools

After you open Desktop from the menu, a report file or `pbi-linux open`, the launcher checks the project's recommended launcher release on GitHub in the background. If a newer version is available, the notification shows both versions. Choose **View release** to see the packages. The launcher makes at most one attempt every 24 hours, including when offline. Opening a report never waits for GitHub.

**Moving from a previous release to this checkout requires a clean installation.** Replacing the Linux package alone leaves user files in place. Follow [Switch versions or start fresh](#switch-versions-or-start-fresh) when crossing that boundary.

For an update within the same installation format, install the new launcher package following the steps for [Fedora](install.md), [Ubuntu or Debian](debian-ubuntu.md), or [Arch Linux or Omarchy](arch.md). Then apply the compatibility fixes and check the result:

```bash
pbi-linux update
pbi-linux doctor
```

Your installed Desktop version stays selected. By default, `update` uses the runtime version and GitHub release URL shipped in your launcher package. It reuses a verified download when available and applies the compatibility fixes in place. The launcher package supplies the version list, so install a newer package to receive a newer list. To reapply fixes using the runtime already on your computer, run `pbi-linux repair`.

## Switch versions or start fresh

The launcher in this checkout uses a new installation format. To move from 0.1.0-21 or earlier, you can use `reinstall` from the new launcher. Alternatively, after backing up, run `pbi-linux uninstall --purge` with the old launcher before switching and use `pbi-linux install` with the new one. For a checkout, [select its launcher in your terminal](install.md#choose-a-desktop-version).

1. Run `pbi-linux versions`. For the default version, the launcher downloads the installer. For another listed version, have its Microsoft x64 installer ready outside the managed installation.
2. Copy files you want to keep out of the managed installation. A clean install removes its profiles, saved sign-ins, settings, working caches, logs and any reports stored there. Verified installer downloads can be reused. You will sign in again.
3. For the default version, run `pbi-linux reinstall`. For a particular version, run `pbi-linux reinstall 2.161.732.0 --installer ~/Downloads/PBIDesktopSetup_x64.exe`. Type `reinstall` when prompted.
4. When setup finishes, run `pbi-linux open`.

With the published 0.1.0-21 launcher, a clean reinstall takes two commands. After backing up, run `pbi-linux uninstall --purge`, then `pbi-linux setup` (or `pbi-linux setup --installer FILE` for an installer that release accepts).

## Uninstall

| What to remove | Command |
| --- | --- |
| Desktop, all its managed data, download cache and menu integration (checkout launcher) | `pbi-linux uninstall` |
| The launcher package on Fedora | `sudo dnf remove powerbi-linux` |
| The launcher package on Ubuntu or Debian | `sudo apt remove powerbi-linux` |
| The launcher package on Arch or Omarchy | `sudo pacman -R powerbi-linux` |

To remove everything with the checkout launcher, run `pbi-linux uninstall` first. Type `uninstall` when prompted, then remove the launcher package. With the older 0.1.0-21 launcher, full removal requires `pbi-linux uninstall --purge`.

## Custom runtimes and interrupted updates

`pbi-linux update --published` explicitly replaces a newer or locally built Wine runtime with the published one. To install a local archive, supply `--runtime FILE --runtime-sha256 HASH`. The ordinary update command handles verification automatically.

If maintenance stops halfway, repeat the update or run `pbi-linux repair` before opening Desktop. To start over, follow the clean reinstall steps above. Desktop's own update notifications are disabled so you can choose a version the launcher supports. [Installation details](../reference/installation-lifecycle.md) · [Troubleshooting](troubleshooting.md)
