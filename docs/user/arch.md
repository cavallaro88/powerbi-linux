# Install on Arch Linux or Omarchy

Use an x86_64 Wayland desktop with Vulkan graphics and a working systemd user session. Allow about 9 GiB for Power BI Desktop, plus space for downloads and reports.

Download `powerbi-linux-0.1.0-22-x86_64.pkg.tar.zst` from the [0.1.0-22 beta release](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-22). In the download directory, install it with pacman.

```bash
sudo pacman -U ./powerbi-linux-0.1.0-22-x86_64.pkg.tar.zst
```

For a first installation, run the following as your normal user. If Desktop was installed with revision 21 or earlier, [back up and reinstall](updates.md#switch-versions-or-start-fresh) after updating the package.

```bash
pbi-linux install
pbi-linux open
```

On Hyprland, select **System default** in Desktop's theme menu to follow your system's color preference. If the `ntlm_auth` helper is missing, install the `samba` package with pacman.

[Choose a Desktop version](install.md#choose-a-desktop-version) · [Update or remove](updates.md) · [Troubleshooting](troubleshooting.md)
