"""Check that the project packages can be imported without external services."""

import importlib
import unittest


class PackageStructureTests(unittest.TestCase):
    """Validate the package names agreed upon in the project scope."""

    def test_project_packages_are_importable(self) -> None:
        for package in ("src", "src.data", "src.analytics", "src.app"):
            with self.subTest(package=package):
                module = importlib.import_module(package)
                self.assertEqual(module.__name__, package)
