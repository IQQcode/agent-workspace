# agent-workspace

**给 Coding Agent 一张地图，而不是一场记忆力考试。**

[English](README.md) · [快速开始](#快速开始) · [它会建什么](#它会建什么) · [工作流](#工作流)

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

[![工作空间架构](assets/diagrams/architecture.svg)](assets/diagrams/architecture.svg)

已有工作空间是一等公民：先读取现场约定，只补已确认的缺口。它不会「统一」你的布局、搬走你的 checkout，或另建一套平行结构。

## 工作流

[![工作流](assets/diagrams/workflow.svg)](assets/diagrams/workflow.svg)

六个步骤，每一步都有明确的完成条件：

1. **读取现场** —— 检查已有入口、链接、仓库和 Git 状态。
2. **选择路径** —— 新建最小结构，或在已有工作空间上增量补齐。
3. **组织资产** —— 一份事实只有一个正文落点；索引登记、路由指向、日志追加。
4. **接入仓库** —— 只接入代表性行为链路上的仓库，保留原始 checkout。
5. **验证** —— 先结构，再最短真实运行路径和端到端行为。
6. **交付** —— 记录命令、结果、证据位置、阻塞项和下一步。

### 一次会话怎么运行

```mermaid
sequenceDiagram
    autonumber
    actor 你
    participant Agent
    participant WS as 工作空间文件
    participant Repo as 源码 checkout
    你->>Agent: 一个真实行为 + 约束
    Agent->>WS: 读取入口、路由、仓库索引
    WS-->>Agent: 现有约定与缺口
    Agent->>Repo: 查看 setup 与测试说明
    Agent->>WS: 只写或修复有责任的文件
    Agent->>WS: 运行只读结构检查
    Agent->>Repo: 执行最短授权路径
    Repo-->>Agent: 命令、退出码、日志
    Agent->>WS: 记录 PASS / FAIL / UNRUN
    Agent-->>你: 带证据的交付
```

### 知识如何流动

```mermaid
flowchart TB
    EXT[外部资料<br/>文档 · 工单 · 链接] --> SUM[简短摘要<br/>来源 + 获取方式]
    SUM --> K[docs/knowledge<br/>稳定事实]
    WORK[本次会话<br/>决策 · 失败 · 证据] --> A[docs/activity<br/>有日期记录]
    K --> ROUTE[docs/README.md<br/>找什么去哪里]
    A --> ROUTE
    K --> IDX[docs/INDEX.md<br/>资产登记]
    A --> IDX
    K --> LOG[docs/LOG.md<br/>只追加]
    A --> LOG
    ROUTE --> NEXT[下一次 Agent 会话]
    IDX --> NEXT
    LOG --> NEXT
```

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

## License

[MIT](LICENSE)
