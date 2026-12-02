"""检查技能资源可达性、测试材料和工具只读边界。"""

import ast
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = (
    "workspace-readme.md",
    "docs-readme.md",
    "docs-index.md",
    "docs-log.md",
    "repo-overview.md",
    "repo-setup.md",
    "repo-test.md",
    "summarize-skill.md",
    "acceptance-record.md",
)


class SkillAssetTests(unittest.TestCase):
    def test_skill_name_and_body_size(self):
        content = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(content.startswith("---\nname: agent-workspace\n"))
        self.assertLess(len(content.splitlines()), 500)

    def test_runtime_reference_links_resolve_within_skill(self):
        documents = [ROOT / "SKILL.md", *sorted((ROOT / "references").glob("*.md"))]
        for document in documents:
            for target in re.findall(r"\[[^\]]+\]\(([^)\s]+)\)", document.read_text(encoding="utf-8")):
                if "://" in target or target.startswith("#"):
                    continue
                path = (document.parent / target.split("#", 1)[0]).resolve()
                with self.subTest(document=document.name, target=target):
                    self.assertTrue(path.is_relative_to(ROOT))
                    self.assertTrue(path.is_file())

    def test_all_declared_templates_exist(self):
        for name in TEMPLATES:
            with self.subTest(template=name):
                path = ROOT / "assets" / name
                self.assertTrue(path.is_file())
                self.assertTrue(path.read_text(encoding="utf-8").strip())

    def test_checker_has_no_write_or_process_execution_calls(self):
        tree = ast.parse((ROOT / "scripts" / "check_workspace.py").read_text(encoding="utf-8"))
        forbidden = {
            "write_text", "write_bytes", "mkdir", "unlink", "rmdir", "rename",
            "replace", "symlink_to", "touch", "chmod", "open", "exec", "eval",
            "system", "popen", "run", "Popen", "urlopen", "read_text", "read_bytes",
            "read", "iterdir", "glob", "rglob", "scandir", "walk",
        }
        allowed_imports = {"__future__", "argparse", "json", "os", "pathlib", "re", "typing"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
                self.assertNotIn(name, forbidden)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertIn(alias.name, allowed_imports)
            elif isinstance(node, ast.ImportFrom):
                self.assertIn(node.module, allowed_imports)

    def test_three_confirmed_workflow_scenarios_are_well_formed(self):
        data = json.loads((ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(data["skill_name"], "agent-workspace")
        self.assertEqual([case["id"] for case in data["evals"]], [1, 2, 3])
        for case in data["evals"]:
            self.assertTrue(case["prompt"].strip())
            self.assertTrue(case["expected_output"].strip())
            self.assertIsInstance(case["files"], list)
            self.assertIn("TEST_ROOT", case["prompt"])
            self.assertGreaterEqual(len(case["expectations"]), 3)

    def test_distributable_guidance_does_not_bind_author_machine(self):
        documents = [
            ROOT / "SKILL.md",
            *sorted((ROOT / "references").glob("*.md")),
            *sorted((ROOT / "assets").glob("*.md")),
        ]
        for document in documents:
            with self.subTest(document=document.name):
                self.assertNotIn("/Users/jiazihui/", document.read_text(encoding="utf-8"))

    def test_distributable_guidance_has_no_vendor_specific_adaptation(self):
        documents = [
            ROOT / "SKILL.md",
            *sorted((ROOT / "references").glob("*.md")),
            *sorted((ROOT / "assets").glob("*.md")),
            ROOT / "evals" / "README.md",
            ROOT / "evals" / "evals.json",
        ]
        forbidden = (
            "baidu",
            "icafe",
            "comate",
            "ku-doc-manage",
            "ego-browser",
            "roma",
            "随心搭",
            "icode",
        )
        for document in documents:
            content = document.read_text(encoding="utf-8").lower()
            with self.subTest(document=document.name):
                for term in forbidden:
                    self.assertNotIn(term, content)


if __name__ == "__main__":
    unittest.main()
