# Installation and lifecycle

The tested target is Fedora 44 x86_64 on native Wayland; [Ubuntu/Debian DEBs](../user/debian-ubuntu.md) and the [Arch source package](../user/arch.md) are experimental. Install the RPM with DNF, the DEB with APT or the Arch package with pacman so dependencies are resolved. `samba-winbind-clients` on Fedora, `winbind` on Debian/Ubuntu and `samba` on Arch supply the local SSPI/NTLM helper; a Winbind daemon is not needed. Install the appropriate Vulkan driver for your GPU separately.

The runtime is built against glibc 2.39 in an Ubuntu build container to provide a conservative ABI baseline. This build choice alone does not certify Ubuntu compatibility.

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
for their service, socket and locks. Native QA keeps the actual desktop
`XDG_RUNTIME_DIR` so Wayland and systemd IPC remain reachable.

The validated profile occupies approximately 9 GiB, before the runtime, verified downloads, derived cache and your reports. Repair/update does not copy the complete prefix or retain a previous generation. Downloads, new versioned runtimes and ordinary extraction/cache still need free space. Check the filesystem containing your XDG directories before maintenance. A small package download does not represent the size of the installed Microsoft application.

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

RPM 0.1.0-2 defaults to no project RAM/swap limits or CPU quota, automatic WebView2 heap and standard browser settings. `pbi-linux profile` shows the policy; `pbi-linux profile unlimited` resets it. Optional flags include `--memory-max`, `--swap-max`, `--cpu-quota`, `--webview-heap`, `--renderer-process-limit` and `--browser-mode`. The older `normal` (6G/2G) and `large` (10G/4G) profiles remain explicit economy presets. Changes apply to the next session after closing all windows. Read [resource settings](../user/resources.md) for examples.

Setup/repair with RPM 6 enables **Use my default web browser** for authentication.
For an existing profile, enable it under **File → Options and settings → Options
→ Global → Security → Authentication Browser**, then restart Desktop. A repair
is unnecessary merely to change this preference. The email patch check
in doctor does not certify browser selection or a signed-in account. See
[sign-in](../user/sign-in.md) for the tested scope.

Database providers are optional and separate from Microsoft account sign-in.
For MySQL, close Desktop and use `pbi-linux connector install mysql --accept-license`
after reading the [connector instructions and licenses](../user/connectors.md). Status and
doctor verify the managed files. RPM 7 includes this CLI and the source-list
layout correction. An existing external provider is detected and not overwritten.

RPM 7 setup/repair also disables Desktop's update notifications using Microsoft's
documented option. An RPM-only upgrade does not change that existing profile
setting. See [update policy](../user/updates.md); the current runtime update command does
not update Desktop. A separate desktop notification announces newer recommended launcher releases.

RPM 11 adds the [cached-model recipe](model-cache.md) and [original local app
icon](app-icon.md). Its `cache-restore` doctor check distinguishes an older profile
from an updated one. An RPM upgrade updates CLI/source recipes, not existing
Windows assemblies. Profiles already updated by validated local maintenance do
not need another repair; the original icon refreshes on the next managed launch.
