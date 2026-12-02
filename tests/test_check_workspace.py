"""验证结构检查的准确性、范围限制与只读性。"""

from contextlib import ExitStack, redirect_stderr, redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_workspace.py"
SPEC = importlib.util.spec_from_file_location("workspace_checker", SCRIPT)
CHECKER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECKER)
CUSTOM_PLATFORMS = {"studio": ".studio"}


class WorkspaceCheckTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="agent-workspace-test-")
        self.addCleanup(self.temporary.cleanup)
        self.parent = Path(self.temporary.name).resolve()
        self.root = self.parent / "workspace"
        self.root.mkdir()

    def create_layout(self):
        for relative in (
            "docs/knowledge",
            "docs/activity",
            "skills",
            "agents",
        ):
            (self.root / relative).mkdir(parents=True, exist_ok=True)
        for relative in (
            "README.md",
            "docs/README.md",
            "docs/INDEX.md",
            "docs/LOG.md",
        ):
            (self.root / relative).write_text("测试夹具的已确认内容\n", encoding="utf-8")
        (self.root / "AGENTS.md").symlink_to("README.md")
        (self.root / "CLAUDE.md").symlink_to("README.md")

    def create_platform(self, platform, target="../skills"):
        directories = {"claude": ".claude", "codex": ".agents", "studio": ".studio"}
        directory = self.root / directories[platform]
        directory.mkdir(exist_ok=True)
        (directory / "skills").symlink_to(target, target_is_directory=True)

    def create_repository(self, alias="backend"):
        repository = self.root / "repos" / alias
        repository.mkdir(parents=True)
        (self.root / "repos" / "index.md").write_text("仓库路由\n", encoding="utf-8")
        for name in ("overview.md", "setup.md", "test.md"):
            (repository / name).write_text("测试夹具的仓库说明\n", encoding="utf-8")
        source = self.parent / (alias + "-source")
        source.mkdir()
        (source / "private.txt").write_text("源码内容不应进入报告\n", encoding="utf-8")
        repository.joinpath(".source").symlink_to(
            os.path.relpath(source, repository), target_is_directory=True
        )
        return repository, source

    def inspect(self, **kwargs):
        return CHECKER.inspect_workspace(self.root, **kwargs)

    def run_cli(self, *arguments):
        with patch.object(
            sys, "argv", [str(SCRIPT), *arguments]
        ), redirect_stdout(io.StringIO()) as output:
            status = CHECKER.main()
        return status, json.loads(output.getvalue())

    def snapshot(self):
        result = {}
        for path in self.parent.rglob("*"):
            relative = str(path.relative_to(self.parent))
            if path.is_symlink():
                result[relative] = ("link", os.readlink(path))
            elif path.is_file():
                result[relative] = ("file", path.read_bytes())
            else:
                result[relative] = ("directory",)
        return result

    def test_complete_scaffold_passes_without_runtime_claims(self):
        self.create_layout()
        self.create_platform("studio")
        self.create_repository()
        report = self.inspect(
            platforms=["studio"], platform_dirs=CUSTOM_PLATFORMS, repos=["backend"]
        )
        self.assertEqual(report["structure"], "PASS")
        for key in ("runtime", "integration", "cold_context"):
            self.assertEqual(report[key], "UNRUN")
        self.assertNotIn("源码内容不应进入报告", json.dumps(report, ensure_ascii=False))

    def test_all_selected_platforms_use_relative_skill_links(self):
        self.create_layout()
        for platform in ("claude", "codex", "studio"):
            self.create_platform(platform)
        report = self.inspect(
            platforms=["claude", "codex", "studio"], platform_dirs=CUSTOM_PLATFORMS
        )
        self.assertEqual(report["structure"], "PASS")

    def test_unselected_platforms_are_not_required(self):
        self.create_layout()
        self.assertEqual(self.inspect()["structure"], "PASS")

    def test_old_codex_entry_does_not_substitute_current_entry(self):
        self.create_layout()
        (self.root / ".codex").mkdir()
        (self.root / ".codex" / "skills").symlink_to("../skills")
        self.assertEqual(self.inspect(platforms=["codex"])["structure"], "FAIL")
        self.assertTrue((self.root / ".codex" / "skills").is_symlink())
        self.assertFalse((self.root / ".agents").exists())

    def test_existing_platform_directory_is_preserved_and_reported(self):
        self.create_layout()
        (self.root / ".studio" / "skills").mkdir(parents=True)
        (self.root / ".studio" / "skills" / "existing.md").write_text(
            "用户原有内容", encoding="utf-8"
        )
        before = self.snapshot()
        report = self.inspect(platforms=["studio"], platform_dirs=CUSTOM_PLATFORMS)
        self.assertEqual(report["structure"], "FAIL")
        self.assertEqual(self.snapshot(), before)

    def test_absolute_platform_link_is_not_portable(self):
        self.create_layout()
        self.create_platform("studio", str(self.root / "skills"))
        report = self.inspect(platforms=["studio"], platform_dirs=CUSTOM_PLATFORMS)
        self.assertEqual(report["structure"], "FAIL")

    def test_wrong_platform_link_is_reported(self):
        self.create_layout()
        self.create_platform("studio", "../agents")
        report = self.inspect(platforms=["studio"], platform_dirs=CUSTOM_PLATFORMS)
        self.assertEqual(report["structure"], "FAIL")

    def test_dangling_platform_link_is_reported(self):
        self.create_layout()
        self.create_platform("studio", "../missing")
        report = self.inspect(platforms=["studio"], platform_dirs=CUSTOM_PLATFORMS)
        self.assertEqual(report["structure"], "FAIL")

    def test_undeclared_custom_platform_is_rejected(self):
        self.create_layout()
        with self.assertRaises(ValueError):
            self.inspect(platforms=["studio"])

    def test_custom_platform_cannot_override_builtin(self):
        with self.assertRaises(ValueError):
            self.inspect(platforms=["claude"], platform_dirs={"claude": ".claude"})

    def test_custom_platform_directory_must_be_relative_and_flat(self):
        for directory in ("../outside", "/tmp/skills", "a/b", ".", ".."):
            with self.subTest(directory=directory), self.assertRaises(ValueError):
                self.inspect(platforms=["studio"], platform_dirs={"studio": directory})

    def test_missing_required_file_is_reported(self):
        self.create_layout()
        (self.root / "docs" / "LOG.md").unlink()
        self.assertEqual(self.inspect()["structure"], "FAIL")

    def test_empty_entry_is_reported(self):
        self.create_layout()
        (self.root / "README.md").write_text("", encoding="utf-8")
        self.assertEqual(self.inspect()["structure"], "FAIL")

    def test_core_file_outside_root_is_rejected_without_content_read(self):
        self.create_layout()
        (self.root / "AGENTS.md").unlink()
        external = self.parent / "external.md"
        external.write_text("外部敏感内容", encoding="utf-8")
        (self.root / "AGENTS.md").symlink_to(external)
        report = self.inspect()
        self.assertEqual(report["structure"], "FAIL")
        self.assertNotIn("外部敏感内容", json.dumps(report, ensure_ascii=False))

    def test_core_directory_outside_root_is_rejected(self):
        self.create_layout()
        (self.root / "skills").rmdir()
        external = self.parent / "external-skills"
        external.mkdir()
        (self.root / "skills").symlink_to(external, target_is_directory=True)
        self.assertEqual(self.inspect()["structure"], "FAIL")

    def test_missing_repository_source_is_reported(self):
        self.create_layout()
        repository, _ = self.create_repository()
        (repository / ".source").unlink()
        self.assertEqual(self.inspect(repos=["backend"])["structure"], "FAIL")

    def test_dangling_repository_source_is_reported(self):
        self.create_layout()
        repository, _ = self.create_repository()
        (repository / ".source").unlink()
        (repository / ".source").symlink_to("missing-source", target_is_directory=True)
        self.assertEqual(self.inspect(repos=["backend"])["structure"], "FAIL")

    def test_absolute_repository_source_is_reported(self):
        self.create_layout()
        repository, source = self.create_repository()
        (repository / ".source").unlink()
        (repository / ".source").symlink_to(source, target_is_directory=True)
        self.assertEqual(self.inspect(repos=["backend"])["structure"], "FAIL")

    def test_unknown_source_format_is_unrun_and_not_read(self):
        self.create_layout()
        repository, _ = self.create_repository()
        (repository / ".source").unlink()
        (repository / ".source").write_text("不能解析的秘密字段", encoding="utf-8")
        report = self.inspect(repos=["backend"])
        self.assertEqual(report["structure"], "UNRUN")
        self.assertNotIn("不能解析的秘密字段", json.dumps(report, ensure_ascii=False))

    def test_missing_repository_document_is_reported(self):
        self.create_layout()
        repository, _ = self.create_repository()
        (repository / "test.md").unlink()
        self.assertEqual(self.inspect(repos=["backend"])["structure"], "FAIL")

    def test_only_declared_repositories_are_checked(self):
        self.create_layout()
        self.create_repository()
        (self.root / "repos" / "unselected").mkdir()
        self.assertEqual(self.inspect(repos=["backend"])["structure"], "PASS")

    def test_inspection_does_not_modify_any_fixture(self):
        self.create_layout()
        self.create_platform("studio")
        self.create_repository()
        before = self.snapshot()
        self.inspect(
            platforms=["studio"], platform_dirs=CUSTOM_PLATFORMS, repos=["backend"]
        )
        self.assertEqual(self.snapshot(), before)

    def test_inspection_uses_no_file_content_reads_or_directory_enumeration(self):
        self.create_layout()
        self.create_repository()
        with ExitStack() as stack:
            for name in ("read_text", "read_bytes", "open", "iterdir", "glob", "rglob"):
                stack.enter_context(
                    patch.object(Path, name, side_effect=AssertionError("禁止读取内容或枚举目录"))
                )
            for name in ("builtins.open", "os.scandir", "os.walk"):
                stack.enter_context(
                    patch(name, side_effect=AssertionError("禁止读取内容或枚举目录"))
                )
            report = self.inspect(repos=["backend"])
        self.assertEqual(report["structure"], "PASS")

    def test_failure_takes_priority_over_unrun(self):
        self.create_layout()
        repository, _ = self.create_repository()
        (repository / ".source").unlink()
        (repository / ".source").write_text("未知挂载形式", encoding="utf-8")
        (repository / "test.md").unlink()
        report = self.inspect(repos=["backend"])
        self.assertEqual(report["structure"], "FAIL")
        self.assertIn("UNRUN", [item["status"] for item in report["checks"]])

    def test_existing_route_permission_error_becomes_a_failure_report(self):
        self.create_layout()
        original_exists = Path.exists
        route = self.root / "docs" / "README.md"

        def exists_with_permission_error(path):
            if path == route:
                raise PermissionError("模拟目录搜索权限缺失")
            return original_exists(path)

        with patch.object(Path, "exists", exists_with_permission_error):
            report = self.inspect(mode="existing")
        self.assertEqual(report["structure"], "FAIL")
        self.assertEqual(report["integration"], "UNRUN")
        self.assertTrue(
            any(item["name"] == "docs:route" and item["status"] == "FAIL" for item in report["checks"])
        )

    def test_existing_shared_structure_does_not_require_custom_blueprint(self):
        (self.root / "docs").mkdir()
        (self.root / "skills").mkdir()
        (self.root / "AGENTS.md").write_text("共享入口夹具\n", encoding="utf-8")
        (self.root / "docs" / "index.md").write_text("知识路由夹具\n", encoding="utf-8")
        report = self.inspect(mode="existing")
        self.assertEqual(report["structure"], "PASS")
        self.assertEqual(report["runtime"], "UNRUN")

    def test_missing_root_returns_failure_without_creating_it(self):
        missing = self.parent / "missing"
        report = CHECKER.inspect_workspace(missing)
        self.assertEqual(report["structure"], "FAIL")
        self.assertFalse(missing.exists())

    def test_relative_root_is_rejected(self):
        with self.assertRaises(ValueError):
            CHECKER.inspect_workspace(Path("relative-workspace"))

    def test_path_traversal_repository_name_is_rejected(self):
        for alias in ("../outside", "/tmp", ".", "..", "bad/name", "bad\\name"):
            with self.subTest(alias=alias), self.assertRaises(ValueError):
                self.inspect(repos=[alias])

    def test_unknown_mode_and_platform_are_rejected(self):
        with self.assertRaises(ValueError):
            self.inspect(mode="unknown")
        with self.assertRaises(ValueError):
            self.inspect(platforms=["unknown"])

    def test_cli_exit_code_only_reports_structure(self):
        self.create_layout()
        status, report = self.run_cli(str(self.root))
        self.assertEqual(status, 0)
        self.assertEqual(report["integration"], "UNRUN")
        (self.root / "docs" / "LOG.md").unlink()
        status, report = self.run_cli(str(self.root))
        self.assertEqual(status, 1)
        self.assertEqual(report["structure"], "FAIL")

    def test_cli_accepts_declared_custom_platform(self):
        self.create_layout()
        self.create_platform("studio")
        with patch.object(
            sys,
            "argv",
            [
                str(SCRIPT),
                str(self.root),
                "--platform",
                "studio",
                "--platform-dir",
                "studio=.studio",
            ],
        ), redirect_stdout(io.StringIO()) as output:
            status = CHECKER.main()
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(output.getvalue())["structure"], "PASS")

    def test_cli_rejects_undeclared_custom_platform(self):
        self.create_layout()
        with patch.object(
            sys,
            "argv",
            [str(SCRIPT), str(self.root), "--platform", "studio"],
        ), redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as raised:
                CHECKER.main()
        self.assertEqual(raised.exception.code, 2)

    def test_cli_rejects_malformed_platform_directory(self):
        self.create_layout()
        with patch.object(
            sys,
            "argv",
            [str(SCRIPT), str(self.root), "--platform-dir", "studio"],
        ), redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as raised:
                CHECKER.main()
        self.assertEqual(raised.exception.code, 2)

    def test_cli_unknown_source_format_exits_with_unrun(self):
        self.create_layout()
        repository, _ = self.create_repository()
        (repository / ".source").unlink()
        (repository / ".source").write_text("未知挂载形式", encoding="utf-8")
        status, report = self.run_cli(str(self.root), "--repo", "backend")
        self.assertEqual(status, 2)
        self.assertEqual(report["structure"], "UNRUN")


if __name__ == "__main__":
    unittest.main()
