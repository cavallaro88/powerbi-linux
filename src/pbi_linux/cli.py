# SPDX-License-Identifier: GPL-3.0-or-later
import argparse
import ctypes
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from . import __version__, assets, autorecovery, builds, dialog_serializers, options_show, launch, provision, resources, legacy_html, signin, connectors, patches, text_pickers, tooltips, onboarding, platforms, release_notice
from .common import Error, Paths, busy, read_json, check_digest, checksum, atomic_json, digest


def doctor(paths):
    checks = []
    components = {}
    def add(name, ok, detail):
        checks.append({'name':name, 'ok':bool(ok), 'detail':detail})
    add('distribution', *platforms.status())
    add('maintenance', not paths.maintenance.exists(),
        'No incomplete maintenance' if not paths.maintenance.exists() else
        'Maintenance did not finish. Run pbi-linux repair or pbi-linux reinstall.')
    add('architecture', os.uname().machine == 'x86_64', os.uname().machine)
    display = os.environ.get('WAYLAND_DISPLAY', '')
    socket = Path(display) if display.startswith('/') else Path(os.environ.get('XDG_RUNTIME_DIR', '/nonexistent'))/display
    add('wayland', display and socket.is_socket(), 'Native Wayland session required')
    for tool in ('systemd-run','ntlm_auth','cabextract'):
        add(tool, shutil.which(tool), tool + ' must be installed')
    for library in ('libvulkan.so.1','libodbc.so.2'):
        try:
            ctypes.CDLL(library)
            add(library,True,'Host library is available')
        except OSError:
            add(library,False,'Install the project package with DNF, APT or pacman to resolve dependencies')
    try:
        bus = subprocess.run(['systemctl','--user','show-environment'], capture_output=True, timeout=5).returncode == 0
    except (OSError, subprocess.SubprocessError):
        bus = False  # No systemctl, or a user manager that does not answer.
    add('user-service-manager', bus, 'A working systemd user session is required')
    add('installation', paths.active.exists(), 'Desktop installation found' if paths.active.exists() else 'Run pbi-linux install')
    if paths.active.exists():
        try:
            installed = provision.active(paths)
            manifest = assets.verify_runtime(installed['runtime'])
            components = {'runtime': manifest.get('version', 'unknown'),
                          'powerbi': installed['powerbi_version']}
            build = builds.get(components['powerbi'])
            for name in ('wine','dxvk'):
                components[name] = manifest.get('sources',{}).get(name,{})
            components['memory'] = provision.settings(paths)
            try:
                connector = connectors.status(installed['prefix'])
                components['connectors'] = [connector]
                add('connectors', connector['state'] != 'installed' or connector['verified'], connector['detail'])
            except (Error, OSError, KeyError, ValueError) as exc:
                add('connectors', False, str(exc))
            for name, sha in installed['patches'].items():
                check_digest(Path(installed['prefix'])/provision.BIN/name, sha)
            add('integrity', True, 'Runtime and installed patches verified')
            try:
                source = provision.verified_webview(Path(installed['prefix']),Path(installed['runtime']))
                components['webview2'] = source.parent.name
                add('webview2', True, 'Fixed WebView2 runtime verified')
                cache = provision.pe_cache.status(source, paths.cache/'pe'/Path(installed['prefix']).name)
                add('pe-cache', cache != 'stale', {
                    'current': 'PE cache verified',
                    'moved': 'PE cache verified; the next open renames it to the moved WebView2 file',
                    'stale': 'PE cache is stale; close Desktop and run pbi-linux repair'}[cache])
            except (Error, OSError) as exc:
                add('webview2', False, str(exc) + '; close Desktop and run pbi-linux repair')
            try:
                missing = legacy_html.missing_registrations(installed['prefix'])
                issues = []
                if missing:
                    issues.append('Missing registry entries: ' + ', '.join(missing))
                if installed['patches'].get('Microsoft.Mashup.Client.UI.dll') != patches.ui_patched_hash(components['powerbi']):
                    issues.append('Legacy HTML assembly patch is missing or outdated')
                add('legacy-html', not issues,
                    '; '.join(issues) + '; close Desktop and run pbi-linux repair' if issues else
                    'Wine HTML registrations, credential dialog, source list, permissions serializer and Options layout/selection/native resize patches are present')
            except (Error, OSError, ValueError) as exc:
                add('legacy-html', False, str(exc))
            assembly = Path(installed['prefix']) / provision.BIN / 'Microsoft.PowerBI.Client.Windows.dll'
            try:
                patched = signin.resource_hash(assembly.read_bytes()) == signin.RESOURCE_PATCHED_SHA256
                add('sign-in-dialog', patched,
                    'Email dialog serializer patch is present' if patched else
                    'Email dialog serializer is outdated; close Desktop and run pbi-linux repair')
            except (Error, OSError, ValueError) as exc:
                add('sign-in-dialog', False, str(exc))
            try:
                cache_patched = patches.CACHE_COMPAT in installed['patches'] and b'PowerBICacheCompatibility' in assembly.read_bytes()
                add('cache-restore', cache_patched,
                    'Linguistic JSON normalization is present' if cache_patched else
                    'Cache compatibility patch is missing; close Desktop and run repair')
                frame_patched = patches.WINDOW_FRAME in installed['patches'] and b'PowerBIWindowFrame' in assembly.read_bytes()
                add('window-frame', frame_patched,
                    'Custom client frame and transparent resize zones are present' if frame_patched else
                    'Window frame correction is missing; close Desktop and run repair')
                manager_configured = patches.DESKTOP_CONFIG in installed['patches']
                if build.config_sha256:
                    add('desktop-instances', manager_configured,
                        'A Desktop started by Desktop loads the compatibility manager' if manager_configured else
                        'A Desktop started by Desktop (another report, a restart) crashes; close Desktop and run repair')
                elif manager_configured:
                    add('desktop-instances', False, 'PBIDesktop.exe.config of ' + components['powerbi'] +
                        ' was changed without a verified original; close Desktop and run repair')
            except (Error, OSError, ValueError) as exc:
                # Keep the names a successful run reports, so JSON readers find them.
                names = ['cache-restore', 'window-frame']
                if build.config_sha256 or patches.DESKTOP_CONFIG in installed['patches']:
                    names.append('desktop-instances')
                for name in names:
                    if not any(check['name'] == name for check in checks):
                        add(name, False, str(exc))
            if build.dialogs_verified:
                ui = Path(installed['prefix']) / provision.BIN / 'Microsoft.Mashup.Client.UI.dll'
                try:
                    serializers = dialog_serializers.patched(ui.read_bytes())
                    add('dialog-serializers', serializers,
                        'Legacy dialogs serialize their view model without the .NET host' if serializers else
                        'OK does nothing in Options, Export template and other legacy dialogs; '
                        'close Desktop and run pbi-linux repair')
                except (Error, OSError) as exc:
                    add('dialog-serializers', False, str(exc))
                try:
                    shown = options_show.patched(ui.read_bytes())
                    add('options-dialog', shown,
                        'The Options dialog fades in when its page is ready' if shown else
                        'Options opens as an empty frame; close Desktop and run pbi-linux repair')
                except (Error, OSError) as exc:
                    add('options-dialog', False, str(exc))
                try:
                    assembly = Path(installed['prefix']) / provision.BIN / 'Microsoft.PowerBI.Client.Windows.dll'
                    recovery = autorecovery.resource_hash(assembly.read_bytes()) == autorecovery.RESOURCE_PATCHED_SHA256
                    add('auto-recovery-dialog', recovery,
                        'Auto recovery dialog serializer patch is present' if recovery else
                        'OK in the Auto recovery dialog does nothing, so Desktop cannot close; '
                        'close Desktop and run pbi-linux repair')
                except (Error, OSError) as exc:
                    add('auto-recovery-dialog', False, str(exc))
            try:
                picker_patched = (installed['patches'].get(text_pickers.DOCUMENT) == tooltips.PATCHED_SHA256
                                  and digest(Path(installed['prefix']) / provision.BIN / text_pickers.DOCUMENT)
                                  == tooltips.PATCHED_SHA256)
                add('text-pickers', picker_patched,
                    'In-page font and size selectors are present' if picker_patched else
                    'Text picker correction is missing; close Desktop and run repair')
                add('tooltips', picker_patched,
                    'In-page HTML/SVG title tooltips are present; rich data tooltips retain original handlers' if picker_patched else
                    'Tooltip correction is missing; close Desktop and run repair')
            except (Error, OSError, ValueError) as exc:
                add('text-pickers', False, str(exc))
                add('tooltips', False, str(exc))
        except (Error, OSError, KeyError, AttributeError, TypeError, ValueError) as exc:
            add('integrity', False, str(exc))
    return {'schema':1, 'version':__version__, 'ok':all(c['ok'] for c in checks), 'checks':checks, 'components':components,
            'limitations':['Cloud publishing, real-server TLS and untested connector operations are not certified',
                           'The general OneLake source chooser has not been revalidated after browser sign-in; direct Text/CSV passed',
                           'Synthetic model validation does not certify every enterprise report or connector']}


