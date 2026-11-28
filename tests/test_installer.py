"""Tests of herdr-install.sh that run anywhere with bash (the binaries are not executed: they are Linux programs)."""
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SH = os.path.join(ROOT, 'herdr-install.sh')


def run(*args, script=SH, env=None):
    return subprocess.run(['bash', script] + list(args), capture_output=True, text=True, env=env)


def official():
    head = open(SH, encoding='utf-8').read(4000)
    return {a: head.split('SHA_%s=' % a, 1)[1].split('\n', 1)[0] for a in ('x86_64', 'aarch64')}


class Installer(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_check_passes_for_both_binaries(self):
        r = run('--check')
        self.assertEqual(r.returncode, 0, r.stderr)
        for a, sha in official().items():
            self.assertIn('ok  %s  %s' % (a, sha), r.stdout)

    def test_install_writes_the_official_file(self):
        for a, sha in official().items():
            d = os.path.join(self.tmp, a)
            r = run('--prefix', d, '--arch', a)
            self.assertEqual(r.returncode, 0, r.stderr)
            path = os.path.join(d, 'herdr')
            self.assertTrue(os.access(path, os.X_OK))
            import hashlib
            self.assertEqual(hashlib.sha256(open(path, 'rb').read()).hexdigest(), sha)

    def test_a_damaged_payload_installs_nothing(self):
        bad = os.path.join(self.tmp, 'bad.sh')
        text = open(SH, encoding='utf-8').read()
        i = text.index('__BIN_x86_64_BEGIN__') + 5000
        open(bad, 'w', encoding='utf-8').write(text[:i] + ('A' if text[i] != 'A' else 'B') + text[i + 1:])
        d = os.path.join(self.tmp, 'out')
        r = run('--prefix', d, '--arch', 'x86_64', script=bad)
        self.assertEqual(r.returncode, 1)
        self.assertIn('nothing was installed', r.stderr)
        self.assertFalse(os.path.exists(os.path.join(d, 'herdr')))
        self.assertEqual(run('--check', script=bad).returncode, 1)

    def test_unknown_arch_and_option_are_refused(self):
        self.assertEqual(run('--arch', 'sparc').returncode, 1)
        self.assertEqual(run('--bogus').returncode, 1)

    def test_license_is_carried(self):
        r = run('--license')
        self.assertEqual(r.returncode, 0)
        self.assertIn('Apache License', r.stdout)
        self.assertEqual(r.stdout, open(os.path.join(ROOT, 'LICENSE'), encoding='utf-8').read())

    @unittest.skipUnless(os.path.exists(os.path.join(ROOT, 'vendor', 'herdr-linux-x86_64')), 'vendor/ not fetched')
    def test_installer_is_reproducible(self):
        r = subprocess.run(['python3', os.path.join(ROOT, 'make_installer.py'), '--check'], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == '__main__':
    unittest.main()
