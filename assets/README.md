# 模板使用规则

仅为已确认的新建或缺失文件填充模板；已有文件先读取再做局部修改。模板不是外部资料快照，也不授权覆盖或安装。

## 落点

| 模板 | 自建目标中的落点 |
| --- | --- |
| `workspace-readme.md` | 根目录 `README.md`，入口唯一源 |
| `docs-readme.md` | `docs/README.md`，路由表 |
| `docs-index.md` | `docs/INDEX.md`，资产登记 |
| `docs-log.md` | `docs/LOG.md`，追加日志 |
| `repo-overview.md` | `repos/仓库别名/overview.md` |
| `repo-setup.md` | `repos/仓库别名/setup.md` |
| `repo-test.md` | `repos/仓库别名/test.md` |
| `summarize-skill.md` | 没有等价能力时的 `skills/workspace-summarize/SKILL.md` |
| `acceptance-record.md` | `docs/activity/日期-agent-workspace.md` |

AGENTS.md 和 CLAUDE.md 默认相对链接到 README.md，不复制入口正文。平台入口和源码链接按建设蓝图处理。

无代码仓库时不生成仓库模板；无界面需求时不生成 DESIGN；无生产环境需求时不生成 prod 配置。模板中的链接只保留实际存在或本次确实创建的目标。

## 变量与未知事实

`{{变量名}}` 表示制作时的替换点。最终文件不得残留这种占位符。

- 名称、用途、平台与代表性行为来自已确认请求。
- 命令、契约、依赖与观察信号来自当前仓库、当前文档和实际操作。
- 日期填写实际创建或确认日期。
- 暂时没有的事实，替换为“未核实：具体缺口”；未运行的步骤替换为“UNRUN：具体原因”。能独立继续的部分可以保留，但不要靠猜测填空。
- 未知项会改变建设方案、操作权限或验证结论时，先问用户，不用模板里的未知标记绕过确认。
- 配置只写语义与安全获取方式；不写密钥、密码、Cookie、token 或含敏感认证参数的链接。

轻量工作空间可以在 knowledge、activity、agents 等目录放简短职责 README，以保留空目录；不创建没有职责说明的新顶层目录。

## 复用与验收

这组模板只用于缺失的项目知识和验收记录；已有 Workspace 的自有模板与约定优先。

填充后核对：链接可达、唯一源成立、事实与未验证项分开、索引已更新。结构检查脚本不会检查正文语义或模板变量，仍需 Agent 逐项审阅。
