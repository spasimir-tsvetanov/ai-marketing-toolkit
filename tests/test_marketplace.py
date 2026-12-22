import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class MarketplaceTests(unittest.TestCase):
    def test_both_marketplaces_resolve(self):
        codex = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        claude = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(codex["name"], claude["name"])
        self.assertEqual({p["name"] for p in codex["plugins"]}, {p["name"] for p in claude["plugins"]})
        for entry in codex["plugins"]:
            source = (ROOT / entry["source"]["path"]).resolve()
            self.assertTrue(source.is_relative_to(ROOT))
            portable = json.loads((source / "plugin.json").read_text())
            compat = json.loads((source / ".claude-plugin/plugin.json").read_text())
            self.assertEqual(entry["name"], portable["name"])
            self.assertEqual(portable["name"], compat["name"])
            self.assertEqual(portable["version"], compat["version"])
            self.assertTrue(list((source / "skills").glob("*/SKILL.md")))
        for entry in claude["plugins"]:
            source = (ROOT / entry["source"]).resolve()
            manifest = json.loads((source / ".claude-plugin/plugin.json").read_text())
            self.assertEqual(entry["name"], manifest["name"])
            self.assertEqual(entry["version"], manifest["version"])
