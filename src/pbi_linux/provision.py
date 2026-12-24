# SPDX-License-Identifier: GPL-3.0-or-later
"""Verified per-user provisioning and explicit in-place maintenance."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import uuid
import zipfile
from . import assets, builds, fonts as font_files, patches, pe_cache, webview, resources
from .common import Error, checksum as normalized_checksum, atomic_json, busy, check_digest, digest, read_json, run, wine_env

BIN = 'drive_c/Program Files/Microsoft Power BI Desktop/bin'
FLAGS = resources.BASE_BROWSER_FLAGS


def resource_root():
    override = os.environ.get('PBI_LINUX_RESOURCE_DIR')
    return Path(override) if override else Path(__file__).resolve().parents[2]


def settings(paths):
    return resources.load(paths)


def webview_config(runtime=None):
    if runtime is not None:
        return read_json(Path(runtime)/'runtime.json')['sources']['webview2']
    return read_json(resource_root()/'runtime/sources.lock.json')['webview2']


def verified_webview(prefix, runtime=None):
    expected=webview_config(runtime)
    directory = webview.folder(prefix, expected)
    if not directory.is_dir():
        raise Error('Fixed WebView2 runtime is not provisioned; run repair')
    return webview.verify(directory, expected)


def active(paths):
    if not paths.active.is_file():
        raise Error('Power BI is not installed. Run pbi-linux install.')
    record = read_json(paths.active)
    if not isinstance(record, dict) or record.get('schema') != 2:
        raise Error('This installation uses a different format. Back up your reports and run pbi-linux reinstall.')
    try:
        for key, folder in (('prefix', 'profiles'), ('runtime', 'runtimes')):
            path = Path(record[key])
            root = (paths.data / folder).resolve()
            if not path.is_absolute() or root not in path.resolve().parents:
                raise ValueError
        builds.get(record['powerbi_version'])
        if not isinstance(record['runtime_sha256'], str) or not isinstance(record['patches'], dict):
            raise ValueError
    except (KeyError, TypeError, ValueError):
        raise Error('Cannot read the installation details. Back up your reports and run pbi-linux reinstall.') from None
    return record


def idle(paths):
    message = ('Close all managed Power BI windows before maintenance. If Power BI is stuck, '
               'run pbi-linux stop to force it to quit (unsaved changes are lost)')
    if busy(paths):
        raise Error(message)
    # A session that is still closing stops its Wine server last; maintenance
    # started in those seconds would lose its own Wine processes.
    from .launch import wait_for_closing_session
    wait_for_closing_session(paths)
    if busy(paths):
        raise Error(message)


def install_runtime(paths, archive, checksum):
    archive = Path(archive).resolve()
    check_digest(archive, checksum)
    name = normalized_checksum(checksum)
    destination = paths.data / 'runtimes' / name
    if destination.is_dir() and not destination.is_symlink() and runtime_intact(destination):
        return destination
    pending = destination.with_name('.' + name + '-' + uuid.uuid4().hex)
    try:
        assets.extract_runtime(archive, pending)
        if destination.is_dir() and not destination.is_symlink():
            shutil.rmtree(destination)
        else:
            destination.unlink(missing_ok=True)
        os.replace(pending, destination)
    finally:
        if pending.exists():
            shutil.rmtree(pending)
    return destination


def runtime_intact(runtime):
    """True when every runtime file matches its manifest; a damaged manifest is damage too."""
    try:
        assets.verify_runtime(runtime)
        return True
    except (Error, OSError, KeyError, TypeError, AttributeError, ValueError):
        return False


def registry(wine, env, key, name, kind, value, log):
    run([wine, 'reg.exe', 'add', key, '/v', name, '/t', kind, '/d', value, '/f'], env=env, log=log)


def stop_server(runtime, env, log):
    # Stop only this managed prefix, after idle checks exclude a user session.
    subprocess.run([str(runtime/'bin/wineserver'), '-k'], env=env, capture_output=True)
    run([runtime/'bin/wineserver', '-w'], env=env, timeout=30, log=log)


def configure(prefix, runtime, paths, log):
    from . import legacy_html
    env, wine = wine_env(prefix), runtime/'bin/wine'
    env['WINEDLLOVERRIDES'] = 'winemenubuilder.exe=d;msxml3,msxml6,msxml6r=b'
    legacy_html.register(prefix, runtime, log)
    registry(wine, env, r'HKCU\Software\Wine\DllOverrides', 'winemenubuilder.exe', 'REG_SZ', '', log)
    registry(wine, env, r'HKCU\Software\Wine\Drivers', 'Graphics', 'REG_SZ', 'wayland', log)
    registry(wine, env, r'HKCU\Software\Wine\AppDefaults\msedgewebview2.exe', 'Version', 'REG_SZ', 'win7', log)
    # Links Desktop opens start the browser outside the session; see open-url.
    # winebrowser splits this list at commas, falls back to the next entry and
    # parses each one as a Windows command line, so a path with spaces is quoted.
    opener = Path(__file__).resolve().parent / 'open-url'
    if not any(c in str(opener) for c in ',"'):
        registry(wine, env, r'HKCU\Software\Wine\WineBrowser', 'Browsers', 'REG_SZ',
                 '"' + str(opener) + '",xdg-open', log)
    registry(wine, env, r'HKCU\Software\Microsoft\Avalon.Graphics', 'DisableHWAcceleration', 'REG_DWORD', '1', log)
    # Desktop's documented policy: validated releases are managed by this project.
    registry(wine, env, r'HKLM\Software\Microsoft\Microsoft Power BI Desktop',
             'DisableUpdateNotification', 'REG_DWORD', '1', log)
    registry(wine, env, r'HKLM\Software\Policies\Microsoft\Edge\WebView2\AdditionalBrowserArguments',
             'PBIDesktop.exe', 'REG_SZ', resources.browser_flags(settings(paths)), log)
    browser=webview_config(runtime)
    try:
        source=webview.verify(webview.folder(prefix,browser),browser)
    except (Error, OSError):
        payload=assets.download(browser['url'],browser['sha256'],paths.cache/'downloads')
        source=webview.install(prefix,payload,browser,log)
    fixed_path='C:\\powerbi-linux-webview\\'+source.parent.name
    registry(wine,env,r'HKLM\Software\Policies\Microsoft\Edge\WebView2\BrowserExecutableFolder',
             '*','REG_SZ',fixed_path,log)
    system32 = prefix/'drive_c/windows/system32'
    for file in (runtime/'dxvk').glob('*.dll'):
        shutil.copy2(file, system32/file.name)
    config = read_json(resource_root()/'runtime/sources.lock.json')
    archive = assets.download(config['selawik']['url'], config['selawik']['sha256'], paths.cache/'downloads')
    fonts = prefix/'drive_c/windows/Fonts'
    fonts.mkdir(exist_ok=True)
    shutil.copy2(resource_root()/'LICENSES/Selawik.txt', fonts/'Selawik-LICENSE.txt')
    with zipfile.ZipFile(archive) as zip_file:
        for name in zip_file.namelist():
            if name.lower().endswith('.ttf'):
                (fonts/Path(name).name).write_bytes(zip_file.read(name))
    replacements = {'Segoe UI':'Selawik', 'Segoe UI Semibold':'Selawik Semibold',
                    'Segoe UI Light':'Selawik Light', 'Segoe UI Semilight':'Selawik Semilight',
                    'Tahoma':'Selawik', 'MS Shell Dlg':'Selawik', 'MS Shell Dlg 2':'Selawik',
                    'MS Sans Serif':'Selawik', 'Microsoft Sans Serif':'Selawik',
                    # GDI. WebView2 ignores replacements for the families it asks for by name,
                    # but takes this one as its last resort.
                    'Arial':'Liberation Sans'}
    for name, face in replacements.items():
        registry(wine, env, r'HKCU\Software\Wine\Fonts\Replacements', name, 'REG_SZ', face, log)
    # A replacement only applies while its family is missing, so Desktop's own
    # Segoe UI, once registered, takes over from Selawik in GDI and DirectWrite.
    def register_font(value, target):
        registry(wine, env, font_files.FONTS_KEY, value, 'REG_SZ', target, log)
    font_files.install(prefix, register_font)
    font_files.install_metric_copies(prefix, register_font)
    font_files.sans_standard_font(prefix)
    # LOGFONTW fields: height, width, escapement, orientation, weight; byte flags; face.
    import struct
    face = 'Selawik'.encode('utf-16-le').ljust(64, b'\0')
    for name in ('MessageFont', 'StatusFont', 'CaptionFont', 'SmCaptionFont', 'MenuFont', 'IconFont'):
        raw = struct.pack('<5i8B', -12, 0, 0, 0, 400, 0, 0, 0, 1, 0, 0, 0, 0) + face
        registry(wine, env, r'HKCU\Control Panel\Desktop\WindowMetrics', name, 'REG_BINARY', raw.hex(), log)
    return patches.install(prefix, runtime, log)


def activate(paths, prefix, runtime, hashes, runtime_sha, powerbi_version):
    atomic_json(paths.active, {'schema': 2, 'prefix': str(prefix), 'runtime': str(runtime),
                              'runtime_sha256': runtime_sha, 'patches': hashes,
                              'installed_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                              'powerbi_version': powerbi_version})
    atomic_json(paths.settings, settings(paths))


def clear_installation(paths, *, keep_downloads=False):
    """Remove the installation under its maintenance lock. Keep the lock inode alive."""
    from .desktop import remove as remove_menu_entry

    roots = {paths.data, paths.cache, paths.config, paths.state}
    if any(directory.is_symlink() for directory in roots):
        raise Error('Refusing to erase a symlinked installation directory')
    keep = {paths.session}
    if keep_downloads:
        keep.add(paths.cache / 'downloads')

    def remove(path):
        if path in keep:
            return
        if path.is_symlink() or not path.is_dir():
            path.unlink(missing_ok=True)
        elif any(path in saved.parents for saved in keep):
            for child in path.iterdir():
                remove(child)
        else:
            shutil.rmtree(path)

    remove_menu_entry(paths)
    for directory in roots:
        remove(directory)


def confirm_removal(command, confirmed):
    print('This erases Power BI settings, sign-in, and files saved inside its Windows drive. '
          'Back up those files and complete report projects first.', flush=True)
    if not confirmed:
        if not sys.stdin.isatty():
            raise Error('Run ' + command + ' in a terminal, or use --yes to confirm deletion.')
        try:
            answer = input('Type ' + command + ' to erase the installation: ')
        except EOFError:
            answer = ''
        if answer.strip() != command:
            raise Error('Canceled.')


def clean_for_reinstall(paths, args):
    roots = (paths.data, paths.cache, paths.config, paths.state)
    for value in (args.installer, args.runtime, args.webview_runtime, args.dotnet_installer, args.dotnet40_installer):
        if value:
            file = Path(value).resolve()
            if any(file.is_relative_to(root.resolve()) for root in roots) and not file.is_relative_to(
                    (paths.cache / 'downloads').resolve()):
                raise Error('Copy the installer outside the Power BI installation before reinstalling: ' + str(file))
    confirm_removal('reinstall', args.yes)
    clear_installation(paths, keep_downloads=True)
    paths.create()


def setup(paths, args):
    if not args.accept_license:
        raise Error('Read docs/reference/legal.md and Microsoft installer terms; then supply --accept-license')
    config = read_json(resource_root()/'runtime/sources.lock.json')
    selected_version = getattr(args, 'powerbi_version', config['powerbi']['version'])
    if selected_version != config['powerbi']['version']:
        config['powerbi'] = builds.get(selected_version).installer()
    # Validate user-supplied files BEFORE creating an installation or running Wine.
    check_digest(args.installer, config['powerbi']['sha256'])
    browser=config['webview2']
    payload=Path(args.webview_runtime).resolve() if args.webview_runtime else assets.download(
        browser['url'],browser['sha256'],paths.cache/'downloads')
    check_digest(payload,browser['sha256'])
    dotnet = Path(args.dotnet_installer).resolve() if args.dotnet_installer else assets.download(
        config['dotnet48']['url'], config['dotnet48']['sha256'], paths.cache/'downloads')
    check_digest(dotnet, config['dotnet48']['sha256'])
    dotnet40 = Path(args.dotnet40_installer).resolve() if args.dotnet40_installer else assets.download(
        config['dotnet40']['url'], config['dotnet40']['sha256'], paths.cache/'downloads')
    check_digest(dotnet40, config['dotnet40']['sha256'])
    gecko = {arch:assets.download(config['gecko-'+arch]['url'], config['gecko-'+arch]['sha256'],
                                paths.cache/'downloads') for arch in ('x86','x86_64')}
    with paths.lock():
        idle(paths)
        if getattr(args, 'command', None) == 'reinstall':
            clean_for_reinstall(paths, args)
        elif paths.active.exists():
            raise Error('Already installed. Use pbi-linux reinstall to start over.')
        # Only the same install inputs can resume an interrupted installation.
        fingerprint = config['powerbi']['sha256'] + args.runtime_sha256 + browser['sha256']
        profiles = paths.data / 'profiles'
        generation = 'v2-' + hashlib.sha256(fingerprint.encode()).hexdigest()[:16]
        prefix = profiles / generation
        if profiles.exists() and any(path != prefix for path in profiles.iterdir()):
            raise Error('A different installation already uses this folder. Back up your reports and run pbi-linux reinstall.')
        runtime = install_runtime(paths, args.runtime, args.runtime_sha256)
        if webview_config(runtime) != browser:
            raise Error('The runtime requires a different WebView2 version. Use the runtime supplied with this launcher.')
        prefix.mkdir(parents=True, exist_ok=True, mode=0o700)
        progress = prefix/'provision.json'
        state = read_json(progress) if progress.exists() else {'stages':[]}
        log = paths.state/'setup.log'
        env = wine_env(prefix)
        wine = runtime/'bin/wine'
        inputs = prefix/'drive_c/powerbi-linux-inputs'
        inputs.mkdir(parents=True, exist_ok=True)
        for name, source, expected in [('dotnet40.exe', dotnet40, config['dotnet40']['sha256']),
                                       ('dotnet48.exe', dotnet, config['dotnet48']['sha256']),
                                       ('powerbi.exe', Path(args.installer).resolve(), config['powerbi']['sha256'])]:
            target = inputs/name
            if not target.exists() or digest(target) != expected:
                run(['cp','--reflink=auto',source,target],timeout=120)
        init_env = dict(env, WINEDLLOVERRIDES='winemenubuilder.exe=d;mscoree,mshtml=')
        net_env = dict(env, WINEDLLOVERRIDES='winemenubuilder.exe=d;fusion=b;mscoree=n;msxml3,msxml6,msxml6r=b')
        stages = [('wineboot', [wine, 'wineboot.exe', '-u'], init_env),
                  ('wayland', [wine,'reg.exe','add',r'HKCU\Software\Wine\Drivers','/v','Graphics','/d','wayland','/f'],env),
                  ('win7', [wine, 'winecfg.exe', '-v', 'win7'], env),
                  ('dotnet40', [wine, inputs/'dotnet40.exe', '/q', '/norestart'], dict(env,WINEDLLOVERRIDES='winemenubuilder.exe=d;fusion=b')),
                  ('dotnet40-install-key', [wine,'reg.exe','add',r'HKLM\Software\Microsoft\NET Framework Setup\NDP\v4\Full','/v','Install','/t','REG_DWORD','/d','1','/f'],env),
                  ('dotnet40-version-key', [wine,'reg.exe','add',r'HKLM\Software\Microsoft\NET Framework Setup\NDP\v4\Full','/v','Version','/t','REG_SZ','/d','4.0.30319','/f'],env),
                  ('mscoree', [wine,'reg.exe','add',r'HKCU\Software\Wine\DllOverrides','/v','mscoree','/d','native','/f'],env),
                  ('dotnet48', [wine, inputs/'dotnet48.exe', '/q', '/norestart'], net_env),
                  ('win10', [wine, 'winecfg.exe', '-v', 'win10'], env),
                  ('gecko-x86', [wine,'msiexec.exe','/i', 'Z:'+str(gecko['x86']).replace('/','\\'),'/qn'], env),
                  ('gecko-x86_64', [wine,'msiexec.exe','/i','Z:'+str(gecko['x86_64']).replace('/','\\'),'/qn'], env),
                  ('powerbi', [wine, inputs/'powerbi.exe', '-quiet', '-norestart', 'ACCEPT_EULA=1',
                               'DISABLE_UPDATE_NOTIFICATION=1'], env)]
        messages = {'wineboot':'Preparing your private installation...',
                    'dotnet40':'Installing Microsoft .NET prerequisites (may take several minutes without output; please wait)...',
                    'dotnet48':'Installing Microsoft .NET Framework 4.8 (may take several minutes without output; please wait)...',
                    'gecko-x86':'Preparing embedded HTML support...',
                    'powerbi':'Installing Microsoft Power BI Desktop (may take several minutes without output; please wait)...'}
        try:
            for name, command, stage_env in stages:
                if name in state['stages']:
                    continue
                if name in messages:
                    print(messages[name], flush=True)
                # Windows ERROR_SUCCESS_REBOOT_REQUIRED (3010) arrives through
                # Wine's Unix exit status as 194. Only installers may return it.
                codes=(0,194) if name in ('dotnet40','dotnet48','powerbi') else (0,)
                run(command, env=stage_env, timeout=1800, log=log, success_codes=codes)
                stop_server(runtime, env, log)
                state['stages'].append(name)
                atomic_json(progress, state)
            # Make a supplied offline CAB available to configure without copying
            # it into the prefix or downloading it again.
            downloads=paths.cache/'downloads'
            downloads.mkdir(parents=True,exist_ok=True)
            cached=downloads/browser['sha256']
            if not cached.exists():
                assets.cache_copy(payload,browser['sha256'],downloads)
            print('Preparing WebView2, fonts and compatibility fixes...', flush=True)
            hashes = configure(prefix, runtime, paths, log)
            stop_server(runtime, env, log)
            source = verified_webview(prefix,runtime)
            print('Finishing installation...', flush=True)
            pe_cache.prepare(source, paths.cache/'pe'/generation)
            # Completed setup can retain verified downloads outside the prefix;
            # installer copies are unnecessary after setup has finished.
            shutil.rmtree(inputs)
            activate(paths, prefix, runtime, hashes, args.runtime_sha256, config['powerbi']['version'])
        finally:
            stop_server(runtime, env, log)
        from .desktop import integrate
        integrate(paths, args.make_default)
        paths.maintenance.unlink(missing_ok=True)
    print('Power BI installed. Run pbi-linux open or choose Power BI Desktop (Wine) from the application menu.')


def maintain(paths, args):
    with paths.lock():
        idle(paths)
        old = active(paths)
        runtime = Path(old['runtime'])
        if args.command == 'repair' and not runtime_intact(runtime):
            raise Error('The installed runtime is damaged. Run pbi-linux update to restore it; a locally '
                        'built or newer runtime needs --runtime and --runtime-sha256 (or --published)')
        runtime_sha = old['runtime_sha256']
        if args.command == 'update':
            runtime = install_runtime(paths, args.runtime, args.runtime_sha256)
            runtime_sha = args.runtime_sha256
        prefix = Path(old['prefix'])
        settings(paths)  # A broken settings file fails here, before anything changes.
        print('Updating this installation in place. Keep a backup of your reports.', flush=True)
        log, env = paths.state/'maintenance.log', wine_env(prefix)
        state = {'schema':1, 'command':args.command, 'prefix':str(prefix),
                 'runtime':str(runtime), 'status':'running'}
        atomic_json(paths.maintenance, state)
        try:
            try:
                init_env = dict(env, WINEDLLOVERRIDES='winemenubuilder.exe=d;mscoree,mshtml=')
                run([runtime/'bin/wine', 'wineboot.exe', '-u'], env=init_env, log=log)
                hashes = configure(prefix, runtime, paths, log)
                stop_server(runtime, env, log)
                pe_cache.prepare(verified_webview(prefix,runtime), paths.cache/'pe'/prefix.name)
            finally:
                stop_server(runtime, env, log)
            activate(paths, prefix, runtime, hashes, runtime_sha, old['powerbi_version'])
        except (Exception, KeyboardInterrupt) as exc:
            atomic_json(paths.maintenance, {**state, 'status':'failed'})
            if isinstance(exc, KeyboardInterrupt):
                raise
            raise Error('In-place maintenance failed; the installation may be partially modified. '
                        'Run pbi-linux repair or pbi-linux reinstall for a clean start. ' + str(exc)) from exc
        paths.maintenance.unlink()
        # Menu entries and file associations do not change the installation, so a
        # failure here must not mark maintenance failed and block every launch.
        from .desktop import integrate
        try:
            integrate(paths)
        except (Error, OSError, subprocess.SubprocessError) as exc:
            print('WARNING: the menu entry and file associations could not be refreshed (' + str(exc) +
                  '); Power BI still opens with pbi-linux open. Run pbi-linux repair to retry.', file=sys.stderr)
    print('Power BI is ready. Run pbi-linux open.')
