#!/usr/bin/env python3
"""只检查已声明的 Workspace 结构，不修改文件或验证业务运行。"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
from typing import Iterable, Mapping


PLATFORM_DIRECTORIES = {
    "claude": ".claude",
    "codex": ".agents",
}
MODES = ("self-built", "existing")
NAME_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*")
DIRECTORY_PATTERN = re.compile(r"\.?[A-Za-z0-9][A-Za-z0-9_.-]*")


def _add_check(checks, name, path, root, status, detail):
    checks.append(
        {
            "name": name,
            "path": str(path.relative_to(root)),
            "status": status,
            "detail": detail,
        }
    )


def _inside(path: Path, root: Path) -> bool:
    return path.resolve().is_relative_to(root)


def _platform_map(platform_dirs: Mapping[str, str] | None) -> dict:
    mapping = dict(PLATFORM_DIRECTORIES)
    for name, directory in (platform_dirs or {}).items():
        if not isinstance(name, str) or not NAME_PATTERN.fullmatch(name):
            raise ValueError("平台名称必须是字母或数字开头的单个名称。")
        if name in PLATFORM_DIRECTORIES:
            raise ValueError("自定义平台不能覆盖内置平台 claude 或 codex。")
        if not isinstance(directory, str) or not DIRECTORY_PATTERN.fullmatch(directory):
            raise ValueError("平台目录必须是 Workspace 内的单个相对目录名。")
        mapping[name] = directory
    return mapping


def _check_path(checks, name, path, root, kind):
    try:
        if not _inside(path, root):
            status, detail = "FAIL", "关键资产路径指向 Workspace 外部。"
        elif path.is_symlink() and Path(os.readlink(path)).is_absolute():
            status, detail = "FAIL", "关键资产入口使用绝对链接，不满足可移动约定。"
        elif kind == "directory":
            status = "PASS" if path.is_dir() else "FAIL"
            detail = "目录可达。" if status == "PASS" else "缺少可达目录。"
        else:
            valid = path.is_file() and path.stat().st_size > 0
            status = "PASS" if valid else "FAIL"
            detail = "文件非空且可达。" if valid else "缺少非空且可达的文件。"
    except (OSError, RuntimeError):
        status, detail = "FAIL", "路径无法检查，可能存在权限限制或链接循环。"
    _add_check(checks, name, path, root, status, detail)


def _check_platform(checks, platform, directory, root):
    path = root / directory / "skills"
    try:
        if not _inside(path.parent, root):
            status, detail = "FAIL", "平台入口目录指向 Workspace 外部。"
        elif not path.is_symlink():
            status, detail = "FAIL", "缺少目录软链，或已有实体对象；检查工具不会替换。"
        elif Path(os.readlink(path)).is_absolute():
            status, detail = "FAIL", "平台入口是绝对链接，需要单独确认可移动方案。"
        elif path.resolve() != (root / "skills").resolve():
            status, detail = "FAIL", "平台入口未指向本 Workspace 的 skills 目录。"
        elif not path.is_dir():
            status, detail = "FAIL", "平台 skill 链接目标不存在或不是目录。"
        else:
            status, detail = "PASS", "相对链接指向本 Workspace 的 skills 目录。"
    except (OSError, RuntimeError):
        status, detail = "FAIL", "无法检查平台链接，原对象未修改。"
    _add_check(checks, "platform:" + platform, path, root, status, detail)


def _check_source(checks, alias, root):
    path = root / "repos" / alias / ".source"
    try:
        if not _inside(path.parent, root):
            status, detail = "FAIL", "仓库说明目录指向 Workspace 外部。"
        elif not path.is_symlink():
            if path.exists():
                status, detail = "UNRUN", "不是目录软链；应按现有源码挂载机制核验。"
            else:
                status, detail = "FAIL", "源码入口缺失。"
        elif Path(os.readlink(path)).is_absolute():
            status, detail = "FAIL", "源码入口使用绝对链接，不满足相对链接约定。"
        elif not path.is_dir():
            status, detail = "FAIL", "源码链接断开或目标不是目录。"
        else:
            status, detail = "PASS", "源码目录链接可达；未读取源码内容。"
    except (OSError, RuntimeError):
        status, detail = "FAIL", "无法检查源码入口，未读取或修改源码。"
    _add_check(checks, "repo:" + alias + ":source", path, root, status, detail)


def _report(root, mode, platforms, repos, checks):
    statuses = {check["status"] for check in checks}
    structure = "FAIL" if "FAIL" in statuses else "UNRUN" if "UNRUN" in statuses else "PASS"
    return {
        "root": str(root),
        "mode": mode,
        "platforms": list(platforms),
        "repos": list(repos),
        "structure": structure,
        "checks": checks,
        "runtime": "UNRUN",
        "integration": "UNRUN",
        "cold_context": "UNRUN",
        "limitations": [
            "仅检查本次声明的结构，不验证正文语义、唯一源内容或模板填充。",
            "平台链接存在不代表 runtime 已发现 skill 或注册了自定义 Agent。",
            "没有执行构建、启动、业务测试、网络请求或任何文件修改。",
            "自定义平台目录只按本次声明的相对目录检查，不验证该平台的发现规则。",
        ],
    }


def inspect_workspace(
    root: Path,
    *,
    mode: str = "self-built",
    platforms: Iterable[str] = (),
    repos: Iterable[str] = (),
    platform_dirs: Mapping[str, str] | None = None,
) -> dict:
    """检查明确绝对路径下的结构，未知源码格式保持未验证。"""
    root = Path(root)
    if not root.is_absolute():
        raise ValueError("请提供目标 Workspace 的绝对路径。")
    if mode not in MODES:
        raise ValueError("mode 只能是 self-built 或 existing。")
    directories_by_platform = _platform_map(platform_dirs)
    platforms = tuple(dict.fromkeys(platforms))
    repos = tuple(dict.fromkeys(repos))
    if any(platform not in directories_by_platform for platform in platforms):
        raise ValueError(
            "平台未声明；内置平台为 claude、codex，其他平台请先通过 platform_dirs 声明。"
        )
    if any(not isinstance(alias, str) or not NAME_PATTERN.fullmatch(alias) for alias in repos):
        raise ValueError("仓库别名必须是单个安全目录名，不能包含路径分隔符或路径穿越。")

    checks = []
    try:
        root = root.resolve()
        available = root.is_dir()
    except (OSError, RuntimeError):
        available = False
    _add_check(
        checks,
        "root",
        root,
        root,
        "PASS" if available else "FAIL",
        "目标根目录可达。" if available else "目标不存在、不是目录或无法检查。",
    )
    if not available:
        return _report(root, mode, platforms, repos, checks)

    required_directories = ["docs", "skills"]
    required_files = ["AGENTS.md"]
    if mode == "self-built":
        required_directories += ["agents", "docs/knowledge", "docs/activity"]
        required_files += ["README.md", "CLAUDE.md", "docs/README.md", "docs/INDEX.md", "docs/LOG.md"]
    elif "claude" in platforms:
        required_files.append("CLAUDE.md")

    for relative in required_directories:
        _check_path(checks, "directory:" + relative, root / relative, root, "directory")
    for relative in required_files:
        _check_path(checks, "file:" + relative, root / relative, root, "file")
    if mode == "existing":
        candidates = [root / "docs" / name for name in ("README.md", "index.md", "INDEX.md")]
        try:
            route = next(
                (path for path in candidates if path.exists() or path.is_symlink()),
                candidates[0],
            )
        except (OSError, RuntimeError):
            _add_check(
                checks,
                "docs:route",
                candidates[0],
                root,
                "FAIL",
                "无法探测知识路由，可能存在目录搜索权限限制或链接循环。",
            )
        else:
            _check_path(checks, "docs:route", route, root, "file")

    for platform in platforms:
        _check_platform(checks, platform, directories_by_platform[platform], root)
    if repos:
        _check_path(checks, "repos:index", root / "repos" / "index.md", root, "file")
    for alias in repos:
        directory = root / "repos" / alias
        _check_path(checks, "repo:" + alias, directory, root, "directory")
        for name in ("overview.md", "setup.md", "test.md"):
            _check_path(checks, "repo:" + alias + ":" + name, directory / name, root, "file")
        _check_source(checks, alias, root)
    return _report(root, mode, platforms, repos, checks)


def _parse_platform_dirs(values: Iterable[str]) -> dict:
    parsed = {}
    for value in values:
        name, separator, directory = value.partition("=")
        if not separator or not name or not directory:
            raise ValueError("--platform-dir 需要 名称=相对目录 的形式。")
        if name in parsed:
            raise ValueError("同一平台目录不能重复声明。")
        parsed[name] = directory
    return parsed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="目标 Workspace 的绝对路径")
    parser.add_argument("--mode", choices=MODES, default="self-built", help="只检查所选结构约定")
    parser.add_argument(
        "--platform",
        action="append",
        default=[],
        help="本次需要检查的平台，可重复指定；内置 claude、codex，其他平台需先用 --platform-dir 声明",
    )
    parser.add_argument(
        "--platform-dir",
        action="append",
        default=[],
        metavar="名称=相对目录",
        help="声明内置平台之外的平台目录，可重复指定",
    )
    parser.add_argument(
        "--repo",
        action="append",
        default=[],
        help="需要检查的仓库别名，可重复指定；不枚举其他仓库",
    )
    args = parser.parse_args()
    try:
        platform_dirs = _parse_platform_dirs(args.platform_dir)
        report = inspect_workspace(
            args.root,
            mode=args.mode,
            platforms=args.platform,
            repos=args.repo,
            platform_dirs=platform_dirs,
        )
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return {"PASS": 0, "FAIL": 1, "UNRUN": 2}[report["structure"]]


if __name__ == "__main__":
    raise SystemExit(main())
