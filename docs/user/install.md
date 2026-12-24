# Install Power BI Desktop on Fedora

Use Fedora 44 x86_64 with a Wayland desktop, a working systemd user session and a Vulkan graphics driver. Allow about 9 GiB for Desktop, plus space for downloads, compatibility components and reports. Wine and Desktop run with your user's file access. Keep backups and try a copy of your project first. [Known issues](known-issues.md)

For other distributions, follow the [Ubuntu and Debian](debian-ubuntu.md) or [Arch Linux and Omarchy](arch.md) guide.

## Install the launcher

Download the binary `.noarch.rpm` from the [0.1.0-21 beta release](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-21). From your download directory, run:

```bash
sudo dnf install ./powerbi-linux-0.1.0-21.fc44.noarch.rpm
```

DNF installs the Linux launcher and its system dependencies. Run the remaining commands as your normal user.

## Install and open Desktop

```bash
pbi-linux setup
pbi-linux open
```

Setup asks you to accept the terms, then downloads Desktop **2.160.1233.0**, Wine runtime **0.1.8-beta.1**, .NET and WebView2. Some installers run quietly for several minutes. If setup is interrupted, repeat it with the same inputs to resume.

You can also open **Power BI Desktop (Wine)** from the application menu or select **Open With** on a PBIX, PBIP or PBIR file. To make the launcher your default for these files, add `--make-default` during setup.

## Choose a Desktop version

The source checkout adds commands to list versions and change the active installation. With the package dependencies installed, run the following **from the root of the checkout**:

```bash
export PATH="$PWD/packaging:$PATH"
pbi-linux versions
```

Use this terminal to run the checkout launcher, including `pbi-linux open` to launch reports. If you have an installation from an earlier release, follow the [clean reinstall steps](updates.md#switch-versions-or-start-fresh) before opening Desktop with this launcher.

The list shows the active Desktop, the default download and the versions that need a local Microsoft x64 installer. Only one Desktop is active per installation. The source checkout also accepts **2.161.732.0** with a local installer. The published 0.1.0-21 RPM and DEB default to **2.160.1233.0**.

For a first installation of a listed version, point the launcher to the original installer you downloaded from Microsoft:

```bash
pbi-linux install 2.161.732.0 --installer ~/Downloads/PBIDesktopSetup_x64.exe
```

The launcher checks that the file matches the requested version. You can omit the version number to let the launcher recognize the file automatically. An unlisted installer needs support in a newer launcher. If Desktop is already installed, follow [Switch versions or start fresh](updates.md#switch-versions-or-start-fresh).

The published launcher accepts `pbi-linux setup --installer FILE` for the versions supported by that release. `pbi-linux --version` displays the Linux launcher's own version. With release 0.1.0-21, the installed Desktop version appears under `components.powerbi` in `pbi-linux doctor --json`.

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

Run `pbi-linux install --help` in the checkout, or `pbi-linux setup --help` with the published 0.1.0-21 launcher, for offline installers and unattended license acceptance. For custom runtimes, local archives and their verification, see the [manual setup guide](../reference/installation-lifecycle.md#manual-setup). For launcher packages built from source, see [Build](../development/build.md).
