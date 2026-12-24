# Power BI Linux

Run Microsoft Power BI Desktop on Linux and open PBIX, PBIP and PBIR reports from the menu, file manager or terminal. You need an x86_64 computer with Wayland and Vulkan.

**[Download 0.1.0-22 beta](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-22)**, the recommended release. This is an independent community project. Back up your reports before installation or updates. For PBIP, copy the complete project directory. [Known issues](docs/user/known-issues.md)

## Install

Download the package for your distribution from the release above. In the download folder, run the matching command.

| Distribution | Install the launcher |
| --- | --- |
| [Fedora 44](docs/user/install.md) | `sudo dnf install ./powerbi-linux-0.1.0-22.fc44.noarch.rpm` |
| [Fedora 45](docs/user/install.md) | `sudo dnf install ./powerbi-linux-0.1.0-22.fc45.noarch.rpm` |
| [Arch Linux or Omarchy](docs/user/arch.md) | `sudo pacman -U ./powerbi-linux-0.1.0-22-x86_64.pkg.tar.zst` |
| [Debian 13 or Ubuntu 24.04/26.04](docs/user/debian-ubuntu.md) (experimental) | `sudo apt install ./powerbi-linux_0.1.0-22.experimental1_amd64.deb` |

For a **first installation**, run these commands as your normal user. The first downloads Desktop **2.160.1233.0** and its dependencies. The second opens it.

```bash
pbi-linux install
pbi-linux open
```

**Already using 0.1.0-21 or earlier?** Revision 22 uses a new installation format. Close Desktop, move any reports out of the managed installation and back them up. After updating the package, run `pbi-linux reinstall`. This replaces the Windows drive, sign-ins and settings. [Clean reinstall steps](docs/user/updates.md#switch-versions-or-start-fresh)

## Everyday commands

| I want to… | Command |
| --- | --- |
| See my active Desktop and the versions I can install | `pbi-linux versions` |
| Open a report | `pbi-linux open ~/Documents/Sales.pbix` |
| Install another listed version for the first time | `pbi-linux install 2.161.732.0 --installer ~/Downloads/PBIDesktopSetup_x64.exe` |
| Update Linux compatibility fixes for my installed Desktop | `pbi-linux update` |
| Find out why Desktop will not open | `pbi-linux doctor` |
| Remove Desktop and its managed data | `pbi-linux uninstall` (asks for confirmation) |

The default Desktop downloads automatically. Other listed versions need their original Microsoft x64 installer. [Installation flow](docs/user/install.md#how-installation-works-in-010-22) · [Switch versions or remove Desktop](docs/user/updates.md)

[User guides](docs/user/README.md) · [Release history](docs/releases.md) · [Development](docs/development/README.md) · [Technical reference](docs/reference/README.md) · [Contributing](CONTRIBUTING.md)

The launcher is GPL-3.0-or-later and uses Wine and DXVK. [License](LICENSE) · [Third-party notices](LICENSES/) · [Component credits](docs/reference/patches.md)
