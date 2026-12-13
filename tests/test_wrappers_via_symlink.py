#!/usr/bin/env python3
"""Each CLI wrapper must work when started through a lone symlink (as ~/.local/bin links it),
without relying on its siblings being linked next to it. Before 2026-12-13, agy-evict and
get-antigravity failed via any symlink, and csl/agy-csl worked only while every sibling was
also linked into the same directory."""

import os
import subprocess
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WRAPPERS = [
    "packages/agy-free-agents/bin/agy-evict",
    "packages/agy-free-agents/bin/agy-csl",
    "packages/agy-free-agents/bin/csl",
    "packages/get-antigravity/bin/get-antigravity",
]


def run_via_lone_link(rel):
    d = tempfile.mkdtemp(prefix="agy_wrap_")
    home = os.path.join(d, "home")
    os.makedirs(home)
    link = os.path.join(d, os.path.basename(rel))
    os.symlink(os.path.join(REPO_ROOT, rel), link)
    # Homebrew first: with /usr/bin first, python3 is macOS's 3.9 and get_antigravity.py (3.10+
    # syntax) fails to import — a separate defect, tracked on waypoint antigravity-suite-upstream.
    # A temp HOME so nothing touches the real one.
    env = {"PATH": "/opt/homebrew/bin:/usr/bin:/bin", "HOME": home}
    return subprocess.run([link, "--help"], capture_output=True, text=True, timeout=60, env=env)


class TestWrappersViaSymlink(unittest.TestCase):
    def test_each_wrapper_help_via_lone_symlink(self):
        for rel in WRAPPERS:
            with self.subTest(wrapper=rel):
                r = run_via_lone_link(rel)
                self.assertEqual(r.returncode, 0, f"{rel} --help via a symlink: rc={r.returncode} {r.stderr[-300:]}")

    def test_agy_csl_help_names_a_launcher_that_exists(self):
        r = run_via_lone_link("packages/agy-free-agents/bin/agy-csl")
        lines = [ln for ln in r.stdout.splitlines() if ln.startswith("launcher: ")]
        self.assertTrue(lines, r.stdout)
        self.assertTrue(os.access(lines[0][len("launcher: "):], os.X_OK), lines[0])


if __name__ == "__main__":
    unittest.main()
