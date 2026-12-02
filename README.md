# agent-workspace

**Give your coding agent a map, not a memory test.**

[简体中文](README.zh-CN.md) · [Quick start](#quick-start) · [What it builds](#what-it-builds) · [How it verifies](#verification-not-vibes)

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

Existing workspaces are treated as first-class: the skill reads the conventions already in place and fills only confirmed gaps. It does not "normalize" your layout, move your checkouts, or recreate a parallel structure.

## The workflow

```mermaid
flowchart LR
    A[Read the site] --> B[Build or extend]
    B --> C[Organize knowledge]
    C --> D[Wire needed repos]
    D --> E[Verify structure → runtime → integration → cold context]
    E --> F[Evidence-backed handoff]
```

Six moves, each with an explicit completion condition:

1. **Read the site** — inspect existing entry points, links, repos, and Git state.
2. **Choose a path** — build a minimal structure, or extend an existing workspace.
3. **Organize assets** — one body per fact; indexes register, routes point, logs append.
4. **Wire the repos** — only those on the representative behavior chain; keep original checkouts.
5. **Verify** — structure first, then the shortest real run path and the end-to-end behavior.
6. **Hand off** — record commands, results, evidence locations, blockers, and next steps.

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

## Verification, not vibes

Most workspace generators stop at "the folders exist." This one separates five levels of evidence:

| Level | Question | Evidence |
| --- | --- | --- |
| **Structure** | Do the entry points exist and resolve? | Checker JSON |
| **Runtime** | Does the shortest path actually start? | Commands, exit codes, logs |
| **Component** | Does the unit behave as expected? | Test output |
| **Integration** | Does the cross-repo flow work? | End-to-end observation |
| **Cold context** | Can a fresh agent reproduce it from files alone? | Replay record |

Any level that was not executed stays `UNRUN`. A structure `PASS` never cancels a runtime `FAIL`, and "should work" is not evidence.

The final report makes the distinction explicit:

```text
Structure check:      PASS
Runtime calibration:  UNRUN (no credentials in this environment)
Component tests:      PASS (12/12)
Integration:          UNRUN
Cold-context replay:  UNRUN
Remaining risk:       API startup command not yet verified
```

## What makes it different

- **Verification is a first-class output.** Every claim ends as `PASS`, `FAIL`, or `UNRUN`, with the command and observation behind it.
- **The checker is genuinely read-only.** No writes, no process execution, no directory enumeration, no network. Its unit tests enforce that boundary.
- **Incremental by design.** Start from one representative behavior, add one capability at a time, and skip layers that do not apply.
- **Platform-agnostic.** Claude Code and Codex are built in; any other platform's directory can be declared at check time.
- **Knowledge routing, not knowledge dumping.** Indexes register assets, routes point to owners, logs record change — the same fact never lives in three places.
- **No new runtime.** The skill is markdown plus one Python 3.9+ standard-library script.

## Compatibility

| Platform | Project-level skills directory | Support |
| --- | --- | --- |
| Claude Code | `.claude/skills` | Built in (`--platform claude`) |
| Codex | `.agents/skills` | Built in (`--platform codex`) |
| Any other Agent Skills platform | Your platform's directory | Declare with `--platform-dir name=relative/dir` |

The skill produces plain `SKILL.md` + references + assets, so it does not depend on a specific model, IDE, or SDK.

## Repository layout

```text
.
├── SKILL.md                 # the skill itself
├── README.md                # English (default)
├── README.zh-CN.md          # 简体中文
├── LICENSE                  # MIT
├── assets/                  # workspace and repo document templates
├── references/              # blueprint, verification protocol, design notes
├── scripts/
│   └── check_workspace.py   # read-only structure checker
├── evals/                   # three agent workflow scenarios
└── tests/                   # 42 unit tests
```

## FAQ

**Does it create a new repository or move my code?**
No. It works in your chosen directory, preserves existing files, branches, and checkouts, and creates source pointers instead of copies.

**Does it run my services or tests automatically?**
Only within the permissions you grant. The structure checker is strictly read-only; runtime and integration verification are separate, authorized actions.

**Do I need an API key or external service?**
No. The skill and checker are offline by default.

**Can I use it on an existing workspace?**
Yes. Read the existing conventions first, then fill only confirmed gaps. Layout differences are not migration authorization.

**Is the skill itself in English?**
The README is bilingual. The current `SKILL.md`, templates, and reference documents are written in Simplified Chinese; English skill content is a welcome contribution.

## Tests

```bash
cd agent-workspace
python3 -m unittest discover -s tests
```

The suite covers structure checks, link portability, path traversal rejection, read-only guarantees, custom platform declarations, and CLI exit codes.

## Contributing

Issues and pull requests are welcome — especially:

- English translations of `SKILL.md` and templates
- New platform path examples
- Real-world workspace case studies
- Additional checker scenarios that preserve the read-only boundary

Please keep changes small, include tests, and explain what you actually ran.

## License

[MIT](LICENSE)
