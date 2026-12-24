# Power BI Linux

Run Microsoft Power BI Desktop on Linux and open PBIX, PBIP and PBIR reports from the terminal or file manager. Fedora 44 x86_64 with Wayland is the tested platform. [Ubuntu and Debian](docs/user/debian-ubuntu.md) and [Arch Linux and Omarchy](docs/user/arch.md) are experimental.

**Beta software.** This community project is independent of Microsoft. Keep a backup of your complete project and try a copy of your report first. [Known issues](docs/user/known-issues.md)

## Install on Fedora

In the download folder, install the binary RPM from the [0.1.0-21 beta release](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-21).

```bash
sudo dnf install ./powerbi-linux-0.1.0-21.fc44.noarch.rpm
pbi-linux setup
```

Run setup as your normal user. It downloads and verifies Desktop **2.160.1233.0** and its dependencies. Open **Power BI Desktop (Wine)** from the application menu or launch a report directly.

```bash
pbi-linux open ~/Documents/Sales.pbix
```

## Choose a Desktop version

**In the [0.1.0-22 preview](docs/releases/v0.1.0-22.md)**, use the new launcher. To try it from this checkout, run `export PATH="$PWD/packaging:$PATH"` from the repository root. Use the same terminal for these commands and for `pbi-linux open`.

**Upgrading from 0.1.0-21 or earlier?** This launcher uses a new installation format. Back up your projects and [reinstall Desktop](docs/user/updates.md#switch-versions-or-start-fresh). Updating the launcher package alone leaves user files in place.

| I want to… | Command |
| --- | --- |
| See my active Desktop version and the versions I can install | `pbi-linux versions` |
| Install the default Desktop on first use | `pbi-linux install` |
| Install a listed version from my Microsoft installer | `pbi-linux install 2.161.732.0 --installer ~/Downloads/PBIDesktopSetup_x64.exe` |
| Update Linux compatibility fixes for my current Desktop | `pbi-linux update` |
| Check why Desktop won't open | `pbi-linux doctor` |

The default downloads automatically. All other listed versions require their Microsoft installer. Unlisted versions are unsupported. [Installation flow diagram](docs/user/install.md#how-installation-works-in-010-22)

## Reinstall or remove

Close Desktop and **back up reports outside its installation folders**. Copy the whole folder for PBIP projects. A clean reinstall removes the profile, saved sign-ins, settings, logs and any reports inside the installation. It reuses verified downloads.

- `pbi-linux reinstall` installs the default Desktop again. To switch versions, add `--installer` and the path to a supported Microsoft installer.
- `pbi-linux uninstall` asks for confirmation, then removes Desktop, its managed data and its downloads. Remove the launcher separately with your Linux package manager.

[User guides](docs/user/README.md) · [Release history](docs/releases.md) · [Development and testing](docs/development/README.md) · [Technical reference](docs/reference/README.md) · [Contributing](CONTRIBUTING.md)

The launcher is GPL-3.0-or-later and runs Desktop using Wine and DXVK. [License](LICENSE) · [Third-party notices](LICENSES/) · [Component credits](docs/reference/patches.md)
