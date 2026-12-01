"""Check that the installed research packages match the pins in pyproject.toml."""

import importlib.metadata
import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def dependencies():
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return data["project"]["dependencies"]


class PinnedPackagesTest(unittest.TestCase):
    def test_every_dependency_is_pinned_exactly(self):
        for dependency in dependencies():
            with self.subTest(dependency=dependency):
                self.assertRegex(dependency, r"^[A-Za-z0-9_.-]+==[0-9][0-9A-Za-z.]*$")

    def test_installed_versions_match_pins(self):
        for dependency in dependencies():
            name, pinned = dependency.split("==")
            with self.subTest(package=name):
                # A local label such as "+cpu" names the build, not the release.
                installed = re.sub(r"\+.*$", "", importlib.metadata.version(name))
                self.assertEqual(installed, pinned, f"{name}: installed {installed}, pinned {pinned}")

    def test_packages_import(self):
        import numpy  # noqa: F401
        import pyamg  # noqa: F401
        import pynvml  # noqa: F401
        import scipy  # noqa: F401
        import torch  # noqa: F401

        import pinn_energy_break_even  # noqa: F401


if __name__ == "__main__":
    unittest.main()