def parser():
    p = argparse.ArgumentParser(prog='pbi-linux', description='Community Power BI compatibility tools for Linux')
    p.add_argument('--version', action='version', version=__version__, help='Show the launcher version and exit')
    sub = p.add_subparsers(dest='command', metavar='COMMAND', required=True)
    sub.add_parser('versions', help='List supported Power BI Desktop versions and show the installed one')
    install = sub.add_parser('install', help='Install Power BI Desktop for this user')
    reinstall = sub.add_parser('reinstall', help='Erase this user’s Power BI installation and install a fresh copy')
    reinstall.add_argument('--yes', action='store_true', help='Confirm deletion of the installation and settings')
    for command in (install, reinstall):
        command.add_argument('desktop_version', nargs='?', metavar='VERSION', help='Desktop version from pbi-linux versions')
        command.add_argument('--installer', metavar='FILE', help='Use your Microsoft installer for a listed Desktop version')
        command.add_argument('--accept-license', action='store_true', help='Accept the installation terms without a prompt')
        command.add_argument('--make-default', action='store_true', help='Open report files with Power BI by default')
        offline = command.add_argument_group('custom runtime and offline files')
        offline.add_argument('--runtime', help='Local runtime archive (requires --runtime-sha256)')
        offline.add_argument('--runtime-sha256', type=checksum, help='SHA-256 of the supplied runtime archive')
        offline.add_argument('--webview-runtime', help='Local WebView2 CAB for this release')
        offline.add_argument('--dotnet-installer')
        offline.add_argument('--dotnet40-installer')
    opening = sub.add_parser('open', help='Open a report or an empty Desktop window')
    opening.add_argument('file', nargs='?')
    opening.add_argument('--diagnostics', action='store_true', help='Opt in to local CDP for a disposable developer test session; any local program can then control Desktop')
    opening.add_argument('--desktop', action='store_true', help=argparse.SUPPRESS)
    stopping = sub.add_parser('stop', help='Force Power BI to quit when it is stuck; unsaved changes are lost')
    stopping.add_argument('--desktop', action='store_true', help=argparse.SUPPRESS)
    diagnosis = sub.add_parser('doctor', help='Check prerequisites and installation integrity')
    diagnosis.add_argument('--json', action='store_true')
    sub.add_parser('repair', help='Reapply fixes to the installed Desktop')
    connector = sub.add_parser('connector', help='Install or inspect optional original database providers')
    connector.add_argument('operation', choices=('status', 'install'))
    connector.add_argument('name', choices=('mysql',))
    connector.add_argument('--accept-license', action='store_true')
    profile=sub.add_parser('profile',help='Show or set optional resource limits for the next session')
    profile.add_argument('name',nargs='?',choices=('unlimited','normal','large'))
    def option_type(parse):
        def check(value):
            try:
                return parse(value)
            except Error as exc:
                raise argparse.ArgumentTypeError(str(exc)) from exc
        return check
    profile.add_argument('--memory-max',type=option_type(resources.memory_limit),help='RAM limit: unlimited (default), 6G, 1024M, etc.')
    profile.add_argument('--swap-max',type=option_type(lambda v:resources.memory_limit(v,swap=True)),help='Swap limit: unlimited (default), 2G, or 0 to disable swap')
    profile.add_argument('--cpu-quota',type=option_type(resources.cpu_limit),help='CPU quota: unlimited (default); 100%% equals one logical CPU')
    profile.add_argument('--webview-heap',dest='webview_heap_mb',type=option_type(resources.heap_limit),help='V8 old-space cap: auto (default) or 128–8192 MiB')
    profile.add_argument('--renderer-process-limit',type=option_type(resources.renderer_limit),help='auto (default) or 1–128 renderer processes')
    profile.add_argument('--browser-mode',choices=('standard','economy'),help='standard (default) or opt-in economy browser flags')
    update = sub.add_parser('update', help='Update Linux support for the installed Desktop version')
    update.add_argument('--runtime', help='Runtime archive (defaults to the published release)')
    update.add_argument('--runtime-sha256', type=checksum, help='SHA-256 of the runtime archive (required with --runtime)')
    update.add_argument('--published', action='store_true',
                        help='Install the published runtime even over a newer or locally built one')
    uninstall = sub.add_parser('uninstall', help='Remove Power BI Desktop and its settings for this user')
    uninstall.add_argument('--yes', action='store_true', help='Confirm deletion without a prompt')
    session = sub.add_parser('_session')
    session.add_argument('--diagnostics', action='store_true')
    return p


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        paths = Paths()
        if args.command == 'versions':
            onboarding.show_versions(paths)
        elif args.command in ('install', 'reinstall'):
            provision.setup(paths, onboarding.prepare(paths, args))
        elif args.command == 'open':
            if args.diagnostics:
                print('WARNING: diagnostics open an unauthenticated DevTools port on this computer. '
                      'Any program running here can control Desktop and read what it shows until the '
                      'session ends. Use it only for disposable test reports.', file=sys.stderr)
            launch.open_file(paths, args.file, diagnostics=args.diagnostics)
            release_notice.schedule(paths)
        elif args.command == 'stop':
            launch.stop(paths)
            print('Power BI has quit.')
        elif args.command == 'doctor':
            result = doctor(paths)
            if args.json:
                print(json.dumps(result, indent=2))
            else:
                for check in result['checks']:
                    print(('OK   ' if check['ok'] else 'FAIL ') + check['name'] + ': ' + check['detail'])
            return 0 if result['ok'] else 1
        elif args.command == 'connector':
            if args.operation == 'install':
                result = connectors.install(paths, accept_license=args.accept_license)
            else:
                result = connectors.status(provision.active(paths)['prefix'])
            print(json.dumps(result, indent=2))
        elif args.command in ('repair','update'):
            if args.command == 'update':
                onboarding.update_inputs(paths, args)
            provision.maintain(paths, args)
        elif args.command == 'profile':
            changes={key:getattr(args,key) for key in ('memory_max','swap_max','cpu_quota',
                     'webview_heap_mb','renderer_process_limit','browser_mode') if getattr(args,key) is not None}
            if args.name is None and not changes:
                print(json.dumps(provision.settings(paths),indent=2))
                return 0
            with paths.lock():
                try:
                    config=provision.settings(paths)
                except Error:
                    # A preset replaces a damaged file; a single change needs the rest of it.
                    if args.name is None:
                        raise
                    config=dict(resources.DEFAULTS)
                if args.name is not None:
                    config.update(resources.preset(args.name))
                config.update(changes)
                if changes:
                    config['memory_profile']='custom'
                atomic_json(paths.settings,resources.validate(config))
            print('Resource profile '+config['memory_profile']+' selected. Close all Power BI windows and reopen to apply it.')
        elif args.command == 'uninstall':
            with paths.lock():
                provision.idle(paths)
                provision.confirm_removal('uninstall', args.yes)
                provision.clear_installation(paths)
            print('Power BI Desktop was uninstalled for this user.')
        elif args.command == '_session':
            launch.broker(paths, diagnostics=args.diagnostics)
    except KeyboardInterrupt:
        if args.command in ('install', 'reinstall'):
            message = 'Installation interrupted. Run pbi-linux install again with the same inputs to resume completed stages.'
        elif args.command in ('repair', 'update'):
            message = 'Maintenance interrupted. Run pbi-linux repair or pbi-linux reinstall.'
        else:
            message = 'Operation interrupted.'
        print('pbi-linux: ' + message, file=sys.stderr)
        return 130
    except (Error, OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        message = str(exc)
        print('pbi-linux: ' + message, file=sys.stderr)
        if getattr(args, 'desktop', False) and shutil.which('zenity'):
            subprocess.run(['zenity','--error','--no-markup','--title=Power BI Desktop','--text='+message], capture_output=True)
        return 1
    return 0
