import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path


class ConsoleDeploymentTests(unittest.TestCase):
    def test_installer_and_updater_install_console_atomically(self):
        for script, source_var in (('install.sh', 'REPO_ROOT'), ('update.sh', 'CHECKOUT_DIR')):
            with self.subTest(script=script), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                install_root = root / 'installation root'
                install_root.mkdir(mode=0o777)
                source_root = root / 'source tree'
                (source_root / 'scripts').mkdir(parents=True)
                source = (Path('scripts/aprsboxcli.py')).read_bytes()
                (source_root / 'scripts' / 'aprsboxcli.py').write_bytes(source)
                victim = root / 'victim'
                victim.write_text('unchanged')
                (install_root / 'aprsboxcli').symlink_to(victim)
                code = Path('scripts', script).read_text()
                function = re.search(r'(?ms)^install_console\(\) \{\n.*?^\}', code)
                self.assertIsNotNone(function)
                env = os.environ.copy()
                env.update(INSTALL_ROOT=str(install_root), **{source_var: str(source_root)})
                # Stub only chown: tests run unprivileged and must not change system ownership.
                shell = 'set -eu\nchown() { :; }\nlog() { :; }\n' + function.group() + '\ninstall_console\n'
                subprocess.run(['sh', '-c', shell], env=env, check=True)
                installed = install_root / 'aprsboxcli'
                self.assertFalse(installed.is_symlink())
                self.assertEqual(installed.read_bytes(), source)
                self.assertEqual(installed.stat().st_mode & 0o777, 0o755)
                self.assertFalse(install_root.stat().st_mode & 0o022)
                self.assertEqual(victim.read_text(), 'unchanged')
                self.assertFalse(list(install_root.glob('.aprsboxcli.*')))
                self.assertRegex(code, r'(?m)^\s*install_console\s*$')


if __name__ == '__main__':
    unittest.main()
