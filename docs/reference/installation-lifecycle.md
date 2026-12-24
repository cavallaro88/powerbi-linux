# Installation and lifecycle

Install the [0.1.0-22 beta launcher](https://github.com/cavallaro88/powerbi-linux/releases/tag/v0.1.0-22) with your distribution's package manager. Packages are available for Fedora 44 and 45, Arch Linux and Omarchy, and experimental Debian 13 and Ubuntu 24.04/26.04. The runtime needs x86_64, a native Wayland desktop, Vulkan and a systemd user session.

## Required inputs

- Project runtime archive and its SHA-256, produced together by `runtime/build.py`.
- Official Power BI Desktop x64 installer for a supported version. Run `pbi-linux versions` to see the automatic download and the versions accepted with `--installer`. The launcher identifies the file automatically. [Installation guide](../user/install.md)
- Microsoft fixed WebView2 x64 **154.0.4258.62 CAB**, automatically downloaded using the official URL and checksum in the lock. Use `--webview-runtime` to supply the same CAB offline. No Evergreen installer is needed as a project setup input.
- .NET 4.0 prerequisite and .NET 4.8 installers, optionally passed with `--dotnet40-installer` and `--dotnet-installer`; otherwise downloaded from the official link and checked against the lock.

Download Microsoft installers from Microsoft. Consult their terms before using `--accept-license`, which acknowledges local installation and compatibility modifications. These tools do not bypass account, service or subscription requirements.

## Manual setup

The launcher downloads the default Desktop and runtime automatically. Use the
following options when you have the original installer or built the runtime
yourself. The [build catalog](../../src/pbi_linux/builds.py) records the
accepted installer hashes. Microsoft may offer a newer version on its
[download page](https://www.microsoft.com/pt-br/download/details.aspx?id=58494).

```bash
pbi-linux install \
  --runtime '/path/to/powerbi-linux-runtime-VERSION-x86_64.tar.xz' \
  --runtime-sha256 'SHA256_FROM_THE_MATCHING_BUILD' \
  --installer '/path/to/PBIDesktopSetup_x64.exe' \
  --accept-license
```

Replace the paths and checksum with the actual built/published files. Read the
[licensing notes](legal.md) and Microsoft terms before using `--accept-license`.
Local prerequisite flags do not create a fully offline mode: other pinned
components still need network access or a complete verified download cache.

## State

| Location | Contents |
|---|---|
| `$XDG_DATA_HOME/powerbi-linux` | Runtimes, managed profile and installation record (`active.json`, schema 2) |
| `$XDG_CONFIG_HOME/powerbi-linux` | Settings and previous desktop associations |
| `$XDG_CACHE_HOME/powerbi-linux` | Verified downloads and derived PE backing |
| `$XDG_STATE_HOME/powerbi-linux` | Setup, maintenance and session logs; incomplete-maintenance marker |
| `$XDG_RUNTIME_DIR/powerbi-linux` | Session socket and maintenance lock |

Defaults follow the standard `~/.local/share`, `~/.config`, `~/.cache` and `~/.local/state` locations. State directories and socket are private to the user. Power BI is not a sandbox: Wine can access files available to the user.

The default installation retains `powerbi-linux-session.service` and the session
directory above. Separate XDG data directories use an installation-derived suffix
for their service, socket and locks.

The profile occupies approximately 9 GiB, before the runtime, verified downloads, derived cache and your reports. Repair/update does not copy the complete prefix or retain a previous generation. Downloads, new versioned runtimes and ordinary extraction/cache still need free space. Check the filesystem containing your XDG directories before maintenance. A small package download does not represent the size of the installed Microsoft application.

## Maintenance

Close all managed windows before maintenance. Setup can resume an interrupted stage using the same inputs. Repair and runtime update modify the active prefix **in place**, without temporary full-prefix copies, retained snapshots or automatic rollback. A warning is printed before mutation. Back up important files yourself: failure or interruption may leave the installation partially modified and require repair, reinstallation or restoration of your own backup.

Before mutation, a private `maintenance.json` marker is written under the state
directory. It remains after a failure or abrupt process exit; launch is blocked
and doctor reports incomplete maintenance. Repeat the verified update or run
repair. Successful maintenance or a completed fresh reinstall clears the marker. Activation metadata is
updated after the work completes, but an unchanged pointer is **not** evidence
that the in-place files are unchanged. Checksums, recipe guards, locks and idle
checks remain enforced.

The new launcher requires a clean installation when moving from the earlier
installation format. Copy complete projects and any files in the installation
folders to a safe location. Run `pbi-linux reinstall` to replace the installation.
For subsequent updates in the same format, use `pbi-linux update`.
See the [user guide](../user/updates.md).

```bash
pbi-linux repair
pbi-linux update --runtime runtime.tar.xz --runtime-sha256 '<checksum>'
```

`update` updates the **project runtime** and provisions the fixed WebView2 recipe recorded by that runtime. It does not upgrade Power BI Desktop or .NET; those require a separately validated installation recipe. Wine Gecko x86/x64 is also downloaded from WineHQ with hashes pinned from the Wine source. The project never schedules automatic updates. The fixed WebView2 package is selected by a per-prefix `BrowserExecutableFolder` policy and checked against the activated runtime manifest. An Evergreen copy or Microsoft updater created by another installer does not select a different browser for this application.

`reinstall` deletes the managed profiles, settings, logs and derived caches.
The verified download cache can be reused. To change Desktop version, supply
an original installer stored outside the installation folders. An interrupted
installation can be resumed with `install` and the same inputs.

`pbi-linux uninstall` asks for confirmation before deleting user integration,
profiles, settings, runtimes, cached downloads and logs. Reports stored in these
directories are deleted too. Remove the Linux launcher package separately using
the distribution's package manager.

Resource settings, optional database providers and sign-in are managed separately. [Resources](../user/resources.md) · [Connectors](../user/connectors.md) · [Sign-in](../user/sign-in.md)
