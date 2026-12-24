# SPDX-License-Identifier: GPL-3.0-or-later
import concurrent.futures
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src'))
from pbi_linux import cli, common, release_notice


class ReleaseNoticeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        env = patch.dict(os.environ, {key: str(root / key) for key in
                         ('XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME', 'XDG_STATE_HOME', 'XDG_RUNTIME_DIR')})
        env.start()
        self.addCleanup(env.stop)
        self.paths = common.Paths()

    def test_concurrent_opens_share_one_attempt_until_24_hours_pass(self):
        with patch.object(subprocess, 'Popen') as worker:
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(release_notice.schedule, [self.paths] * 8))
            self.assertEqual(worker.call_count, 1)
            stamp = self.paths.cache / 'last-release-check'
            yesterday = time.time() - 24 * 3600
            os.utime(stamp, (yesterday, yesterday))
            release_notice.schedule(self.paths)
            self.assertEqual(worker.call_count, 2)

    def test_newer_launcher_notifies_and_opens_only_the_project_release_on_click(self):
        tag = 'v0.1.0-100'
        for action in ('', 'view\n'):
            payload = io.BytesIO(json.dumps({'recommended_preview': tag}).encode())
            with self.subTest(action=action), patch.object(release_notice, '__version__', '0.1.0-99'), \
                    patch('urllib.request.urlopen', return_value=payload) as fetch, \
                    patch.object(subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, action)) as notify, \
                    patch.object(subprocess, 'Popen') as browser:
                release_notice.check()
                fetch.assert_called_once_with(release_notice.CATALOG, timeout=5)
                command = notify.call_args.args[0]
                self.assertIn('0.1.0-100', command[-2])
                self.assertIn('0.1.0-99', command[-1])
                if action:
                    self.assertEqual(browser.call_args.args[0], ['xdg-open', release_notice.RELEASES + tag])
                else:
                    browser.assert_not_called()

    def test_ignores_current_older_runtime_and_invalid_catalogs(self):
        for data in (b'{"recommended_preview":"v0.1.0-22"}', b'{"recommended_preview":"v0.1.0-9"}',
                     b'{"recommended_preview":"runtime-v9.0.0"}', b'{"recommended_preview":"v9.9/extra"}',
                     b'[]', b'not json', b'x' * (release_notice.MAX_BYTES + 1)):
            with patch.object(release_notice, '__version__', '0.1.0-22'), \
                    patch('urllib.request.urlopen', return_value=io.BytesIO(data)), patch.object(subprocess, 'run') as notify:
                release_notice.check()
                notify.assert_not_called()

    def test_open_returns_while_the_worker_is_still_waiting_for_github(self):
        # A local proxy accepts the real worker's connection and withholds a response.
        # Keep every outside host unreachable throughout this test.
        workers = []
        start_process = subprocess.Popen

        def start_worker(*args, **kwargs):
            worker = start_process(*args, **kwargs)
            workers.append(worker)
            self.addCleanup(worker.wait, 10)
            return worker

        with socket.socket() as proxy:
            proxy.bind(('127.0.0.1', 0))
            proxy.listen(1)
            proxy.settimeout(10)
            address = 'http://127.0.0.1:' + str(proxy.getsockname()[1])
            with patch.dict(os.environ, {'https_proxy': address, 'no_proxy': '', 'NO_PROXY': ''}), \
                    patch.object(cli.launch, 'open_file') as launch, \
                    patch.object(subprocess, 'Popen', side_effect=start_worker) as spawn:
                self.assertEqual(cli.main(['open', '--desktop', 'my report.pbix']), 0)
                launch.assert_called_once()
                self.assertNotIn('my report.pbix', spawn.call_args.args[0])
                connection, _ = proxy.accept()
                with connection:
                    self.assertIsNone(workers[0].poll())
                    self.assertEqual(cli.main(['open']), 0)
                    spawn.assert_called_once()
                # Closing the proxy connection makes the worker fail offline.
                self.assertEqual(workers[0].wait(timeout=10), 0)
                self.assertEqual(cli.main(['open']), 0)
                spawn.assert_called_once()


if __name__ == '__main__':
    unittest.main()
