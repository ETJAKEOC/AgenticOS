from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/validation"))

import validate_manifests
import validate_repository


class ManifestValidationTests(unittest.TestCase):
    def test_repository_manifests_are_structurally_valid(self):
        self.assertEqual(validate_manifests.validate(ROOT), [])

    def test_duplicate_reference_ids_are_rejected(self):
        record = {
            "id": "same", "name": "n", "url": "https://example.org",
            "classification": "documentation-only", "purpose": "p", "learn": "l",
            "avoid": "a", "revision": None, "licenseReview": "unreviewed",
            "futureDependency": False,
        }
        data = {"manifestVersion": 1, "references": [record, record]}
        self.assertIn("duplicate reference id: same",
                      validate_manifests.check_reference_catalog(data))

    def test_non_https_reference_is_rejected(self):
        record = {
            "id": "one", "name": "n", "url": "http://example.org",
            "classification": "documentation-only", "purpose": "p", "learn": "l",
            "avoid": "a", "revision": None, "licenseReview": "unreviewed",
            "futureDependency": False,
        }
        self.assertTrue(validate_manifests.check_reference_catalog(
            {"manifestVersion": 1, "references": [record]}))

    def test_missing_required_document_is_reported(self):
        with tempfile.TemporaryDirectory() as temporary:
            errors = validate_repository.validate(Path(temporary))
        self.assertTrue(any("required file missing" in error for error in errors))


class RepositoryValidationTests(unittest.TestCase):
    def test_repository_documents_and_links_are_valid(self):
        self.assertEqual(validate_repository.validate(ROOT), [])


if __name__ == "__main__":
    unittest.main()
