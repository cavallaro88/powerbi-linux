# Install Power BI Desktop on Fedora

Use Fedora 44 or 45 on x86_64 with a Wayland desktop, a working systemd user session and a Vulkan graphics driver. Allow about 9 GiB for Desktop, plus space for downloads, compatibility components and reports. Wine and Desktop run with your user's file access. Keep backups and try a copy of your project first. [Known issues](known-issues.md)

For other distributions, follow the [Ubuntu and Debian](debian-ubuntu.md) or [Arch Linux and Omarchy](arch.md) guide.

## Install the launcher

Download the binary RPM for your Fedora version from the [0.1.0-22 beta release](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-22). From the download directory, run the matching command.

| Fedora | Command |
| --- | --- |
| 44 | `sudo dnf install ./powerbi-linux-0.1.0-22.fc44.noarch.rpm` |
| 45 | `sudo dnf install ./powerbi-linux-0.1.0-22.fc45.noarch.rpm` |

Run all remaining commands as your normal user. If you already use Desktop from revision 21 or earlier, [back up your projects and reinstall](updates.md#switch-versions-or-start-fresh).

## Install and open Desktop

```bash
pbi-linux install
pbi-linux open
```

Setup asks you to accept the terms, then downloads Desktop **2.160.1233.0**, Wine runtime **0.1.8-beta.1**, .NET and WebView2. Some installers run quietly for several minutes. If setup is interrupted, repeat it with the same inputs to resume.

You can also open **Power BI Desktop (Wine)** from the application menu or select **Open With** on a PBIX, PBIP or PBIR file. To make the launcher your default for these files, add `--make-default` during setup.

## Choose a Desktop version

Run `pbi-linux versions` to see the active Desktop version, the default download and the versions you can install from a local Microsoft x64 installer. You can use one active Desktop version at a time.

For a first installation of a listed version, point the launcher to the original installer you downloaded from Microsoft:

```bash
pbi-linux install 2.161.732.0 --installer ~/Downloads/PBIDesktopSetup_x64.exe
```

The launcher checks that the file matches the requested version. You can omit the version number to let the launcher recognize the file automatically. An unlisted installer needs support in a newer launcher. If Desktop is already installed, follow [Switch versions or start fresh](updates.md#switch-versions-or-start-fresh).

`pbi-linux --version` shows the Linux launcher's own version. The install command was named `setup` in revision 21 and earlier.

## How installation works in 0.1.0-22

With the launcher and system dependencies installed, run the following commands as your normal user.

```mermaid
flowchart TD
    A{"Is Desktop already installed?"}
    A -->|No| B["pbi-linux install"]
    A -->|Yes, replace it| C["Back up reports, close Desktop, run pbi-linux reinstall"]
    B --> D{"Which Desktop version?"}
    C --> D
    D -->|Default| E["Use the Microsoft download"]
    D -->|Other supported version| F["Supply its Microsoft .exe with --installer"]
    E --> G["Accept the terms. The launcher obtains and verifies the required files."]
    F --> G
    G --> H{"Reinstalling?"}
    H -->|Yes| I["Confirm deletion of the existing installation"]
    H -->|No| J["Install Desktop and its Linux support"]
    I --> J
    J --> K["Open Power BI Desktop from the app menu or run pbi-linux open"]
```

For unattended installation, `--accept-license` records your acceptance for that run. A clean reinstall also requires separate confirmation to erase the old installation (`--yes` for unattended use).

Successful installation registers **Power BI Desktop (Wine)** in the application menu. Add `--make-default` to `install` or `reinstall` to ask the desktop environment to open PBIX, PBIP and PBIR files with it. You can also change the association later in your file manager. Placing an icon on the desktop or pinning it to a dock is a separate desktop preference.

## More installation options

Run `pbi-linux install --help` for local installers and unattended installation. For custom runtimes and local archives, see the [manual setup guide](../reference/installation-lifecycle.md#manual-setup).
