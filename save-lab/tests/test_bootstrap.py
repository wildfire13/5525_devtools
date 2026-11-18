"""Exercise the Windows entry without reading private configuration or opening GUI."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.name == 'nt', 'Windows entry')
class BootstrapTests(unittest.TestCase):
    def test_runtime_paths_and_precedence(self):
        with tempfile.TemporaryDirectory(prefix='save lab 日本語 ') as tmp:
            root = Path(tmp)
            for name in ('bootstrap.ps1', 'path-settings.json'):
                shutil.copy(ROOT / name, root)
            shared = root / '共通 Folder'
            shared.mkdir()
            node = shutil.which('node')
            for folder in (root, shared):
                shutil.copy(node, folder / 'node 日本語.exe')
            (root / 'launch.cjs').write_text(
                'console.log(JSON.stringify([process.execPath,...process.argv.slice(2)]));', encoding='utf-8')
            env = dict(os.environ, AKI_SHARED_ENV_FILE=str(shared/'.env'), SAVE_LAB_NODE=node)

            def run(*args):
                return subprocess.run(['powershell.exe', '-NoProfile', '-ExecutionPolicy',
                    'Bypass', '-File', str(root/'bootstrap.ps1'), *args], env=env,
                    capture_output=True, encoding='utf-8', errors='replace')

            def check(expected, *args):
                result = run(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                executable, option = json.loads(result.stdout)
                self.assertTrue(Path(executable).samefile(expected))
                self.assertEqual(option, '--diagnose' if args else '--gui')

            check(node)
            (root/'.env').write_text('SAVE_LAB_NODE="node 日本語.exe"', encoding='utf-8')
            check(root/'node 日本語.exe')
            (shared/'.env').write_text('NATIVE5525_NODE="node 日本語.exe"', encoding='utf-8')
            check(shared/'node 日本語.exe', '-LaunchArgs', '--diagnose')
            (shared/'.env').write_text('SAVE_LAB_NODE=missing.exe', encoding='utf-8')
            self.assertEqual(run().returncode, 2)


if __name__ == '__main__':
    unittest.main()
