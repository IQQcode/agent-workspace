# agent-workspace

**给 Coding Agent 一张地图，而不是一场记忆力考试。**

[English](README.md) · [快速开始](#快速开始) · [它会建什么](#它会建什么) · [如何验证](#验证而不是感觉)

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)
![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-8A2BE2)
![Tests](https://img.shields.io/badge/tests-42%20passing-brightgreen)
![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)

`agent-workspace` 是一个 Agent Skill，把散落的仓库、文档和启动知识，整理成 AI Agent 真正能找到、能运行、能验证的工作空间。

一个入口。职责清晰。证据说话。

不引入框架、数据库或厂商锁定。只有 Markdown、一个只读 Python 检查器，以及一套拒绝把「骨架」当「完成」的工作流。

---

## 冷启动税

每个新的 Agent 会话都从零开始。你总在为同样的五件事反复付费：

- 🔁 **反复解释系统** ——「Web 应用调 API，API 管计费，别碰那个遗留 worker。」
- 🧭 **仓库轮盘赌** —— 三个 checkout、两个分支，还有一个没人记得怎么启动的服务。
- 📚 **知识没有路由** —— 设计文档确实存在，但 Agent 不知道它存在。
- ✅ **没证据也算「完成」** —— 结构看起来对，于是所有人都假设它能跑。
- 🧱 **脚手架泛滥** —— 为一个想象中的未来搭了巨大工作空间，一周后就没人维护。

`agent-workspace` 对这五件事逐个处理：只围绕一个真实用户行为搭建最小工作空间，只接入这条行为链需要的仓库，并明确报告哪些验证做了、哪些没做。

## 它会建什么

| 层 | 产出 | 为什么重要 |
| --- | --- | --- |
| **入口** | `README.md` 作为唯一事实源；`AGENTS.md` / `CLAUDE.md` 作为指针 | 每个 Agent 都从同一个地方开始 |
| **知识** | `docs/knowledge/`、`docs/activity/`、`docs/INDEX.md`、`docs/LOG.md`、路由表 | 稳定事实与一次性工作分开 |
| **仓库** | `repos/index.md` + 每个仓库的 `overview.md`、`setup.md`、`test.md`、相对 `.source` | Agent 能定位、运行、测试代码 |
| **能力** | `skills/<name>/SKILL.md` 及项目级平台链接 | 能力可复用，而不是到处复制 |
| **证据** | 分层记录 `PASS / FAIL / UNRUN` 的验收文档 | 「完成」有明确含义 |

生成的工作空间大致如下：

```text
workspace/
├── README.md                 # 唯一入口源
├── AGENTS.md -> README.md    # 相对链接，不复制正文
├── CLAUDE.md -> README.md
├── docs/
│   ├── README.md             # 「找什么去哪里」
│   ├── INDEX.md              # 一行一条资产
│   ├── LOG.md                # 只追加的维护日志
│   ├── knowledge/            # 稳定概念、规则、外部摘要
│   └── activity/             # 有日期的工作、失败和证据
├── repos/
│   ├── index.md              # 仓库职责与调用方向
│   └── api/
│       ├── .source -> ../../external/api   # 保留原始 checkout
│       ├── overview.md       # 契约、消费者、边界
│       ├── setup.md          # 最短真实运行路径
│       └── test.md           # 测试能证明什么、怎么观察
└── skills/                   # 可复用能力
```

已有工作空间是一等公民：先读取现场约定，只补已确认的缺口。它不会「统一」你的布局、搬走你的 checkout，或另建一套平行结构。

## 工作流

```mermaid
flowchart LR
    A[读取现场] --> B[自建或增量补齐]
    B --> C[组织知识与资产]
    C --> D[接入必要仓库]
    D --> E[验证：结构 → 运行 → 集成 → 冷上下文]
    E --> F[带证据的交付]
```

六个步骤，每一步都有明确的完成条件：

1. **读取现场** —— 检查已有入口、链接、仓库和 Git 状态。
2. **选择路径** —— 新建最小结构，或在已有工作空间上增量补齐。
3. **组织资产** —— 一份事实只有一个正文落点；索引登记、路由指向、日志追加。
4. **接入仓库** —— 只接入代表性行为链路上的仓库，保留原始 checkout。
5. **验证** —— 先结构，再最短真实运行路径和端到端行为。
6. **交付** —— 记录命令、结果、证据位置、阻塞项和下一步。

## 快速开始

### 安装

克隆到你的 Agent 会读取的 skills 目录：

```bash
# 共享 skills 约定（Codex、OpenCode、Cline 等）
git clone https://github.com/IQQcode/agent-workspace.git ~/.agents/skills/agent-workspace

# Claude Code（用户级）
git clone https://github.com/IQQcode/agent-workspace.git ~/.claude/skills/agent-workspace
```

或者用 [skill-unify](https://github.com/IQQcode/skill-unify) 一步安装到所有兼容平台：

```bash
git clone https://github.com/IQQcode/skill-unify.git ~/.agents/skills/skill-unify
python3 ~/.agents/skills/skill-unify/scripts/skill-unify install https://github.com/IQQcode/agent-workspace --yes
```

### 触发

然后给 Agent 一个真实目标：

```text
帮我把这两个仓库搭成一个 Agent 工作空间。
关键链路是：Web 应用 → API → Postgres。只接入这条链路需要的东西。
```

```text
我的工作空间已经存在。把 payments 仓库接进来，不要移动任何东西，
并告诉我哪些内容你没能验证。
```

```text
审计这个工作空间，不要改文件。
列出缺失的入口、失效的链接和未验证的运行路径。
```

### 检查

内置检查器严格只读：不执行 setup、测试、网络请求，也不写盘。

```bash
python3 ~/.agents/skills/agent-workspace/scripts/check_workspace.py \
  /absolute/path/to/workspace \
  --mode self-built \
  --platform claude
```

| 退出码 | 含义 |
| --- | --- |
| `0` | 所选结构检查 `PASS` |
| `1` | 至少一项 `FAIL` |
| `2` | `UNRUN` 或参数错误 |

`--mode existing` 只检查共享入口、知识路由和本次显式声明的平台/仓库，适合不遵循默认蓝图的工作空间。

内置平台为 `claude`（`.claude/skills`）和 `codex`（`.agents/skills`）。其他平台无需改代码，声明即可检查：

```bash
python3 .../check_workspace.py /path/to/workspace \
  --platform studio \
  --platform-dir studio=.studio
```

## 验证，而不是感觉

大多数工作空间生成器停在「文件夹已经建好」。这个 Skill 把证据分成五层：

| 层级 | 回答的问题 | 证据 |
| --- | --- | --- |
| **结构** | 入口是否存在且可达？ | 检查器 JSON |
| **运行** | 最短路径是否真的能启动？ | 命令、退出码、日志 |
| **组件** | 单元行为是否符合预期？ | 测试输出 |
| **集成** | 跨仓链路是否真的走通？ | 端到端观察 |
| **冷上下文** | 新 Agent 只靠文件能否复现？ | 复跑记录 |

没有执行的层级保持 `UNRUN`。结构 `PASS` 不能抵消运行 `FAIL`，「应该能跑」不算证据。

最终报告会把区别写清楚：

```text
结构检查：      PASS
运行校准：      UNRUN（当前环境没有凭证）
组件测试：      PASS（12/12）
集成验证：      UNRUN
冷上下文复现：  UNRUN
剩余风险：      API 启动命令尚未验证
```

## 与其他方案的区别

- **验证是一等产出。** 每个结论最终落到 `PASS`、`FAIL` 或 `UNRUN`，并附上命令和观察结果。
- **检查器真正只读。** 不写盘、不执行进程、不枚举目录、不联网，单元测试会守住这条边界。
- **默认增量建设。** 从一个代表性行为开始，一次补一项能力，不适用的层直接跳过。
- **平台无关。** 内置 Claude Code 与 Codex；其他平台目录可在检查时声明。
- **知识是路由，不是倾倒。** 索引登记资产，路由指向责任文件，日志记录变化；同一事实不会出现在三处。
- **不引入新运行时。** 整个 Skill 是 Markdown 加一个 Python 3.9+ 标准库脚本。

## 兼容性

| 平台 | 项目级 skills 目录 | 支持方式 |
| --- | --- | --- |
| Claude Code | `.claude/skills` | 内置（`--platform claude`） |
| Codex | `.agents/skills` | 内置（`--platform codex`） |
| 其他 Agent Skills 平台 | 平台自己的目录 | 用 `--platform-dir 名称=相对目录` 声明 |

产出是纯 `SKILL.md` + references + assets，不依赖特定模型、IDE 或 SDK。

## 仓库结构

```text
.
├── SKILL.md                 # Skill 本体
├── README.md                # 英文（默认）
├── README.zh-CN.md          # 简体中文
├── LICENSE                  # MIT
├── assets/                  # 工作空间与仓库文档模板
├── references/              # 蓝图、验证规范、设计说明
├── scripts/
│   └── check_workspace.py   # 只读结构检查器
├── evals/                   # 三个 Agent 工作流场景
└── tests/                   # 42 项单元测试
```

## FAQ

**会新建仓库或搬走我的代码吗？**
不会。它在你指定的目录内工作，保留已有文件、分支和 checkout，只创建源码指针，不复制代码。

**会自动运行服务和测试吗？**
只在你授权的范围内运行。结构检查器严格只读；运行与集成验证是单独的、需要授权的动作。

**需要 API Key 或外部服务吗？**
不需要。Skill 和检查器默认完全离线。

**能用于已有工作空间吗？**
可以。先读取现有约定，再只补已确认的缺口。布局不同不代表获得迁移授权。

**Skill 本身是英文的吗？**
README 提供中英文双语。当前 `SKILL.md`、模板和参考文档为简体中文；欢迎贡献英文版本。

## 测试

```bash
cd agent-workspace
python3 -m unittest discover -s tests
```

测试覆盖结构检查、链接可移动性、路径穿越拒绝、只读保证、自定义平台声明和 CLI 退出码。

## 贡献

欢迎 Issue 和 PR，尤其是：

- `SKILL.md` 与模板的英文翻译
- 新平台路径示例
- 真实工作空间案例
- 不破坏只读边界的新检查场景

请保持改动小、附带测试，并说明你实际运行了什么。

## License

[MIT](LICENSE)
