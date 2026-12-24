# Experimental package: Arch Linux and Omarchy

> [!WARNING]
> **Experimental, not certified support.** The recipe accepts Arch Linux and
> Omarchy on x86_64 with native Wayland, a systemd user session and an appropriate
> Vulkan driver. Arch is a rolling release: a result recorded for one package
> snapshot does not carry over to the next. Fedora 44 remains the tested baseline.
> Other Arch derivatives are not automatically accepted. Back up projects and
> start with copies. Microsoft does not support this community installation.

## What was tested

One host, on 2026-11-17: Omarchy 4.5.0 (kernel 7.2.15), Hyprland 0.56.2, two
monitors at scale 1 side by side, NVIDIA RTX 3060 (driver 615.78.08) with Intel
Iris Xe (Mesa 26.2.5), Python 3.14.8. Power BI Desktop 2.159.1231.0 installed,
opened a synthetic PBIP, refreshed through the UI, rendered the expected values
and saved. The [Hyprland reference](../reference/hyprland.md) records the scope,
the four Wine corrections this needed and what remains untested.

## Install

There is no published Arch package and no AUR entry. Build the package from a
checkout of this repository:

```bash
cd packaging/arch
makepkg -sif
```

The package version does not change with the checkout, so `-f` is needed: without
it, makepkg installs a package it built earlier instead of building the current
sources.

`makepkg` runs the unit tests, and pacman resolves the Linux dependencies
(`samba` supplies `ntlm_auth`; no Winbind daemon is needed). Installing the
package does not run Wine or download Microsoft software. Do not install a system
Wine package as a substitute for the project's managed runtime.

For a first installation, install Desktop as your normal user. If you already used an earlier launcher, close Desktop, back up your complete reports outside the installation and follow the [clean reinstall steps](updates.md#switch-versions-or-start-fresh).

```bash
pbi-linux install
```

Installation shows the selected versions, asks you to accept the terms, then downloads
and verifies Power BI, .NET and WebView2. Allow approximately 9 GiB and several
minutes; the test host took 5 minutes 38 seconds with downloads included. The
[installation guide](install.md) describes setup, exact-version checks and
recovery.

After setup, open **Power BI Desktop (Wine)** from the application menu, or:

```bash
pbi-linux open
pbi-linux open '/path/to/report.pbix'
pbi-linux doctor
```

The doctor labels the distribution experimental; a passing diagnostic does not
certify every report, connector or desktop environment. Default file
associations remain opt-in (`pbi-linux install --make-default`).

## Notes for this platform

- **Tiling.** Desktop opens as an ordinary tiled window. Tiled, floating,
  maximized and fullscreen states delivered frames on both monitors. How
  Hyprland places Desktop's own dialogs was not tested.
- **Theme.** On Hyprland, Desktop follows `org.gnome.desktop.interface
  color-scheme` (Omarchy sets it with every theme) once you select
  **System default** in Desktop's theme menu. See [theme scope](../reference/gnome-theme.md).
- **Window icon.** Hyprland 0.56.2 does not offer `xdg_toplevel_icon_manager_v1`,
  so Wine cannot set a per-window icon. The launcher icon is unaffected.
- **Log noise.** Arch's `samba` package ships no `/etc/samba/smb.conf`, so
  `ntlm_auth` prints `Can't load /etc/samba/smb.conf` into the session log. Local
  NTLM authentication still works.
- **Packet capture.** The runtime's `wpcap.so` imports `libpcap.so.0.8`; Arch
  ships `libpcap.so.1`. Desktop does not capture packets, so the package does not
  depend on libpcap.

## Update and remove

Repair and runtime update work **in place**, without copying the complete prefix
or retaining a rollback snapshot. Back up important files yourself. See the
[maintenance policy](updates.md).

After pulling new sources, rebuild the launcher with `makepkg -sif`. Within the
same installation format, close Desktop and run `pbi-linux update`. When moving
from an older installation format, use the [clean reinstall steps](updates.md).
The [update guide](updates.md#custom-runtimes-and-interrupted-updates) also covers
locally built runtimes.

To remove Desktop and all its managed files, back up your reports outside the
installation, run `pbi-linux uninstall` and confirm deletion. Then remove the
Linux launcher package:

```bash
sudo pacman -R powerbi-linux
```
