"""Portable contributor checks; no DesignCraft or MCP required."""
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "protocol"
WEB_SKILLS = ROOT / "web-plugin" / "skills"
EXPECTED_WEB = {
    "reportstudio-export-context",
    "reportstudio-review-design",
    "reportstudio-web-update-context",
}
CANONICAL = (
    "PROTOCOL.md", "context.schema.json", "receipt.schema.json",
    "context-example.json",
)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class ProtocolTests(unittest.TestCase):
    def test_schemas_and_context_fixture(self):
        context_schema = load(PROTOCOL / "context.schema.json")
        receipt_schema = load(PROTOCOL / "receipt.schema.json")
        for schema in (context_schema, receipt_schema):
            Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(context_schema)
        sample = load(PROTOCOL / "context-example.json")
        validator.validate(sample)
        invalid = dict(sample, revision=0)
        self.assertFalse(validator.is_valid(invalid))

    def test_fixture_semantics(self):
        sample = load(PROTOCOL / "context-example.json")
        self.assertEqual(sample["revision"], 1)
        self.assertIsNone(sample["parent_context_sha256"])
        self.assertEqual(sample["status"], "ready")
        spreads = sample["spreads"]
        ids = [s["id"] for s in spreads]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertCountEqual(sample["change_scope"], ids)
        self.assertEqual(sample["removed_spread_ids"], [])
        source_ids = [s["id"] for s in sample["sources"]]
        asset_ids = [a["id"] for a in sample["assets"]]
        self.assertEqual(len(source_ids), len(set(source_ids)))
        self.assertEqual(len(asset_ids), len(set(asset_ids)))
        self.assertTrue(all(s["status"] == "synthetic" for s in sample["sources"]))
        for asset in sample["assets"]:
            locator = asset["locator"]
            self.assertTrue(locator.startswith("repo:"))
            path = (ROOT / locator.removeprefix("repo:")).resolve()
            self.assertTrue(path.is_relative_to(ROOT))
            self.assertTrue(path.is_file())
        page = 1
        block_ids = []
        for spread in spreads:
            if sample["document"]["facing_pages"] and spread["pages"] == 2:
                self.assertEqual(page % 2, 0, spread["id"])
            page += spread["pages"]
            for block in spread["blocks"]:
                block_ids.append(block["id"])
                self.assertTrue(set(block["source_ids"]) <= set(source_ids))
                self.assertTrue(set(block["asset_ids"]) <= set(asset_ids))
                data = block["data"]
                if block["kind"] == "table":
                    self.assertTrue(all(len(row) == len(data["columns"]) for row in data["rows"]))
                elif block["kind"] == "chart":
                    self.assertTrue(all(len(s["values"]) == len(data["labels"]) for s in data["series"]))
                elif block["kind"] == "diagram":
                    nodes = [n["id"] for n in data["nodes"]]
                    self.assertEqual(len(nodes), len(set(nodes)))
                    self.assertTrue(all(len(e) == 2 and set(e) <= set(nodes) for e in data["edges"]))
        self.assertEqual(page - 1, 8)
        self.assertEqual(len(block_ids), len(set(block_ids)))

    def test_web_references_and_local_template(self):
        skills = {p.name for p in WEB_SKILLS.iterdir() if p.is_dir()}
        self.assertEqual(skills, EXPECTED_WEB)
        for skill in sorted(skills):
            for filename in CANONICAL:
                with self.subTest(skill=skill, filename=filename):
                    self.assertEqual(
                        (WEB_SKILLS / skill / "references" / filename).read_bytes(),
                        (PROTOCOL / filename).read_bytes(),
                    )
        self.assertEqual(
            (ROOT / "AGENTS.md").read_bytes(),
            (ROOT / "templates" / "AGENTS.md").read_bytes(),
        )

    def test_plugin_manifest_and_skills(self):
        plugin = load(ROOT / "web-plugin" / "plugin.json")
        self.assertEqual(plugin["name"], "reportstudio-web")
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        expected_local = {"reportstudio-setup", "reportstudio-produce", "reportstudio-update-context"}
        for parent, names in ((WEB_SKILLS, EXPECTED_WEB), (ROOT / "skills", expected_local)):
            for name in names:
                skill = (parent / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertTrue(skill.startswith("---\n"))
                self.assertIn("name: " + name + "\n", skill)
                self.assertTrue((parent / name / "agents" / "openai.yaml").is_file())


if __name__ == "__main__":
    unittest.main()
