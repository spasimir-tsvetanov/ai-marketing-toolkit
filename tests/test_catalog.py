import unittest,os
from unittest.mock import patch
from mcp_server import catalog
ID="keyword-strategy-assistant"
class CatalogTests(unittest.TestCase):
    def test_integrity(self): catalog.validate_registry()
    def test_list(self): self.assertEqual(catalog.list_packages()[0]["id"],ID)
    def test_documents(self): self.assertIn("Keyword Strategy Assistant",catalog.read_document(ID,"skill"))
    def test_assets(self): self.assertGreaterEqual(len(catalog.list_artifacts(ID)),8)
    def test_unknown(self):
        for p,d in [(ID,"../../README.md"),("../", "skill")]:
            with self.assertRaises(ValueError): catalog.read_document(p,d)
    def test_escape(self):
        with self.assertRaises(ValueError): catalog._resolve("../../etc/passwd")
    def test_url(self):
        with patch.dict(os.environ,{"DOWNLOAD_BASE_URL":"https://example.test/commit"}):
            self.assertTrue(catalog.list_artifacts(ID)[0]["download_url"].startswith("https://example.test/commit/packages/"))
    def test_invalid_url(self):
        with patch.dict(os.environ,{"DOWNLOAD_BASE_URL":"http://example.test"}):
            with self.assertRaises(ValueError): catalog.list_artifacts(ID)
