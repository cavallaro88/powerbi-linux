# Troubleshooting

Start with `pbi-linux doctor`. The failed check usually names the missing dependency or file. Use `pbi-linux versions` to see the active Desktop version and `pbi-linux --version` for the launcher.

| What you see | What to do |
| --- | --- |
| No Wayland socket | Run Desktop from a Wayland graphical session. X11 sessions cannot launch it. |
| Missing `ntlm_auth` | Install `samba-winbind-clients` with DNF, `winbind` with APT, or `samba` with pacman. |
| Unsupported Desktop installer | Choose a version shown by `pbi-linux versions`. Use its original Microsoft x64 installer or let the launcher download the default. [Installation](install.md#choose-a-desktop-version) |
| Incompatible installation format | Back up your reports and [reinstall Desktop](updates.md#switch-versions-or-start-fresh). |
| Desktop is stuck | Try closing its windows normally. `pbi-linux stop` force-quits the managed session and loses unsaved changes. Preserve any needed AutoRecovery files first. |
| Maintenance is blocked | Close every Power BI window and let the session finish. If the update was interrupted, repeat `pbi-linux update` or run `pbi-linux repair`. |
| Stale cache, WebView2 mismatch or broken dialogs | Close Desktop and run `pbi-linux repair`. If the runtime files themselves are damaged, run `pbi-linux update`. |
| Invalid resource settings | Run `pbi-linux profile unlimited` to reset the settings, then reopen Desktop. [Resource settings](resources.md) |
| Sign-in stops after entering an email address | Enable your [default system browser](sign-in.md) for authentication and restart Desktop. |
| A CSV opens the OneLake sign-in screen | Open a blank report and choose **Home → Get data → Text/CSV**. |
| Missing MySQL provider or `Invalid handle` | Check `pbi-linux connector status mysql` and the credential type of the affected source. [MySQL](connectors.md#mysql) |
| A PBIP project fails with an Analysis Services error | Keep the complete project and its `.pbi/cache.abf`. Check `cache-restore` in doctor before making changes. [Model cache recovery](../reference/model-cache.md) |

For window or input problems, record which dialog, action and display arrangement triggers the issue. [Hyprland](../reference/hyprland.md) · [PaperWM](../reference/paperwm.md) · [Options dialog](../reference/options-dialog.md) · [Permissions dialogs](../reference/permissions-wayland.md)

## Report a problem

Include the exact message, your distribution and Desktop version, and steps to reproduce the issue. `pbi-linux doctor --json` produces a report you can inspect before sharing. The default log directory is `~/.local/state/powerbi-linux`, or `$XDG_STATE_HOME/powerbi-linux` if configured.

Remove user names, document paths, server addresses, tokens and customer data. Use a small sample report when possible. [Open an issue](https://github.com/cavallaro88/powerbi-linux/issues/new/choose)
