# agent-workspace

**Give your coding agent a map, not a memory test.**

[简体中文](README.zh-CN.md) · [Quick start](#quick-start) · [What it builds](#what-it-builds) · [Workflow](#the-workflow)

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)
![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-8A2BE2)
![Tests](https://img.shields.io/badge/tests-42%20passing-brightgreen)
![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)

`agent-workspace` is an Agent Skill that turns a pile of repositories, docs, and setup knowledge into a workspace an AI agent can actually navigate.

One entry point. Clear ownership. Real evidence.

No framework. No database. No vendor lock-in. Just markdown, a small read-only Python checker, and a workflow that refuses to call a skeleton "done".

---

## The cold-start tax

Every new agent session starts from zero. You pay for it in the same five ways:

- 🔁 **Re-explaining the system** — "the web app calls the API, the API owns billing, don't touch the legacy worker."
- 🧭 **Repo roulette** — three checkouts, two branches, one service nobody remembers starting.
- 📚 **Knowledge without routing** — the design doc exists, but the agent doesn't know it exists.
- ✅ **"Done" without proof** — the structure looks right, so everyone assumes it runs.
- 🧱 **Scaffold sprawl** — a giant workspace built for an imagined future, abandoned in a week.

`agent-workspace` attacks all five: it builds the smallest workspace that supports one real user behavior, wires only the repos that behavior needs, and reports exactly what was verified — and what was not.

## What it builds

| Layer | What you get | Why it matters |
| --- | --- | --- |
| **Entry** | `README.md` as the single source of truth; `AGENTS.md` / `CLAUDE.md` as pointers | Every agent starts in the same place |
| **Knowledge** | `docs/knowledge/`, `docs/activity/`, `docs/INDEX.md`, `docs/LOG.md`, routing table | Stable facts stay separate from one-off work |
| **Repos** | `repos/index.md` + per-repo `overview.md`, `setup.md`, `test.md`, relative `.source` | Agents can locate, run, and test the code |
| **Skills** | `skills/<name>/SKILL.md` plus project-level platform links | Capabilities are reusable, not copy-pasted |
| **Evidence** | Acceptance record with `PASS / FAIL / UNRUN` per layer | "Done" means something |

A generated workspace looks like this:

```text
workspace/
├── README.md                 # the only entry source
├── AGENTS.md -> README.md    # relative link, not a copy
├── CLAUDE.md -> README.md
├── docs/
│   ├── README.md             # "where to find what"
│   ├── INDEX.md              # one line per asset
│   ├── LOG.md                # append-only maintenance log
│   ├── knowledge/            # stable concepts, rules, external summaries
│   └── activity/             # dated work, failures, evidence
├── repos/
│   ├── index.md              # repo responsibilities and call direction
│   └── api/
│       ├── .source -> ../../external/api   # keeps the original checkout
│       ├── overview.md       # contracts, consumers, boundaries
│       ├── setup.md          # shortest real run path
│       └── test.md           # what tests prove, how to observe them
└── skills/                   # reusable capabilities
```

[![Workspace architecture](assets/diagrams/architecture.svg)](assets/diagrams/architecture.svg)

Existing workspaces are treated as first-class: the skill reads the conventions already in place and fills only confirmed gaps. It does not "normalize" your layout, move your checkouts, or recreate a parallel structure.

## The workflow

[![Workspace workflow](assets/diagrams/workflow.svg)](assets/diagrams/workflow.svg)

Six moves, each with an explicit completion condition:

1. **Read the site** — inspect existing entry points, links, repos, and Git state.
2. **Choose a path** — build a minimal structure, or extend an existing workspace.
3. **Organize assets** — one body per fact; indexes register, routes point, logs append.
4. **Wire the repos** — only those on the representative behavior chain; keep original checkouts.
5. **Verify** — structure first, then the shortest real run path and the end-to-end behavior.
6. **Hand off** — record commands, results, evidence locations, blockers, and next steps.

### How a session runs

```mermaid
sequenceDiagram
    autonumber
    actor You
    participant Agent
    participant WS as Workspace files
    participant Repo as Source checkouts
    You->>Agent: One real behavior + constraints
    Agent->>WS: Read entry, routes, repo index
    WS-->>Agent: Existing conventions + gaps
    Agent->>Repo: Inspect setup and test notes
    Agent->>WS: Write or repair owned files only
    Agent->>WS: Run read-only structure check
    Agent->>Repo: Run shortest authorized path
    Repo-->>Agent: Commands, exit codes, logs
    Agent->>WS: Record PASS / FAIL / UNRUN
    Agent-->>You: Evidence-backed handoff
```

### How knowledge flows

```mermaid
flowchart TB
    EXT[External sources<br/>docs · tickets · links] --> SUM[Short summary<br/>source + how to fetch]
    SUM --> K[docs/knowledge<br/>stable facts]
    WORK[This session<br/>decisions · failures · evidence] --> A[docs/activity<br/>dated record]
    K --> ROUTE[docs/README.md<br/>where to look]
    A --> ROUTE
    K --> IDX[docs/INDEX.md<br/>asset registry]
    A --> IDX
    K --> LOG[docs/LOG.md<br/>append-only]
    A --> LOG
    ROUTE --> NEXT[Next agent session]
    IDX --> NEXT
    LOG --> NEXT
```

## Quick start

### Install

Clone into the skills directory your agent reads:

```bash
# Shared skills convention (Codex, OpenCode, Cline, and others)
git clone https://github.com/IQQcode/agent-workspace.git ~/.agents/skills/agent-workspace

# Claude Code (user-level)
git clone https://github.com/IQQcode/agent-workspace.git ~/.claude/skills/agent-workspace
```

Or install it for every compatible platform in one step with [skill-unify](https://github.com/IQQcode/skill-unify):

```bash
git clone https://github.com/IQQcode/skill-unify.git ~/.agents/skills/skill-unify
python3 ~/.agents/skills/skill-unify/scripts/skill-unify install https://github.com/IQQcode/agent-workspace --yes
```

### Ask

Then hand your agent a real goal:

```text
Build an agent workspace for these two repos.
The key flow is: web app → API → Postgres. Only wire what that flow needs.
```

```text
My workspace already exists. Add the payments repo without moving anything,
and tell me what you could not verify.
```

```text
Audit this workspace. Don't change files.
Show me missing entry points, stale links, and unverified run paths.
```

### Check

The bundled checker is read-only. It never executes setup, tests, network calls, or writes.

```bash
python3 ~/.agents/skills/agent-workspace/scripts/check_workspace.py \
  /absolute/path/to/workspace \
  --mode self-built \
  --platform claude
```

| Exit code | Meaning |
| --- | --- |
| `0` | Selected structure checks `PASS` |
| `1` | At least one check `FAIL` |
| `2` | `UNRUN` or invalid arguments |

`--mode existing` checks only the shared entry, knowledge routing, and the platforms/repos you explicitly declare — useful for workspaces that do not follow the default blueprint.

Built-in platforms are `claude` (`.claude/skills`) and `codex` (`.agents/skills`). Any other platform can be declared without code changes:

```bash
python3 .../check_workspace.py /path/to/workspace \
  --platform studio \
  --platform-dir studio=.studio
```

## License

[MIT](LICENSE)
