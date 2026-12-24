# Install on Ubuntu or Debian

The DEB is experimental on **Ubuntu 24.04, Ubuntu 26.04 and Debian 13**. Use an amd64 computer with Wayland, Vulkan graphics and a working systemd user session. Allow about 9 GiB for Desktop, plus space for dependencies, downloads and reports.

Download `powerbi-linux_0.1.0-22.experimental1_amd64.deb` from the [0.1.0-22 beta release](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-22). From the download directory, install it with APT.

```bash
sudo apt update
sudo apt install ./powerbi-linux_0.1.0-22.experimental1_amd64.deb
```

For a first installation, run these commands as your normal user. If you're upgrading from revision 21 or earlier, [back up and reinstall](updates.md#switch-versions-or-start-fresh) after updating the package.

```bash
pbi-linux install
pbi-linux open
```

[Choose a Desktop version](install.md#choose-a-desktop-version) · [Update or remove](updates.md) · [Troubleshooting](troubleshooting.md)
